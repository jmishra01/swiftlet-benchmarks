"""The input texts, and the values that every parser must return for them."""

import json
import operator
import random


def arithmetic_text(rng: random.Random, size: int) -> str:
    parts = [str(rng.randint(1, 9999))]
    length = len(parts[0])
    while length < size:
        part = f" {rng.choice('+-*/')} {rng.randint(1, 9999)}"
        parts.append(part)
        length += len(part)
    return "".join(parts)


def json_text(rng: random.Random, size: int) -> str:
    records = []
    length = 0
    while length < size:
        number = len(records)
        records.append(
            {
                "id": number,
                "name": f"user {rng.randint(1, 9999)}",
                "score": round(rng.uniform(-100, 100), 3),
                "active": rng.random() < 0.5,
                "manager": None,
                "tags": [f"tag{rng.randint(1, 99)}" for _ in range(rng.randint(0, 4))],
                "address": {"city": "Pune", "zip": str(rng.randint(10000, 99999))},
            }
        )
        length += len(json.dumps(records[-1])) + 2
    return json.dumps(records)


OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}


def arithmetic_value(text):
    """The expected value, without any parsing library: `*` and `/` bind tighter."""
    parts = text.split()
    terms, signs = [int(parts[0])], []
    for op, word in zip(parts[1::2], parts[2::2]):
        if op in "*/":
            terms[-1] = OPS[op](terms[-1], int(word))
        else:
            signs.append(op)
            terms.append(int(word))
    result = terms[0]
    for op, term in zip(signs, terms[1:]):
        result = OPS[op](result, term)
    return result


def build(sizes=(100, 25_000)):
    """Return `{name: [(text, expected value), ...]}`."""
    workloads = {}
    for name, generate, expected in (
        ("JSON", json_text, json.loads),
        ("Arithmetic", arithmetic_text, arithmetic_value),
    ):
        texts = [generate(random.Random(size), size) for size in sizes]
        workloads[name] = [(text, expected(text)) for text in texts]
    return workloads
