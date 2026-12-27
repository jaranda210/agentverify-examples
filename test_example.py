import json
import unittest
from unittest.mock import Mock
import example

class Tests(unittest.TestCase):
    def test_body(self):
        self.assertEqual(example.standard_body(" Example ","Austin","TX"),
                         {"name":"Example","city":"Austin","state":"TX","operation":"standard"})
        with self.assertRaises(ValueError):
            example.standard_body("","Austin","TX")
    def test_host_restrictions(self):
        self.assertEqual(example.host_value("example.p.rapidapi.com"),"example.p.rapidapi.com")
        for host in ("evil.example","https://example.p.rapidapi.com","example.p.rapidapi.com/other",
                     "example.p.rapidapi.com\n"):
            with self.assertRaises(ValueError):
                example.host_value(host)
    def test_mock_verify(self):
        fake=Mock()
        fake.getresponse.return_value.status=200
        fake.getresponse.return_value.read.return_value=json.dumps(example.DEMO).encode()
        body=example.standard_body("Example","Austin","TX")
        result=example.request("example.p.rapidapi.com","dummy-key","verify",body,Mock(return_value=fake))
        args,kw=fake.request.call_args
        self.assertEqual(args,("POST","/v4/verify"))
        self.assertEqual(json.loads(kw["body"]),body)
        self.assertEqual(kw["headers"]["X-RapidAPI-Key"],"dummy-key")
        self.assertEqual(example.summarize(result)["assessment"],"REVIEW")
        fake.close.assert_called_once()
    def test_usage_and_no_retry(self):
        fake=Mock()
        fake.getresponse.return_value.status=429
        with self.assertRaisesRegex(RuntimeError,"HTTP 429"):
            example.request("example.p.rapidapi.com","dummy-key","usage",connector=Mock(return_value=fake))
        self.assertEqual(fake.request.call_args.args,("GET","/v4/usage"))
        self.assertIsNone(fake.request.call_args.kwargs["body"])
        fake.request.assert_called_once()
        fake.close.assert_called_once()

if __name__=="__main__":
    unittest.main()
