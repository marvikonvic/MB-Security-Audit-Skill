"""Read-only adapters for documented report subsets. Never resolve report references."""
import re
from xml.etree import ElementTree as ET

from report import require

SOURCES = ("composer", "npm", "pip-audit", "dependabot", "phpstan", "phpcs",
           "psalm", "eslint", "skylos", "trivy", "grype", "sonarqube",
           "playwright", "axe", "github-sarif", "semgrep", "cyclonedx", "spdx",
           "phpunit", "pest")
XML = {"phpunit", "pest"}


def text(value):
    require(isinstance(value, str) and value.strip() and len(value) <= 512, "Invalid field")
    return value


def array(value):
    require(isinstance(value, list), "Expected list")
    return value


def mapping(value):
    require(isinstance(value, dict), "Expected object")
    return value


def observation(name, outcome="REVIEW", version=None):
    record = {"item": text(name), "outcome": outcome}
    if version is not None:
        record["version"] = text(version)
    return record


def junit(raw):
    # Reject declarations before parsing, including non-UTF-8 and entity definitions.
    require("\x00" not in raw and not re.search(r"<!\s*(?:DOCTYPE|ENTITY)", raw, re.I), "Disallowed XML declaration")
    body = re.sub(r'^\s*<\?xml\s+[^?]*\?>', '', raw, count=1)
    require("<?" not in body, "XML instruction")
    parser = ET.XMLPullParser(events=("start", "end"))
    stack = []
    count = 0
    for start in range(0, len(body), 4096):
        parser.feed(body[start:start + 4096])
        for event, node in parser.read_events():
            if event == "start":
                count += 1
                stack.append(node.tag)
                require(count <= 30000 and len(stack) <= 32, "XML limit")
                require(node.tag in {"testsuites", "testsuite", "testcase", "failure", "error",
                                     "skipped", "system-out", "system-err", "properties", "property"},
                        "Unsupported XML element")
                if len(stack) == 1:
                    require(node.tag in {"testsuite", "testsuites"}, "Invalid JUnit root")
                if node.tag in {"failure", "error", "skipped"}:
                    require(stack[-2] == "testcase", "Invalid result parent")
                if node.tag == "testcase":
                    require(stack[-2] == "testsuite", "Invalid test parent")
                require(not any(k.lower().endswith(("href", "src", "schemalocation"))
                                for k in node.attrib), "External XML reference")
            else:
                if node.tag == "testcase":
                    tags = {child.tag for child in node}
                    state = "FAIL" if tags & {"error", "failure"} else "SKIPPED" if "skipped" in tags else "PASS"
                    name = text(node.get("name"))
                    yield observation((node.get("classname", "") + "::" + name).lstrip(":"), state)
                stack.pop()
                node.clear()
    parser.close()
    require(count > 0 and not stack, "Incomplete XML")


def inventory(source, data):
    if source == "cyclonedx":
        require(data["bomFormat"] == "CycloneDX" and data["specVersion"] in
                {"1.4", "1.5", "1.6", "1.7"}, "CycloneDX edition")
        def components(items):
            for item in array(items):
                group = item.get("group")
                name = (text(group) + "/" if group else "") + text(item["name"])
                yield name, text(item["version"])
                yield from components(item.get("components", []))
        yield from components(data["components"])
    else:
        doc = data.get("sbom", data)
        require(doc["spdxVersion"] in {"SPDX-2.2", "SPDX-2.3"}, "SPDX edition")
        for item in array(doc["packages"]):
            yield text(item["name"]), text(item["versionInfo"])


def playwright(suites):
    for suite in array(suites):
        yield from playwright(suite.get("suites", []))
        for spec in array(suite["specs"]):
            for test in array(spec["tests"]):
                status = test["status"]
                require(status in {"expected", "unexpected", "flaky", "skipped"}, "Test outcome")
                results = array(test["results"])
                passed = status == "expected" and results and results[-1]["status"] == "passed"
                outcome = "PASS" if passed else "SKIPPED" if status == "skipped" else "REVIEW"
                yield observation(text(spec["title"]) + " / " + test.get("projectName", "default"), outcome)


