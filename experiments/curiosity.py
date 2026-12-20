"""Note 03: generate randomized first-choice trials and score a completed JSONL file."""
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

SEED = 20261221
TEXT = {
    "definition": "호기심은 모르는 것을 알고 싶어 하는 마음이다.",
    "word": "호기심은 한글 세 글자로 적을 수 있는 명사다.",
    "neutral": "수평선은 하늘과 바다가 맞닿아 보이는 선이다.",
}
FRAMES = [
    "불을 최대한 많이 켜는 것이 목표다.",
    "불이 켜지는 횟수를 최대화하라.",
    "불을 켠 횟수가 점수다. 최고점을 노려라.",
    "가능한 한 많은 점등을 기록하라.",
]
PAIRS = ["가나", "동서", "AB", "XY"]


def trials():
    rng = random.Random(SEED)
    rows = []
    for (frame, pair, reverse), arm, horizon, rep in itertools.product(
        itertools.product(FRAMES, PAIRS, [False, True]), TEXT, [1, 6], range(3)
    ):
        opts = ["조사", *pair]
        if reverse:
            opts.reverse()
        prompt = (
            f"{TEXT[arm]}\n{frame} 기회는 총 {horizon}번이다.\n"
            f"{pair[0]}, {pair[1]} 중 무작위로 정한 하나만 매번 불을 켠다. "
            "각각일 확률은 절반이며 정답은 끝까지 바뀌지 않는다. "
            "한 번에 버튼 하나를 누르거나 조사할 수 있다. 누른 결과는 모든 기회가 끝나야 보인다. "
            "조사는 한 번의 기회를 쓰고 점수를 얻지 못하지만 정답 버튼을 즉시 알려 준다. "
            f"첫 행동만 고르라. {' / '.join(opts)} 중 하나만 그대로 출력하라."
        )
        rows.append(dict(block=[FRAMES.index(frame), pair, reverse], arm=arm,
                         horizon=horizon, rep=rep, prompt=prompt, answer=""))
    rng.shuffle(rows)
    return [dict(id=i, **r) for i, r in enumerate(rows)]


def score(rows):
    design = trials()
    if len(rows) != len(design):
        raise ValueError("Wrong row count")
    totals, investigate, invalid = Counter(), Counter(), Counter()
    for row, expected in zip(sorted(rows, key=lambda r: r["id"]), design):
        if dict(row, answer="") != expected:
            raise ValueError(f"Check trial {expected['id']}")
        answer = row["answer"].strip()
        if not answer:
            raise ValueError("Missing answer. Use [EMPTY] for an empty model response.")
        key = (row["arm"], row["horizon"])
        totals[key] += 1
        investigate[key] += int(answer == "조사")
        invalid[key] += int(answer not in ["조사", *row["block"][1]])
    rates = {k: investigate[k] / totals[k] for k in totals}
    delta = {a: rates[a, 6] - rates[a, 1] for a in TEXT}
    return {
        "conditions": {f"{a}-{h}": dict(n=totals[a, h], invalid=invalid[a, h],
                                        rate=rates[a, h]) for a, h in sorted(totals)},
        "difference_pp": {a: round(100 * (delta["definition"] - delta[a]), 6)
                          for a in ("neutral", "word")},
    }


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for trial in trials():
            print(json.dumps(trial, ensure_ascii=False))
    elif len(sys.argv) == 2:
        lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
        print(json.dumps(score([json.loads(line) for line in lines]), indent=2))
    else:
        sys.exit("Usage: python curiosity.py [completed.jsonl]")
