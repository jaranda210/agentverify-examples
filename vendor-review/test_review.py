import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import review

class ReviewTest(unittest.TestCase):
    def fixture(self, ref):
        return review.read_response(review.HERE/"fixtures"/(ref+".json"))
    def test_demo_lanes(self):
        cases = {"demo-match":"STANDARD_HUMAN_REVIEW",
                 "demo-conflict":"HOLD_CONFLICT_REVIEW",
                 "demo-unknown":"HOLD_INCOMPLETE_OR_UNCERTAIN",
                 "demo-incomplete":"HOLD_INCOMPLETE_OR_UNCERTAIN"}
        for ref,lane in cases.items():
            with self.subTest(ref=ref):
                r=review.classify(self.fixture(ref))
                self.assertEqual(r["review_lane"],lane)
                self.assertTrue(r["human_review_required"])
                self.assertEqual(r["decision"],"MANUAL_REVIEW_REQUIRED")
    def test_untrusted_shapes(self):
        for x in [None, [], {"api_version":"3"}, {"api_version":"4","job":[]},
                  {"api_version":"4","job":{"state":"complete","result":{"status":"PROCEED","evidence":[None],"conflicts":[]}}},
                  {"api_version":"4","job":{"state":"complete","result":{"status":"PROCEED","evidence":[],"conflicts":[]}}},
                  {"api_version":"4","job":{"state":"complete","result":{"status":"PROCEED","evidence":[{"x":1}]}}},
                  {"api_version":"4","job":{"state":"complete","error_code":"bad","result":{"status":"PROCEED","evidence":[{"x":1}],"conflicts":[]}}}]:
            self.assertEqual(review.classify(x)["review_lane"], "HOLD_INCOMPLETE_OR_UNCERTAIN")
    def test_csv(self):
        self.assertEqual(review.body_for(review.HERE/"sample-vendors.csv","demo-match")["operation"],"standard")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.csv"
            p.write_text("vendor_id,name,city,state\na,Example,Austin,TX\na,Duplicate,Houston,TX\n")
            with self.assertRaises(ValueError):review.load_rows(p)
    def test_gate_no_request(self):
        with patch.object(review.example,"request",side_effect=AssertionError("Unexpected request")):
            with self.assertRaises(SystemExit):review.main(["live","--vendor-id","demo-match"])
            with self.assertRaises(SystemExit):
                review.main(["live","--vendor-id","demo-match","--execute","--response-file","/tmp/never.json"])
    def test_single_mocked_request_file(self):
        calls=[]
        def mocked(host,key,cmd,body):
            calls.append((cmd,body["operation"]))
            return self.fixture("demo-match")
        with tempfile.TemporaryDirectory() as d:
            dst=Path(d)/"response.json"
            body=review.body_for(review.HERE/"sample-vendors.csv","demo-match")
            result=review.execute_one(body,"example.p.rapidapi.com","synthetic-test-key",dst,mocked)
            self.assertEqual(calls,[("verify","standard")])
            self.assertEqual(json.loads(dst.read_text()),result)
            self.assertEqual(dst.stat().st_mode & 0o777,0o600)
            with self.assertRaises(FileExistsError):
                review.execute_one(body,"example.p.rapidapi.com","synthetic-test-key",dst,mocked)
            self.assertEqual(len(calls),1)
            with self.assertRaises(ValueError):
                review.execute_one(body,"example.p.rapidapi.com","synthetic-test-key",review.ROOT/"private.json",mocked)
if __name__=="__main__":
    unittest.main()
