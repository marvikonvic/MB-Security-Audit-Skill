"""Apply reporting preferences to a separate distribution subset."""
import shutil
from tempfile import TemporaryDirectory
from pathlib import Path

from scripts.portfolio import project_view
from scripts.professional_exports import export
from scripts.risk import score


def distribution(folder, result, rules, reviewer):
    plan = result["plan"]
    item = dict(entry=dict(plan, technology="MB"), date=result["input"]["run_date"],
                rows={r["id"]: r for r in result["input"]["rows"]}, rating=score(result, {}),
                result=result, tasks={}, overdue=None)
    view = project_view("Internal", plan["project"], plan["env"], [item], "technical")
    latin = rules["language"] == "sr-Latn"
    brand = dict(company=plan["project"], color="#14565b", font="sans", reviewer=reviewer,
                 classification="Interno" if latin else "Internal",
                 watermark="PREGLED" if latin else "REVIEW", number=plan["revision"])
    model = dict(kind="technical", language=rules["language"], brand=brand,
                 groups=[dict(client="Internal", views=[view])], history=[item["date"]])
    with TemporaryDirectory(dir=folder) as tmp:
        source = Path(tmp)/"all"
        export(source, model, [])
        folder.joinpath("distribution").mkdir()
        for path in source.iterdir():
            if path.suffix[1:] in rules["formats"]:
                shutil.copyfile(path, folder/"distribution"/path.name)
