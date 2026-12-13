"""CLI for rag-citation-verifier."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import verify_answer


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-citation-verifier", description="Verify [n] citations against source chunks."
    )
    p.add_argument("--answer", type=Path, required=True)
    p.add_argument(
        "--sources",
        type=Path,
        required=True,
        help="JSONL with text fields in citation order, or a JSON list",
    )
    p.add_argument("--threshold", type=float, default=0.45)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load_sources(path):
    text = Path(path).read_text(encoding="utf-8")
    stripped = text.strip()
    if stripped.startswith("["):
        data = json.loads(stripped)
        return [str(x.get("text", x)) if isinstance(x, dict) else str(x) for x in data]
    sources = []
    for line in stripped.splitlines():
        if line.strip():
            item = json.loads(line)
            sources.append(
                str(item.get("text", item.get("content", "")))
                if isinstance(item, dict)
                else str(item)
            )
    return sources


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        answer = args.answer.read_text(encoding="utf-8")
        report = verify_answer(answer, _load_sources(args.sources), threshold=args.threshold)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(
                f"supported {report['supported']}/{report['total']} broken={report['broken_refs']}"
            )
            for claim in report["claims"]:
                mark = "ok" if claim["supported"] else "FAIL"
                print(f"{mark} [{claim['best_score']}] {claim['claim']}")
        return 1 if report["broken_refs"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
