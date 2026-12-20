"""Note 04: compare review policies on the same 20 draft confidences."""
import json
import sys
from pathlib import Path


def bucket(p):
    if type(p) not in (int, float) or not 0 <= p <= 1:
        raise ValueError("Expected confidence in [0, 1]")
    return min(4, int(p * 5))


def select(confidence, practice):
    if len(confidence) != 20:
        raise ValueError("Expected 20 draft confidence values")
    counts, correct = [0] * 5, [0] * 5
    for p, hit in practice:
        b = bucket(p)
        if type(hit) is not int or hit not in (0, 1):
            raise ValueError("Expected a practice label of 0 or 1")
        counts[b] += 1
        correct[b] += hit

    def calibrated(p):
        b = bucket(p)
        return correct[b] / counts[b] if counts[b] >= 10 else p

    adjusted = list(map(calibrated, confidence))
    raw = sorted(range(20), key=lambda i: (confidence[i], i))[:10]
    memory = sorted(range(20), key=lambda i: (adjusted[i], confidence[i], i))[:10]
    return {"C": raw, "D": memory, "overlap": len(set(raw) & set(memory))}


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(select(**data)))
