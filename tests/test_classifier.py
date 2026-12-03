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
