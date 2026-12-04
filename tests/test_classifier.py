from src.classify import classify
from src.check import check
def test_verdicts():
    chunks=[{"id":"a","text":"Activation is optional."}]
    assert check("Activation is optional.",chunks)[0]["verdict"]=="supported"
    assert check("It is false that Activation is optional.",chunks)[0]["verdict"]=="contradicted"
    assert check("Unrelated claim.",chunks)[0]["verdict"]=="unsupported"
def test_miss():
    assert classify([], [{"verdict":"unsupported"}], ["a"])[0]=="retrieval_miss"
def test_empty():
    assert classify([], [], ["a"])[0]=="empty_answer"

def test_contradiction_takes_precedence_over_unsupported():
    chunks = [{'id': 'a'}]
    verdicts = [{'verdict': 'unsupported'}, {'verdict': 'contradicted'}]
    assert classify(chunks, verdicts, ['a'])[0] == 'contradicted'

def test_retrieval_miss_takes_precedence_over_claim_verdict():
    assert classify([{'id': 'b'}], [{'verdict': 'supported'}], ['a'])[0] == 'retrieval_miss'

def test_all_supported_claims_are_healthy():
    assert classify([{'id': 'a'}], [{'verdict': 'supported'}] * 2, ['a'])[0] == 'healthy'
