"""Offline outputs. Renderers receive only the selected audience view."""
import base64
import csv
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from private_io import private_dir, staging, write_new
from xml.etree import ElementTree as ET

from export_guard import preflight, verify_package
from professional_pdf import pdf
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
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
                columns = [t[k] for k in block["columns"]]
                placeholder = [t["empty"], *(["—"] * (len(columns) - 1))]
                yield view, t[block["name"]], columns, block["rows"] or [placeholder]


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
document.querySelector('[role="status"]').hidden=!!document.querySelector("article:not([hidden])");
}
document.querySelectorAll('select').forEach(s=>s.addEventListener('change',filter));"""


def text_accent(color):
    """Keep a minimum 4.5:1 contrast against white for text and headings."""
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4

    red, green, blue = map(linear, bytes.fromhex(color[1:]))
    luminance = .2126 * red + .7152 * green + .0722 * blue
    return color if 1.05 / (luminance + .05) >= 4.5 else "#162E3D"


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
h1{{color:{text_accent(color)}}}:focus-visible{{outline:3px solid #162e3d;outline-offset:-3px}}nav{{box-shadow:0 6px 15px #12203312}}label,select{{margin-right:1rem}}select{{padding:.45rem;max-width:100%}}
h1,h2,h3{{line-height:1.2}}h4{{margin:1.5rem 0 .4rem}}div{{overflow:auto}}
table{{border-collapse:collapse;width:100%;font-size:.93rem}}th,td{{text-align:left;min-width:6rem;padding:.65rem;border-bottom:1px solid #dee5e9}}
th{{background:#e6eff3}}tr:last-child td{{font-weight:600}}meter{{display:block;accent-color:{color}}}
aside{{display:none;position:fixed;bottom:1rem;right:3vw;opacity:.18;font-size:2rem;pointer-events:none}}
@media print{{aside{{display:block}}nav{{display:none}}header{{break-after:page}}div{{overflow:visible}}td,th{{min-width:0;padding:3px}}table{{table-layout:fixed;font-size:9pt}}tr{{break-inside:avoid}}}}
</style><body><header>"""]
    for raw in images:
        output.append('<img alt="" src="data:image/png;base64,'+base64.b64encode(raw).decode()+'">')
    output.append(f"<h1>{title}</h1>")
    output.extend("<p>"+escape(line)+"</p>" for line in cover(model, t))
    output.append('</header><aside aria-hidden="true">'+escape(b["watermark"])+"</aside><nav>")
    views = [v for g in model["groups"] for v in g["views"]]
    for key, label in (("client", "account"), ("technology", "technology"), ("env", "env")):
        output.append(f'<label>{t[label]} <select id="{key}"><option value="">{t["all"]}</option>')
        output.extend("<option>"+escape(value)+"</option>" for value in sorted({v[key] for v in views}))
        output.append("</select></label>")
    output.append('</nav><p role="status" hidden>'+t["empty"]+'</p><main>')
    for group in model["groups"]:
        output.append("<section><h2>"+escape(group["client"])+"</h2>")
        for view in group["views"]:
            attrs = " ".join(f'data-{k}="{escape(view[k])}"' for k in ("client", "technology", "env"))
            output.append(f'<article {attrs}><h3>{escape(heading(view))}</h3>')
            for block in view["tables"]:
                label = t[block["name"]]
                output.append(f'<h4>{label}</h4>')
                if not block["rows"]:
                    output.append(f'<p>{t["empty"]}</p>')
                    continue
                output.append(f'<div tabindex="0" role="group" aria-label="{label}">'
                              f'<table aria-label="{label}"><thead><tr>')
                output.extend('<th scope="col">'+t[k]+"</th>" for k in block["columns"])
                output.append("</tr></thead><tbody>")
                for row in block["rows"]:
                    output.append("<tr>")
                    complete = dict(zip(block["columns"], row, strict=True)).get("status") == "COMPLETE"
                    for key, value in zip(block["columns"], row, strict=True):
                        meter = f'<meter aria-hidden="true" max="100" value="{value}"></meter>' if complete and key == "score" and value != "—" else ""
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
    accent = text_accent(b["color"])
    doc.core_properties.language = model["language"]
    doc.core_properties.title = t[model["kind"]]
    language = OxmlElement("w:lang")
    language.set(qn("w:val"), model["language"])
    doc.styles["Normal"].element.get_or_add_rPr().append(language)
    family = "Arial" if b["font"] == "sans" else "Times New Roman"
    doc.styles["Normal"].font.name = family
    for name in ("Title", "Heading 1", "Heading 2"):
        doc.styles[name].font.color.rgb = RGBColor.from_string(accent[1:])
        doc.styles[name].font.name = family
    doc.sections[0].footer.paragraphs[0].text = b["classification"]+" · "+b["watermark"]
    for raw in images:
        doc.add_picture(BytesIO(raw), width=Inches(1.4))
    doc.add_heading(t[model["kind"]], 0)
    for line in cover(model, t):
        doc.add_paragraph(line)
    previous = None
    with xlsxwriter.Workbook(out/"report.xlsx", {"strings_to_formulas": False, "strings_to_urls": False}) as book:
        book.set_properties({"title": t[model["kind"]], "company": b["company"]})
        header = book.add_format({"bg_color": accent, "font_color": "#FFFFFF", "bold": True, "font_name": family})
        sheets = {}
        with (out/"report.csv").open("x", encoding="utf-8-sig", newline="") as stream:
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
                    document_row = grid.add_row()
                    if not n:
                        document_row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
                    for target, value in zip(document_row.cells, row, strict=True):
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
        write_new(out/name, json.dumps(value, ensure_ascii=False, indent=2).encode())


def export(out, model, images):
    preflight(model, images)
    t = labels(model["language"])
    require(not out.exists(), "Choose a new directory")
    with staging(out) as folder:
        private_dir(folder)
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
        if model["kind"] == "client":
            verify_package(folder, model)