def observations(source, data):
    if source in XML:
        yield from junit(data)
    elif source in {"cyclonedx", "spdx"}:
        for name, version in inventory(source, data):
            yield observation(name, "INVENTORY", version)
    elif source == "composer":
        groups = data["advisories"]
        for package, rows in mapping({} if groups == [] else groups).items():
            for item in array(rows):
                yield observation(package + " " + text(item.get("advisoryId") or item.get("cve") or item["title"]))
    elif source == "npm":
        require(data["auditReportVersion"] == 2, "npm audit edition")
        for name, item in mapping(data["vulnerabilities"]).items():
            yield observation(name + " " + text(item["severity"]))
    elif source == "pip-audit":
        packages = data["dependencies"] if isinstance(data, dict) else data
        for package in array(packages):
            if "skip_reason" in package:
                yield observation(package["name"], "SKIPPED")
            else:
                for vuln in array(package["vulns"]):
                    yield observation(text(package["name"]) + " " + text(vuln["id"]),
                                      version=text(package["version"]))
    elif source == "dependabot":
        for alert in array(data):
            yield observation(text(alert["dependency"]["package"]["name"]) + " " +
                              text(alert["security_advisory"]["ghsa_id"]) + " " + text(alert["state"]))
    elif source in {"phpstan", "phpcs"}:
        for path, file in mapping({} if data["files"] == [] else data["files"]).items():
            for item in array(file["messages"]):
                rule = item.get("identifier") or item.get("source") or item["message"]
                yield observation(f"{path}:{item.get('line', '?')} {text(rule)}")
        if source == "phpstan":
            for error in array(data.get("errors", [])):
                yield observation(error)
    elif source == "psalm":
        for item in array(data):
            yield observation(text(item["file_name"]) + " " + text(item["type"]))
    elif source == "eslint":
        for file in array(data):
            for item in array(file["messages"]):
                yield observation(text(file["filePath"]) + " " + text(item.get("ruleId") or item["message"]))
    elif source == "skylos":
        keys = ("findings", "unused_functions", "unused_classes", "unused_imports",
                "unused_variables", "security", "quality", "secrets")
        require(any(k in data for k in keys), "Unknown Skylos report")
        for key in keys:
            for item in array(data.get(key, [])):
                yield observation(key + " " + text(item.get("rule_id") or item.get("name") or item["message"]))
    elif source == "trivy":
        require(data["SchemaVersion"] == 2, "Trivy edition")
        for result in array(data["Results"]):
            text(result["Target"])
            for item in array(result.get("Vulnerabilities", [])):
                yield observation(text(item["PkgName"]) + " " + text(item["VulnerabilityID"]),
                                  version=item.get("InstalledVersion"))
    elif source == "grype":
        for match in array(data["matches"]):
            yield observation(text(match["artifact"]["name"]) + " " + text(match["vulnerability"]["id"]),
                              version=match["artifact"].get("version"))
    elif source == "sonarqube":
        for issue in array(data["issues"]):
            yield observation(text(issue["key"]) + " " + text(issue["rule"]))
    elif source == "playwright":
        yield from playwright(data["suites"])
    elif source == "axe":
        for category in ("violations", "incomplete"):
            for rule in array(data[category] if category == "violations" else data.get(category, [])):
                yield observation(text(rule["id"]), "REVIEW" if category == "violations" else "UNKNOWN")
    elif source in {"github-sarif", "semgrep"}:
        require(data["version"] == "2.1.0", "SARIF edition")
        for run in array(data["runs"]):
            driver = text(run["tool"]["driver"]["name"])
            require(source != "semgrep" or "semgrep" in driver.lower(), "Unexpected SARIF driver")
            for result in array(run["results"]):
                yield observation(driver + " " + text(result["ruleId"]))
    else:
        raise ValueError("Unknown source")
