"""The JSON parser of the standard library, as a reference."""

import json


PARSERS = [
    ("json.loads (C, JSON only)", None, lambda: json.loads, None),
]
