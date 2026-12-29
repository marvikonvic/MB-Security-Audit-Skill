"""Review guidance for selected obligations. No decisions are inferred from evidence."""
import re

from catalog import load_rows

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

REMEDIES = {
    "ADOBE": "Reconcile company assignments, limits and approval periods with the signed B2B register",
    "AI": "Remove unapproved data or permissions and record the revised model governance decision",
    "AMQP": "Align broker routing, delivery and retention settings with the queue owner's contract",
    "APACHE": "Restrict effective directory grants and override directives to published scope",
    "APP": "Align the affected handler or storage setting with its approved contract and add a regression case",
    "AUTH": "Correct role, token or session policy and reconcile active grants with the identity register",
    "BACKUP": "Correct backup job scope, isolation or alert routing and obtain a new isolated drill record",
    "CF": "Align effective zone, origin and token settings with the authorized zone record",
    "CI": "Correct the trusted workflow or branch rule and capture the next approved build record",
    "CPANEL": "Reconcile panel assignments and scheduled settings with the hosting agreement",
    "DB": "Narrow effective database privileges and enforce the approved connection policy",
    "DEP": "Reconcile the dependency register and build inputs with the supported version policy",
    "DOCKER": "Reduce runtime grants or correct the image and mount specification",
    "DR": "Update the recovery runbook and obtain owner sign-off on the next exercise results",
    "EC": "Correct the order transition or entitlement rule and reconcile affected transaction records",
    "EDGE": "Restrict the zone change to authorized scope and record owner and closure dates",
    "ELASTIC": "Align index lifecycle and access grants with the retention register",
    "EMAIL": "Correct domain or audience settings and reconcile affected delivery or suppression records",
    "ERP": "Correct field mappings or retry handling and reconcile source and destination totals",
    "FPM": "Correct the affected pool directive and document isolation and resource limits",
    "GHA": "Limit workflow trust and grants to approved repositories, refs and environments",
    "GLCI": "Limit pipeline variables, runners and artifacts to approved environments and projects",
    "GQL": "Narrow schema exposure or resource limits to the approved consumer contract",
    "HOOK": "Align sender and delivery rules with the event contract and reconcile prior deliveries",
    "HTTPD": "Correct module, handler or worker settings against the approved host configuration",
    "HYVA": "Update the affected compatibility or rendering rule and capture storefront and checkout results separately",
    "HYVAC": "Reconcile checkout component behavior with the approved checkout flow",
    "K8S": "Align bindings and workload restrictions with the namespace owner register",
    "KV": "Correct per-tenant data service grants, limits and persistence settings",
    "LAMINAS": "Revise the module configuration and document which application components inherit it",
    "LAR": "Correct the relevant application policy and verify the effective production configuration record",
    "LINUX": "Correct service settings or ownership and update the host maintenance record",
    "MAG": "Align the affected Magento installation setting or component with the approved release baseline",
    "MARIA": "Correct database roles or durability settings and reconcile retained records",
    "MARKET": "Correct the submission and link the review decision to the revised package digest",
    "MEX": "Correct the extension declaration or handler and supply updated compatibility results",
    "MFA": "Reconcile enrollment and factor lifecycle settings with the privileged identity register",
    "MYSQL": "Correct effective server grants or storage settings across all affected instances",
    "NGINX": "Correct server and location mappings for the affected virtual host",
    "NGPOL": "Correct the inherited directive and capture the effective location configuration",
    "OIDC": "Update the client registration or grant policy and retire obsolete authorizations",
    "OSIDX": "Align cluster assignments and lifecycle settings with the approved index register",
    "OVH": "Reconcile provider assignments and escalation records with the infrastructure owner",
    "PAY": "Correct processor rules and reconcile affected authorizations and settlements",
    "PRIV": "Obtain an owner decision for the affected processing purpose and correct the documented workflow and records",
    "QUEUE": "Reconcile broker grants and assign an owner and deadline for pending work",
    "REDIS": "Isolate client permissions and align key lifetimes with the session policy",
    "REST": "Reconcile the published API contract with consumer permissions and version support",
    "RET": "Correct retention triggers and reconcile affected copies and deletion receipts",
    "S3": "Limit bucket policies and object lifecycle settings to the approved collection register",
    "SAAS": "Correct the tenant lifecycle rule and reconcile membership and retained data",
    "SEARCH": "Restrict index visibility and fields to the approved organization mapping",
    "SEC": "Remove unauthorized secret access and record replacement of any exposed credential",
    "SUPPLY": "Restore the approved artifact chain and document each handover by digest",
    "SYMFONY": "Reconcile effective framework configuration with the approved route and service map",
    "VARNISH": "Restrict cache eligibility or purge permissions to approved routes and operators",
    "VCL": "Correct cache variation or invalidation rules and retain separate user and tenant results",
    "WEB": "Align response policy and deployment settings with the approved public surface",
    "WOO": "Correct extension grants and recipient assignments against the store register",
    "WP": "Align component versions, roles and file settings with the approved site baseline",
    "WPL": "Correct the affected plugin entry point and document the authorization or data handling change",
}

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


