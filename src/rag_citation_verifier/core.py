"""Verify numeric [n] citations against indexed sources."""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher

_CITATION = re.compile(r"\[(\d+)\]")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")


@dataclass(frozen=True, slots=True)
class CitationCheck:
    claim: str
    citations: tuple[int, ...]
    supported: bool
    best_score: float
    positions: tuple[int, ...] = ()

    def to_dict(self):
        return {
            "claim": self.claim,
            "citations": list(self.citations),
            "supported": self.supported,
            "best_score": round(self.best_score, 4),
        }


def _similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def verify_answer(answer, sources, threshold=0.45):
    checks = []
    for sentence in _SENTENCE.split(answer.strip()):
        if not sentence:
            continue
        numbers = [int(x) for x in _CITATION.findall(sentence)]
        claim_text = _CITATION.sub("", sentence).strip()
        best = 0.0
        positions = []
        for number in numbers:
            if 1 <= number <= len(sources):
                positions.append(number)
                score = _similarity(claim_text, sources[number - 1])
                best = max(best, score)
        checks.append(
            CitationCheck(claim_text, tuple(numbers), best >= threshold, best, tuple(positions))
        )
    return {
        "claims": [c.to_dict() for c in checks],
        "total": len(checks),
        "supported": sum(1 for c in checks if c.supported),
        "broken_refs": sorted(
            {n for c in checks for n in c.citations if n < 1 or n > len(sources)}
        ),
    }


def broken_references(answer, source_count):
    used = {int(x) for x in _CITATION.findall(answer)}
    return sorted(n for n in used if n < 1 or n > source_count)
