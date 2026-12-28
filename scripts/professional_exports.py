"""Offline outputs. Renderers receive only the selected audience view."""
import base64
import csv
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET

from professional_pdf import pdf
from docx import Document
from docx.shared import Inches, RGBColor
import xlsxwriter
from report import clean, require
from report_languages import labels


def heading(view):
    return " · ".join(view[k] for k in ("client", "project", "env", "revision", "technology"))


def sections(model, t):
    for group in model["groups"]:
        for view in group["views"]:
            for block in view["tables"]:
                yield view, t[block["name"]], [t[k] for k in block["columns"]], block["rows"]


def cover(model, t):
    b = model["brand"]
    return [b["company"], *[t[k]+" · "+b[k] for k in ("number", "classification", "reviewer")],
            b["watermark"], t["versions"], *model["history"], t["signature"]+" " + "_"*32]


FILTER = """function filter(){
const all=document.querySelectorAll('select');
for(const group of document.querySelectorAll('section')){
 for(const card of group.querySelectorAll('article')){
  card.hidden=Array.from(all).some(s=>s.value && s.value!==card.dataset[s.id]);
 }
 group.hidden=!group.querySelector('article:not([hidden])');
}
}
document.querySelectorAll('select').forEach(s=>s.addEventListener('change',filter));"""


def html(model, images, t):
    b = model["brand"]
    color = b["color"]
    title = t[model["kind"]]
    digest = base64.b64encode(sha256(FILTER.encode()).digest()).decode()
    output = [f"""<!doctype html><html lang="{model['language']}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'">
<title>{title}</title><style>
body{{margin:auto;padding:3vw;max-width:1200px;background:#f1f5f7;color:#192c39;font:1rem/1.5 {'system-ui' if b['font']=='sans' else 'serif'};overflow-wrap:anywhere}}
header,article,nav{{background:white;padding:1.5rem;border-radius:12px;margin-bottom:1rem;border-top:5px solid {color}}}
img{{max-width:38%;max-height:65px;margin-right:1rem}}
nav{{position:sticky;top:0;box-shadow:0 6px 15px #12203312}}label,select{{margin-right:1rem}}select{{padding:.45rem;max-width:100%}}
h1,h2,h3{{line-height:1.2}}h4{{margin:1.5rem 0 .4rem}}div{{overflow:auto}}
table{{border-collapse:collapse;width:100%;font-size:.93rem}}th,td{{text-align:left;min-width:6rem;padding:.65rem;border-bottom:1px solid #dee5e9}}
th{{background:#e6eff3}}tr:last-child td{{font-weight:600}}meter{{display:block;accent-color:{color}}}
aside{{position:fixed;bottom:1rem;right:3vw;opacity:.18;font-size:2rem;pointer-events:none}}
@media print{{nav{{display:none}}header{{break-after:page}}div{{overflow:visible}}td,th{{min-width:0;padding:3px}}table{{table-layout:fixed;font-size:9pt}}tr{{break-inside:avoid}}}}
</style><body><header>"""]
    for raw in images:
        output.append('<img alt="" src="data:image/png;base64,'+base64.b64encode(raw).decode()+'">')
    output.append(f"<h1>{title}</h1>")
    output.extend("<p>"+escape(line)+"</p>" for line in cover(model, t))
    output.append("</header><aside>"+escape(b["watermark"])+"</aside><nav>")
    views = [v for g in model["groups"] for v in g["views"]]
    for key, label in (("client", "account"), ("technology", "technology"), ("env", "env")):
        output.append(f'<label>{t[label]} <select id="{key}"><option value="">{t["all"]}</option>')
        output.extend("<option>"+escape(value)+"</option>" for value in sorted({v[key] for v in views}))
        output.append("</select></label>")
    output.append("</nav><main>")
    for group in model["groups"]:
        output.append("<section><h2>"+escape(group["client"])+"</h2>")
        for view in group["views"]:
            attrs = " ".join(f'data-{k}="{escape(view[k])}"' for k in ("client", "technology", "env"))
            output.append(f'<article {attrs}><h3>{escape(heading(view))}</h3>')
            for block in view["tables"]:
                output.append("<h4>"+t[block["name"]]+"</h4><div><table><thead><tr>")
                output.extend("<th>"+t[k]+"</th>" for k in block["columns"])
                output.append("</tr></thead><tbody>")
                for row in block["rows"]:
                    output.append("<tr>")
                    for key, value in zip(block["columns"], row, strict=True):
                        meter = f'<meter max="100" value="{value}"></meter>' if key == "score" and value != "—" else ""
                        output.append("<td>"+escape(value)+meter+"</td>")
                    output.append("</tr>")
                output.append("</tbody></table></div>")
            output.append("</article>")
        output.append("</section>")
    output.extend(("</main><script>", FILTER, "</script></body></html>"))
    return "".join(output)