FOCUS = {
    "APP.29": (
        "Include persistent sensitive data and every derived copy, even short-lived exports.",
        "Reconcile storage IDs to encryption state and actual key grants. A policy alone cannot establish coverage.",
        "Encrypt uncovered copies and remove key grants outside the approved role list.",
        "Check a new export and a retained copy against current grants and the complete inventory.",
    ),
    "DEP.08": (
        "Include each change to direct or transitive dependencies in the reviewed revision.",
        "Match dependency diffs to dated owner dispositions, including rejected updates.",
        "Assign each unresolved change to an owner for a documented risk decision.",
        "Reconcile the revised diff and dispositions, including an indirect update.",
    ),
    "CI.07": (
        "Include each release pipeline that ships dependencies.",
        "Trace each released artifact digest to a required check and a retained result on its exact revision.",
        "Require the pipeline check before promotion and retain its revision-bound output.",
        "Check the next release record and a synthetic missing-result rejection.",
    ),
    "AUTH.15": (
        "Include all privileged roles, even those with no active members.",
        "Compare the complete role register with the approved MFA policy and its effective dates.",
        "Submit uncovered roles to the policy owner for explicit inclusion.",
        "Reconcile every role, including a newly added role, to the revised policy.",
    ),
    "MFA.01": (
        "Include active privileged accounts and every sign-in path in scope.",
        "Join the roster to enrollments and review recorded single-factor denials for every path.",
        "Enroll missing identities and enforce MFA on uncovered routes.",
        "Review fresh positive and negative sign-in results for the affected role and alternate path.",
    ),
}


def rubric(key, name, criterion, evidence):
    goal = criterion.rstrip(".")
    row = {
        "objective": f"Verify in {name} — {goal}",
        "applicability": f"Within {name}, include every instance of the operation or asset named in the criterion in the approved scope.",
        "PASS": goal,
        "FAIL": f"A verified counterexample contradicts this requirement — {goal}",
        "WARN": "All mandatory conditions hold but a documented advisory target is missed. Cite target and deviation. Medium impact or lower only.",
        "MANUAL": "Record inconclusive, stale or conflicting evidence and the owner needed to resolve it.",
        "BLOCKED": "Identify unavailable evidence or access, responsible owner and next request.",
        "SKIPPED": "Explain why the planned check was incomplete and name its owner.",
        "N/A": "Cite the approved inventory and reason that the operation or asset is absent.",
        "required_evidence": evidence,
        "verification": f"Match dated {evidence} to the reviewed revision and scope. Compare each instance against every clause and record exceptions.",
        "remediation": REMEDIES[key.split(".")[0]] + ". Confirm the correction against " + evidence,
        "retest": f"Obtain fresh {evidence} for the corrected revision. Recheck the failed instance and a boundary case, recording actual and expected results.",
    }

    if key in FOCUS:
        row["applicability"], row["verification"], row["remediation"], row["retest"] = FOCUS[key]
    return row


def validate_guides(guides):
    criteria = set()
    for key, row in guides.items():
        for field in ("related_controls", "shared_evidence", "canonical_control", "supersedes", "deprecated"):
            if field not in row:
                raise ValueError(f"Missing {field} for {key}")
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
    known = {}
    for path in profiles.values():
        name = path.read_text("utf8").splitlines()[0].lstrip("# ")
        for key, (criterion, evidence) in load_rows(path).items():
            known[key] = (name, criterion, evidence)
    aliases = replacements(SUPERSEDES, known)
    distinct(ids, aliases)
    guides = {}
    for key in ids:
        if key not in known:
            raise ValueError(f"Unknown control {key}")
        guides[key] = dict(rubric(key, *known[key]), related_controls=[], shared_evidence={},
                           canonical_control=aliases.get(key, key), deprecated=key in aliases,
                           supersedes=list(SUPERSEDES.get(key, ())))
    for group, source in LINKS:
        keys = group.split()
        if len(keys) < 2 or len(set(keys)) != len(keys) or not set(keys) <= known.keys() or not source.strip():
            raise ValueError(f"Invalid relationship {group}")
        for key in keys:
            if key in guides:
                for other in keys:
                    if other != key:
                        guides[key]["related_controls"].append(other)
                        guides[key]["shared_evidence"][other] = source
    validate_guides(guides)
    return guides
