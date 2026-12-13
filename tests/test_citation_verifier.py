import json

from rag_citation_verifier import broken_references, verify_answer
from rag_citation_verifier.cli import main

SOURCES = [
    "Paris is the capital of France and a major European city.",
    "SQLite WAL mode improves concurrent read performance.",
]


def test_supported_and_broken():
    answer = "Paris is the capital of France [1]. SQLite uses WAL mode [2]. Berlin is in Spain [9]."
    report = verify_answer(answer, SOURCES)
    assert report["supported"] == 2
    assert report["broken_refs"] == [9]
    assert broken_references(answer, 2) == [9]


def test_unsupported_claim():
    report = verify_answer("The moon is made of cheese [1].", SOURCES)
    assert report["claims"][0]["supported"] is False


def test_cli(tmp_path, capsys):
    answer = tmp_path / "a.txt"
    sources = tmp_path / "s.jsonl"
    answer.write_text("Paris is the capital of France [1].")
    sources.write_text(json.dumps({"text": SOURCES[0]}) + "\n")
    assert main(["--answer", str(answer), "--sources", str(sources), "--json"]) == 0
    assert '"supported": 1' in capsys.readouterr().out
