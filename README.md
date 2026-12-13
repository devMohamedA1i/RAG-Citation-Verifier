# rag-citation-verifier

Verifies inline `[1]` citations against source chunks for broken references and unsupported claims.
Built with Python for RAG pipelines and local search, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Generated answers cite numbered sources, but the citation may point nowhere or fail to support the sentence. This verifier maps `[n]` to the nth source and scores claim support per sentence.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Verify an answer:

```bash
rag-citation-verifier --answer answer.txt --sources sources.jsonl --json
```

3. Python API:

```python
from rag_citation_verifier import verify_answer

print(verify_answer("Paris is in France [1].", ["Paris is the capital of France."]))
```

## Architecture

Sentences are split, numeric citations extracted, and each claim is fuzzy-matched against its cited sources. Out-of-range citations are reported as broken refs; unsupported claims score below the threshold.

## Usage

CLI flags: `--answer PATH`, `--sources PATH`, `--threshold`, and `--json`. Exit code is `1` when broken references exist.

## License

Apache-2.0. See [LICENSE](LICENSE).
