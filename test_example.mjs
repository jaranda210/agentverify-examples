import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DEMO, hostValue, standardBody, request, summarize } from './example.mjs';
test('standard body and host restrictions',()=>{
  assert.deepEqual(standardBody(' Example ','Austin','TX'),
    {name:'Example',city:'Austin',state:'TX',operation:'standard'});
  assert.throws(()=>standardBody('','Austin','TX'));
  for(const host of ['evil.example','https://example.p.rapidapi.com','example.p.rapidapi.com/other','example.p.rapidapi.com\n'])
    assert.throws(()=>hostValue(host));
});
test('mocked verification uses public route and no redirects',async()=>{
  const body=standardBody('Example','Austin','TX');
  const result=await request('example.p.rapidapi.com','dummy-key','verify',body,async(url,opts)=>{
    assert.equal(url,'https://example.p.rapidapi.com/v4/verify');
    assert.equal(opts.method,'POST');
    assert.equal(opts.redirect,'error');
    assert.equal(opts.headers['X-RapidAPI-Key'],'dummy-key');
    assert.deepEqual(JSON.parse(opts.body),body);
    return {ok:true,json:async()=>DEMO};
  });
  assert.equal(summarize(result).assessment,'REVIEW');
});
test('usage error does not retry',async()=>{
  let calls=0;
  await assert.rejects(request('example.p.rapidapi.com','dummy-key','usage',undefined,async(url,opts)=>{
    calls++;
    assert.equal(url,'https://example.p.rapidapi.com/v4/usage');
    assert.equal(opts.method,'GET');
    assert.equal(opts.body,undefined);
    return {ok:false,status:429};
  }),/HTTP 429/);
  assert.equal(calls,1);
});