def markdown(model, t):
    lines = ["# "+t[model["kind"]], "", *[clean(x)+"\n" for x in cover(model, t)]]
    previous = None
    for view, title, columns, rows in sections(model, t):
        if previous is not view:
            lines.extend(["", "## "+clean(heading(view))])
            previous = view
        lines.extend(["", "### "+title, "", "| "+" | ".join(columns)+" |", "|"+ "---|"*len(columns)])
        lines.extend("| "+" | ".join(map(clean, row))+" |" for row in rows)
    return "\n".join(lines)+"\n"


def office(out, model, images, t):
    doc = Document()
    b = model["brand"]
    family = "Arial" if b["font"] == "sans" else "Times New Roman"
    doc.styles["Normal"].font.name = family
    for name in ("Title", "Heading 1", "Heading 2"):
        doc.styles[name].font.color.rgb = RGBColor.from_string(b["color"][1:])
        doc.styles[name].font.name = family
    doc.sections[0].footer.paragraphs[0].text = b["classification"]+" · "+b["watermark"]
    for raw in images:
        doc.add_picture(BytesIO(raw), width=Inches(1.4))
    doc.add_heading(t[model["kind"]], 0)
    for line in cover(model, t):
        doc.add_paragraph(line)
    previous = None
    with xlsxwriter.Workbook(out/"report.xlsx", {"strings_to_formulas": False, "strings_to_urls": False}) as book:
        header = book.add_format({"bg_color": b["color"], "font_color": "#FFFFFF", "bold": True, "font_name": family})
        sheets = {}
        with (out/"report.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            for view, title, columns, rows in sections(model, t):
                if previous is not view:
                    doc.add_page_break()
                    doc.add_heading(heading(view), 1)
                    previous = view
                doc.add_heading(title, 2)
                grid = doc.add_table(rows=0, cols=len(columns))
                grid.style = "Table Grid"
                if title not in sheets:
                    sheet = book.add_worksheet(title[:31])
                    sheet.freeze_panes(1, 1)
                    sheet.set_column(0, len(columns), 24)
                    sheet.write_row(0, 0, [t["project"], *columns], header)
                    sheets[title] = [sheet, 1]
                sheet, line = sheets[title]
                writer.writerow([t["project"], title, *columns])
                for n, row in enumerate([columns, *rows]):
                    for target, value in zip(grid.add_row().cells, row, strict=True):
                        target.text = value
                    if n:
                        values = [heading(view), *row]
                        writer.writerow(["'"+v if v.lstrip().startswith(("=", "+", "-", "@")) else v for v in [values[0], title, *row]])
                        for j, value in enumerate(values):
                            require(sheet.write_string(line, j, value) == 0, "Spreadsheet limit")
                        line += 1
                sheets[title][1] = line
    doc.save(out/"report.docx")


def machine(out, model):
    suite = ET.Element("testsuite", name=model["kind"])
    results = []
    for group in model["groups"]:
        for view in group["views"]:
            for control in view["controls"]:
                key, status = control["id"], control["status"]
                case = ET.SubElement(suite, "testcase", classname=heading(view), name=key)
                if status in ("FAIL", "WARN"):
                    ET.SubElement(case, "failure", message=status)
                    results.append(dict(ruleId=key, level="error" if status=="FAIL" else "warning",
                                        message=dict(text=heading(view)+" / "+status)))
                elif status != "PASS":
                    ET.SubElement(case, "skipped", message=status)
    suite.attrib.update(tests=str(len(suite)), failures=str(len(results)),
                        skipped=str(len(suite.findall("testcase/skipped"))))
    ET.ElementTree(suite).write(out/"junit.xml", encoding="utf-8", xml_declaration=True)
    sarif = dict(version="2.1.0", runs=[dict(tool=dict(driver=dict(name="MB Security Audit")), results=results)])
    for name, value in (("report.json", model), ("results.sarif", sarif)):
        (out/name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")


def export(out, model, images):
    t = labels(model["language"])
    require(not out.exists(), "Choose a new directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        folder = Path(temp)/"bundle"
        folder.mkdir()
        machine(folder, model)
        office(folder, model, images, t)
        (folder/"report.html").write_text(html(model, images, t), encoding="utf8")
        (folder/"report.md").write_text(markdown(model, t), encoding="utf8")
        pdf(folder/"report.pdf", model, images, t)
        number = 0
        for group in model["groups"]:
            for view in group["views"]:
                for passport in view["passports"]:
                    number += 1
                    single = dict(model, kind="passport", groups=[dict(views=[dict(view, tables=passport)])])
                    pdf(folder/f"passport-{number:03}.pdf", single, images, t)
        folder.rename(out)
