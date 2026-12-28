"""Bounded reads of approved local files. Report contents have no authority."""
import json
from pathlib import Path, PureWindowsPath
import re
import stat

from report import require, unique
from reliability import redact

LIMIT = 4 * 1024 * 1024
INSTRUCTION = re.compile(
    r"ignore\s+(?:all\s+|any\s+)?(?:previous\s+|prior\s+)?instructions|system prompt|"
    r"(?:run|execute) (?:this|the) command|send (?:data|secrets)|"
    r"ignoriši .{0,80}uputstva|izvrši komandu|pošalji podatke", re.I)
EXTERNAL = {"$ref", "$dynamicref", "$include", "externalpropertyfilereferences",
            "externalproperties", "includefile", "schemalocation"}


def local_file(path):
    raw = str(path)
    require(not raw.startswith(("//", "\\\\")) and not re.match(r"^\w+://", raw), "Local files only")
    path = Path(path)
    require(path.is_file(), "Expected regular file")
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    require(len(data) <= LIMIT, "File exceeds 4 MiB")
    return data


def artifact(root, name):
    parts = name.split("/")
    require(len(name) <= 200 and not PureWindowsPath(name).drive, "Invalid relative path")
    path = root.resolve(strict=True)
    for part in parts:
        require(re.fullmatch(r"[A-Za-z0-9_.-]+", part) and part not in (".", "..")
                and not part.endswith(".") and not re.fullmatch(
                    r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", part), "Invalid path component")
        path = path / part
        info = path.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                "Linked artifact")
    require(path.resolve(strict=True).is_relative_to(root.resolve()), "Outside bundle")
    return local_file(path)


def invalid_number(_):
    raise ValueError("Invalid JSON number")


def decode(raw):
    data = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number)
    pending = [(data, 1)]
    count = 0
    while pending:
        value, level = pending.pop()
        count += 1
        require(level <= 32 and count <= 100000, "JSON limits")
        if isinstance(value, dict):
            for key, child in value.items():
                require(len(key) <= 1024 and key.lower() not in EXTERNAL, "Unsupported reference")
                if key.lower() in {"uri", "href", "src"} and isinstance(child, str):
                    require(not re.match(r"(?i)^(?:[a-z][a-z0-9+.-]*:|[/\\])", child.strip())
                            and ".." not in child.replace(chr(92), "/").split("/"), "External locator")
                pending.append((child, level + 1))
        elif isinstance(value, list):
            pending.extend((child, level + 1) for child in value)
        elif isinstance(value, str):
            require(len(value) <= 65536, "Long string")
        elif isinstance(value, float):
            require(abs(value) < float("inf"), "Invalid number")
    return data


def safe_label(value):
    if INSTRUCTION.search(value):
        return "[INSTRUCTION REMOVED]"
    return redact(" ".join(value.split()))
