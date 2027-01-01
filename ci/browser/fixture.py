"""Build local synthetic release reports for the dashboard smoke test."""
from datetime import date, timedelta
from pathlib import Path
import base64
import sys
import shutil

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from report import evaluate, write_reports
from compliance import prepare
from portfolio import build, export
from test_portfolio import audiences
from professional_exports import html
from report_languages import LANGUAGES, labels


def sample_status(index, failures):
    if index < failures:
        return "FAIL"
    if index in (4, 9):
        return "WARN"
    if index in (5, 10, 16):
        return "MANUAL"
    return "PASS"


def sample_rows(day, codes, titles, failures):
    rows = []
    for i, code in enumerate(codes):
        status = sample_status(i, failures)
        row = dict(id=code, title=titles[i], status=status, verification="UNVERIFIED" if status=="MANUAL" else "POLICY_VERIFIED",
                   review="NOT_REVIEWED", evidence="Demo record "+code+" <example> password=syntheticOnly")
        if status in ("FAIL","WARN"):
            row.update(owner=["Platform","Operations","Security"][i%3],confidence="High",effort="2h",
                       severity=("High" if i<2 else "Medium") if status=="FAIL" else "Low",
                       deadline=str(day+timedelta(days=i*5-2)), impact="Review required",
                       fix="Priložiti potvrdu vlasnika",retest="Confirm new record")
        if status=="PASS":
            row["retest_evidence"]="Synthetic record"
        rows.append(row)
    return rows


def generate(out):
    today = date.today()
    history = []
    baseline = None
    titles = [
        "Revizija administratorskih prava", "Potvrda druge prijave", "Rok trajanja sesije",
        "Raspodela integracionih privilegija", "Registar modula", "Privatni podaci u kešu",
        "Potvrda verzije izdanja", "Evidencija odobrenja", "Izolacija izvršilaca",
        "Vežba oporavka podataka", "Kopije baze", "Rok oporavka",
        "Plan održavanja paketa", "Provera podrške", "Razvojne zavisnosti",
        "Dozvole klijenata", "Ugovor odgovora", "Evidencija verzija",
    ]
    codes = "AUTH.20 AUTH.15 AUTH.13 MAG.10 MAG.13 MAG.11 CI.06 CI.08 CI.09 BACKUP.03 BACKUP.01 BACKUP.04 DEP.01 DEP.07 DEP.06 REST.03 REST.05 REST.01".split()
    for n, failures in enumerate([9, 7, 8, 5, 3]):
        day = today - timedelta(days=7 * (4-n))
        revision = "v2." + str(n+1)
        meta = dict(project="Atlas-Commerce", env="staging", revision=revision)
        plan = dict(meta, mode="COMPLIANCE", scope="Synthetic commerce review", catalog="1.2",
                    controls=codes, required=[codes[0]], standard="NIST,GDPR")
        if baseline:
            plan["base_ref"] = baseline["revision"]
        rows = sample_rows(day, codes, titles, failures)
        prepare(plan,rows,[])
        data=dict(meta,run_date=str(day),rows=rows,tools="MB 3.1.11",limits="Synthetic evidence",stop="NONE")
        exceptions = dict(project=plan["project"],env=plan["env"],accepted=[],false_positives=[])
        if n==4:
            exceptions["accepted"].append(dict(id=codes[1],revision=revision,owner="Operations",
                ticket="OPS-42",approved=str(day),expires=str(day+timedelta(days=7)),
                reason="Scheduled change",compensation="Manual review"))
        result,baseline=evaluate(plan,data,baseline,exceptions)
        if n==4:
            write_reports(out,result,baseline,exceptions,history=history,organization="Atlas Group")
            logo = out / "logo.png"
            logo.write_bytes(base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGMwLp8JAAIkAUSAgrgxAAAAAElFTkSuQmCC"))
            write_reports(out / "branded", result, baseline, exceptions, logo=logo)
        history.append(result)


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
    from test_scoring import gap_fixture
    plan, data = gap_fixture()
    result, snapshot = evaluate(plan, data)
    write_reports(Path(sys.argv[1]) / "gaps", result, snapshot, {})

    manifest = Path(__file__).resolve().parents[2]/"assets/portfolio/manifest.json"
    export(Path(sys.argv[1])/"portfolio", *build(manifest, "PORTFOLIO_REVIEW"))
    export(Path(sys.argv[1])/"client", *build(manifest, "CLIENT_REPORT", "Atlas", language="sr-Latn"))

    folder = Path(sys.argv[1])/"audiences"
    folder.mkdir()
    samples = shutil.copytree(manifest.parent, folder/"samples")
    for n, model in enumerate(audiences(samples)):
        lang = LANGUAGES[n % len(LANGUAGES)]
        page = html(dict(model, language=lang), [], labels(lang))
        (folder/(model["kind"]+".html")).write_text(page, encoding="utf8")
