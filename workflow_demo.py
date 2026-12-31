"""Offline workflow-routing example for AgentVerify V4.

All examples are synthetic. No network, keys, API calls or final approvals.
"""
import argparse
import json

def route_for_review(response):
    """Choose an internal review routing label, not a decision about a business."""
    if not isinstance(response, dict) or response.get("api_version") != "4":
        return "REVIEW_INPUT"
    job = response.get("job")
    if not isinstance(job, dict) or job.get("state") != "complete" or job.get("error_code"):
        return "REVIEW_INCOMPLETE"
    result = job.get("result")
    if not isinstance(result, dict):
        return "REVIEW_INCOMPLETE"
    evidence = result.get("evidence")
    conflicts = result.get("conflicts")
    if not isinstance(evidence, list) or not isinstance(conflicts, list) or not evidence:
        return "REVIEW_EVIDENCE"
    if result.get("status") != "PROCEED" or conflicts:
        return "REVIEW_EVIDENCE"
    # Even favorable evidence only queues the record for ordinary human review.
    return "REVIEW_STANDARD"

def synthetic(state="complete", status="PROCEED", evidence=None, conflicts=None):
    return {"api_version":"4","job":{"state":state,"error_code":None,"result":{
        "status":status,"evidence":[{"example":"synthetic observation"}] if evidence is None else evidence,
        "conflicts":[] if conflicts is None else conflicts}}}

def self_test():
    assert route_for_review(synthetic()) == "REVIEW_STANDARD"
    for state in ("queued","failed","retry","uncertain","running","cancelled"):
        assert route_for_review(synthetic(state=state)) == "REVIEW_INCOMPLETE"
    for status in ("CAUTION","REVIEW","UNKNOWN","unexpected"):
        assert route_for_review(synthetic(status=status)) == "REVIEW_EVIDENCE"
    assert route_for_review(synthetic(evidence=[])) == "REVIEW_EVIDENCE"
    assert route_for_review(synthetic(conflicts=[{}])) == "REVIEW_EVIDENCE"
    assert route_for_review({"api_version":"4","job":{"state":"complete","result":{}}}) == "REVIEW_EVIDENCE"
    assert route_for_review(None) == "REVIEW_INPUT"
    error=synthetic();error["job"]["error_code"]="EXAMPLE_ERROR"
    assert route_for_review(error) == "REVIEW_INCOMPLETE"
    print("PASS: incomplete, conflicting, missing, unknown and favorable evidence routes to human review.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test:
        self_test()
        return
    cases={
        "favorable_with_observation":synthetic(),
        "conflicting_evidence":synthetic(conflicts=[{"example":"synthetic conflict"}]),
        "incomplete_response":synthetic(state="uncertain"),
        "unknown_assessment":synthetic(status="UNKNOWN"),
    }
    print("Synthetic examples only. No API calls.")
    print(json.dumps({name:route_for_review(value) for name,value in cases.items()},indent=2))

if __name__=="__main__":
    main()
