from src.semantic import SemanticChecker

def checker_without_model():
    return SemanticChecker.__new__(SemanticChecker)

def test_exact_evidence_does_not_require_model():
    result=checker_without_model().check("SQLite stores data.",[{"id":"d","text":"SQLite stores data."}])
    assert result["verdict"]=="supported"
    assert result["source"]=="d"

def test_unrelated_evidence_abstains_without_model():
    result=checker_without_model().check("Hash objects support incremental updates.",[{"id":"d","text":"SQLite stores data."}])
    assert result["verdict"]=="unsupported"
    assert result["source"] is None
