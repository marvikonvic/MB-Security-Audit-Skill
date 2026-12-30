"""Review guidance for selected obligations. No decisions are inferred from evidence."""
import re

from catalog import load_rows
import specifications

# Each group identifies related obligations and an example of reusable evidence.
LINKS = (
    ("DEP.08 CI.07", "Change and release record with separate disposition and pipeline result"),
    ("AUTH.15 MFA.01 MAG.03", "Privileged role register with policy, enrollment and provider results"),
    ("AUTH.03 AUTH.10 WEB.12", "Login limit settings, throttle results and alert receipt"),
    ("AUTH.16 MFA.03", "Factor replacement verification record"),
    ("APP.01 LAR.04 WPL.03", "Query review by framework and component"),
    ("APP.02 MEX.02 HYVA.03 WPL.04 LAR.03", "Rendering context and output review"),
    ("APP.21 MAG.11 CF.03 VCL.03", "Cache isolation results by layer"),
    ("APP.23 HOOK.01", "Authenticated event register by sender"),
    ("APP.24 HOOK.03 EC.07", "Replay records with event and transaction counts"),
    ("APP.29 BACKUP.02 MYSQL.06", "Encryption inventory with storage grants and copy locations"),
    ("AUTH.07 MEX.04 WPL.01", "Request method and form protection records"),
    ("APP.22 LAR.01", "Writable field and model allowlists"),
    ("AUTH.19 LAR.13", "Tenant access results by request and job"),
    ("CI.03 GLCI.04", "Build inputs and revision pins"),
    ("DEP.04 MARKET.02 SUPPLY.05", "Build manifest and component inventory"),
    ("PRIV.02 RET.01 RET.04", "Retention schedule with restore reconciliation"),
    ("PRIV.13 EMAIL.01 EMAIL.08", "Message inventory by service and purpose"),
    ("MAG.05 HYVA.04 WEB.04", "Enforcement state by page and policy"),
    ("LINUX.04 FPM.01", "Pool owner and identity assignments"),
    ("SEC.06 MAG.09 LAR.06", "Redacted environment key inventory"),
    ("DB.04 MYSQL.02", "Connection policy by service and replication link"),
    ("BACKUP.03 BACKUP.04 DR.07", "Restore exercise report and action log"),
)
# No existing ID has been retired. A future replacement must list the prior ID.
SUPERSEDES = {}

VAGUE = re.compile(
    r"\b(?:appropriate|adequate|sufficient|as needed|best practices|properly|securely|"
    r"required protection|where possible|TBD|TODO)\b", re.I
)
FIELDS = ("objective", "applicability", "PASS", "WARN", "FAIL", "required_evidence",
          "verification", "remediation", "retest", "MANUAL", "BLOCKED", "SKIPPED", "N/A")


def replacements(edges, known):
    parents = {}
    for current, prior in edges.items():
        if current not in known or not prior:
            raise ValueError("Invalid replacement")
        for old in prior:
            if old not in known or old in parents:
                raise ValueError("Unknown or ambiguous predecessor")
            parents[old] = current
    resolved = {}
    for key in parents:
        target = key
        visited = set()
        while target in parents:
            if target in visited:
                raise ValueError("Circular replacement")
            visited.add(target)
            target = parents[target]
        resolved[key] = target
    return resolved


def canonical_map():
    keys = set(SUPERSEDES)
    for prior in SUPERSEDES.values():
        keys.update(prior)
    return replacements(SUPERSEDES, keys)


def distinct(ids, aliases=None):
    """Reject duplicate obligations before grouping or assigning risk weights."""
    if aliases is None:
        aliases = canonical_map()
    seen = set()
    for key in ids:
        canonical = aliases.get(key, key)
        if canonical in seen:
            raise ValueError(f"Duplicate obligation {canonical}")
        seen.add(canonical)


def validate_guides(guides):
    criteria = set()
    for key, row in guides.items():
        for field in ("related_controls", "shared_evidence", "canonical_control", "supersedes", "deprecated"):
            if field not in row:
                raise ValueError(f"Missing {field} for {key}")
        specifications.validate(row, key)
        if any(row.get(k) != row[v] for k, v in specifications.ALIASES.items()):
            raise ValueError(f"Inconsistent criteria for {key}")
        links = row["related_controls"]
        if key in links or len(set(links)) != len(links) or set(links) != set(row["shared_evidence"]):
            raise ValueError(f"Inconsistent relationships for {key}")
        for field in FIELDS:
            value = row.get(field)
            if not isinstance(value, str) or len(value.split()) < 2 or VAGUE.search(value):
                raise ValueError(f"Missing or ambiguous {field} for {key}")
        criterion = " ".join(row["PASS"].casefold().split())
        if criterion in criteria:
            raise ValueError(f"Repeated criterion for {key}")
        criteria.add(criterion)


def guidance(profiles, ids):
    known = set()
    selected = set(ids)
    for code, path in profiles.items():
        if any(k.partition(".")[0] == code for k in selected):
            known.update(load_rows(path))
    aliases = canonical_map()
    distinct(ids, aliases)
    guides = {}
    for key in ids:
        if key not in known:
            raise ValueError(f"Unknown control {key}")
        spec = specifications.edition(key)
        legacy = {k: spec[v] for k, v in specifications.ALIASES.items()}
        guides[key] = dict(spec, **legacy, shared_evidence={},
                           canonical_control=aliases.get(key, key), deprecated=key in aliases,
                           supersedes=list(SUPERSEDES.get(key, ())))
    for group, source in LINKS:
        keys = group.split()
        if (len(keys) < 2 or len(set(keys)) != len(keys) or not source.strip()
                or any(key.partition(".")[0] not in profiles for key in keys)):
            raise ValueError(f"Invalid relationship {group}")
        for key in keys:
            if key in guides:
                for other in keys:
                    if other != key:
                        guides[key]["shared_evidence"][other] = source
    validate_guides(guides)
    return guides
