from src.retrieve import retrieve
def test_rank_and_source():
    docs=[{"id":"a","text":"SQLite transaction","source":"public-a"},{"id":"b","text":"Python JSON","source":"public-b"}]
    result=retrieve("SQLite transaction",docs)
    assert result[0]["id"]=="a"
    assert result[0]["score"]==1
    assert result[0]["source"]=="public-a"
def test_no_overlap():
    assert retrieve("unrelated",[{"id":"a","text":"SQLite"}])==[]
