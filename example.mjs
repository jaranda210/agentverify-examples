import { pathToFileURL } from 'node:url';

export const DEMO = {api_version:'4',job:{state:'complete',result:{
  status:'REVIEW',confidence:0,evidence:[],conflicts:[]},error_code:null}};

export function hostValue(host) {
  if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.p\.rapidapi\.com$/.test(host) ||
      host.includes('\n') || host.includes('\r')) {
    throw new Error('Use the actual generated V4 RapidAPI Host.');
  }
  return host;
}

export function standardBody(name, city, state) {
  if (![name, city, state].every(v => typeof v === 'string' && v.trim())) {
    throw new Error('Name, city and state are required.');
  }
  return {name:name.trim(),city:city.trim(),state:state.trim(),operation:'standard'};
}

export async function request(host,key,command,body,fetcher=fetch) {
  hostValue(host);
  if (!key || /[\r\n]/.test(key)) throw new Error('Supply your own RapidAPI key.');
  if (!['usage','verify'].includes(command)) throw new Error('Unsupported operation.');
  if (command === 'verify' && body?.operation !== 'standard') throw new Error('Standard body required.');
  const headers = {'X-RapidAPI-Key':key,'X-RapidAPI-Host':host,'Accept':'application/json'};
  const options = {method:command==='usage'?'GET':'POST',headers,
    redirect:'error',signal:AbortSignal.timeout(90000)};
  if (command==='verify') {
    options.headers['Content-Type']='application/json';
    options.body=JSON.stringify(body);
  }
  const response=await fetcher('https://'+host+'/v4/'+command,options);
  if (!response.ok) throw new Error('HTTP '+response.status+'; inspect your subscription before retrying.');
  return await response.json();
}

export function summarize(data) {
  const j=data.job??{},r=j.result??{};
  return {api_version:data.api_version,job_state:j.state,assessment:r.status,
    confidence:r.confidence,evidence_count:r.evidence?.length??0,
    conflict_count:r.conflicts?.length??0,error_code:j.error_code,
    next_step:'Review source evidence and conflicts before acting.'};
}

async function main() {
  const [command,...args]=process.argv.slice(2);
  if(command==='demo') {
    console.log('Synthetic example, not a live result.');
    console.log(JSON.stringify(summarize(DEMO),null,2));
    return;
  }
  if(!['usage','verify'].includes(command) || args[0]!=='--execute' ||
     args.length !== (command==='usage'?1:4)) {
    console.error('Usage: node example.mjs demo | usage --execute | verify --execute "Business" City State');
    process.exitCode=2;
    return;
  }
  try {
    const body=command==='verify'?standardBody(...args.slice(1)):undefined;
    const result=await request(process.env.RAPIDAPI_HOST??'',process.env.RAPIDAPI_KEY??'',command,body);
    console.log(JSON.stringify(command==='verify'?summarize(result):result,null,2));
  } catch {
    console.error('Request not completed. Check the generated V4 request and subscription; no automatic retry.');
    process.exitCode=1;
  }
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) await main();
