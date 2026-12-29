"""Private subprocess entry point for mb_sdk. Accept one bounded JSON request."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]


def main():
    from skill_inventory import inspect_files
    limit = 8 * 1024 * 1024
    raw = sys.stdin.buffer.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Oversized request")
    request = json.loads(raw.decode("utf8"))
    pin = request.pop("pin")
    if not inspect_files(ROOT, pin)["ok"]:
        raise ValueError("Invalid installation")
    from sdk_runtime import API, capabilities, assess
    api = request.pop("api")
    action = request.pop("action")
    if type(api) is not int or api != API:
        raise ValueError("Unsupported API")
    if action == "capabilities" and not request:
        result = capabilities()
    elif action == "assess" and isinstance(request.get("as_of"), str):
        from reliability import redact
        result, _ = assess(**request)
        result = redact(result)
    else:
        raise ValueError("Invalid request")
    response = json.dumps(dict(api=API, result=result), allow_nan=False, ensure_ascii=False).encode()
    if len(response) > 32 * 1024 * 1024:
        raise ValueError("Oversized response")
    sys.stdout.buffer.write(response)


if __name__ == "__main__":
    main()
