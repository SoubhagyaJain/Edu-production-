"""Compare authoring payloads independently of whitespace or model credentials."""

import argparse
import json
from pathlib import Path


def size(path, encode):
    raw = path.read_text("utf-8-sig")
    source = json.loads(raw)
    visuals = {k: source[k] for k in ("symbols", "layers", "tracks") if k in source}
    result = {"lines": len(raw.splitlines())}
    for label, value in [("story", source), ("visuals", visuals)]:
        text = json.dumps(
            value, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        )
        result[label + "_bytes"] = len(text.encode())
        if encode:
            result[label + "_tokens"] = len(encode(text))
    return result


def compare(before, after, encode=None):
    a, b = size(before, encode), size(after, encode)
    return {
        "before": a,
        "after": b,
        "reduction_percent": {k: round(100 * (1 - b[k] / a[k]), 2) for k in a if a[k]},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument(
        "--tokens", action="store_true", help="Use optional tiktoken o200k_base"
    )
    args = parser.parse_args()
    encode = None
    if args.tokens:
        import tiktoken

        encode = tiktoken.get_encoding("o200k_base").encode_ordinary
    print(json.dumps(compare(args.before, args.after, encode), indent=2))
