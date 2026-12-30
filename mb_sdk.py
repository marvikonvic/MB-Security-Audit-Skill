"""Public v1 Python API. Only JSON data crosses the isolated interpreter boundary."""
import json
from pathlib import Path
import subprocess
import sys

API_VERSION = 1


class AuditError(ValueError):
    """The installation, request or response could not be verified."""


def _request(action, pin, **fields):
    worker = Path(__file__).resolve().parent / "scripts/sdk_worker.py"
    try:
        payload = json.dumps(dict(api=API_VERSION, action=action, pin=pin, **fields),
                             allow_nan=False, ensure_ascii=False).encode()
        if len(payload) > 8 * 1024 * 1024:
            raise AuditError("Request exceeds 8 MiB")
        process = subprocess.run([sys.executable, "-I", "-B", str(worker)], input=payload,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=90)
        if process.returncode:
            raise AuditError("Request rejected")
        reply = json.loads(process.stdout)
        if type(reply["api"]) is not int or reply["api"] != API_VERSION:
            raise AuditError("Unsupported response")
        return reply["result"]
    except (OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.SubprocessError):
        raise AuditError("Check the local installation and SDK v1 request") from None


def capabilities(*, manifest_sha256=None):
    """Return compatible catalogs, Engine pin and reviewed plugin permissions."""
    return _request("capabilities", manifest_sha256)


def assess(plan, data, *, as_of, preset="default", layers=None, base=None,
           exceptions=None, plugins=(), manifest_sha256=None, approval_request=None,
           review_pin=None, include_precision=False):
    """Evaluate one approved local scope at an explicit ISO date. No files are created."""
    return _request("assess", manifest_sha256, plan=plan, data=data, base=base,
                    exceptions=exceptions, preset=preset, layers={} if layers is None else layers,
                    as_of=as_of, plugins=plugins, approval_request=approval_request,
                    review_pin=review_pin, include_precision=include_precision)
