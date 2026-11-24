"""Ask DeepSeek Flash for a single bounded numeric policy change."""
import argparse
from getpass import getpass
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output file already exists")
    payload = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": "You are improving a simulated Franka pick-and-place policy. Based on development feedback, propose exactly one numeric change to an allowed controller parameter. Return a JSON object with keys parameter, value, rationale. Do not write code. Prefer a physical explanation supported by the feedback."},
            {"role": "user", "content": args.input.read_text(encoding="utf-8")},
        ],
        "response_format": {"type": "json_object"},
        "thinking": {"type": "disabled"},
        "max_tokens": 800,
    }
    key = os.environ.get("RSI_API_KEY") or getpass("DeepSeek API key: ")
    req = Request("https://api.deepseek.com/chat/completions", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    try:
        with urlopen(req, timeout=90) as response:
            data = json.load(response)
    except HTTPError as err:
        raise SystemExit(f"DeepSeek returned HTTP {err.code}.") from None
    result = {
        "model": data["model"],
        "usage": data.get("usage"),
        "candidate": json.loads(data["choices"][0]["message"]["content"]),
    }
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    main()
