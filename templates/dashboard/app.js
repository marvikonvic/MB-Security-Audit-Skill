"use strict";
const byId = id => document.getElementById(id);
const data = JSON.parse(byId("data").textContent);
const {result, timeline} = data;
const {plan, input, coverage, decisions, changes} = result;
const rows = input.rows;
const levels = ["Critical", "High", "Medium", "Low", "Informational"];
const colors = ["#bb244c", "#ef6844", "#eab03d", "#219c90", "#7192c1"];
const draft = new Map();
const accepted = new Map(data.accepted.map(item => [item.id, item]));
const current = timeline.at(-1);
let language = data.language, theme = data.theme, tab = "all";
let compared = Math.max(0, timeline.length - 2);
let sortKey = "", ascending = true, visible = [];
let expanded = new Set();
const t = (sr,en) => language === "sr-Latn" ? sr : en;
const severity = key => t(["Kritična","Visoka","Srednja","Niska","Informativna"][levels.indexOf(key)], key) || "—";
const component = row => row.component || row.id.split(".")[0];
const deadline = row => accepted.get(row.id)?.expires || draft.get(row.id)?.deadline || row.deadline || "";
const actionable = row => ["FAIL","WARN"].includes(row.status) && !Object.hasOwn(decisions,row.id);
const state = row => draft.get(row.id)?.state || "todo";
const owner = row => draft.get(row.id)?.owner || accepted.get(row.id)?.owner || row.owner || "";
const tone = code => ["BLOCK","FAIL","Critical","High"].includes(code) ? "bad" :
    ["ALLOW","PASS","Low"].includes(code) ? "good" : "warn";
const pct = value => value == null ? "N/A" : value.toLocaleString(language,{maximumFractionDigits:2})+"%";

function el(tag,text,cls) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    if (cls) node.className = cls;
    return node;
}
function text(id,value) { byId(id).textContent = value; }
function pill(value,code=value) { return el("span",value,"pill "+tone(code)); }
function button(label,click) {
    const node=el("button",label);
    node.type="button";
    node.onclick=click;
    return node;
}
function options(node,items,label,value=node.value) {
    node.setAttribute("aria-label",label);
    node.replaceChildren(...items.map(([key,name]) => new Option(name,key)));
    node.value = items.some(item=>item[0]===value) ? value : items[0]?.[0] || "";
}
function svgNode(name,attrs) {
    const node=document.createElementNS("http://www.w3.org/2000/svg",name);
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
    return node;
}
function dueCode(row) {
    const value=deadline(row);
    if (!value) return "none";
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value) || !Number.isFinite(Date.parse(value)) ||
        new Date(value).toISOString().slice(0,10)!==value) return "unknown";
    const days=(Date.parse(value)-Date.parse(input.run_date))/86400000;
    return days<0 || (accepted.has(row.id) && days===0) ? "late" : days<=14 ? "soon" : "later";
}
function dueLabels() {
    return {late:t("Istekao rok","Overdue"),soon:t("Do 14 dana","Within 14 days"),
        later:t("Kasnije","Later"),none:t("Bez roka","No date"),unknown:t("Proveri datum","Check date")};
}
function stateLabels() {
    return {todo:t("Planirano","Planned"),doing:t("U radu","In progress"),verify:t("Za proveru","Ready for review")};
}
function showScore() {
    const score=data.score, node=byId("scorecard");
    const hold=score.release_advice==="HOLD";
    const weighted=score.value==null?"N/A":score.value.toLocaleString(language)+"/100";
    const gaps=score.missing_required;
    node.dataset.hold=String(hold);
    node.replaceChildren(
        el("h2",t("Ponderisana ocena","Weighted score")+" · "+weighted),
        pill(score.status,score.status==="INCOMPLETE"?"REVIEW":"COMPLETE"),
        el("span",t("Pokrivenost","Coverage")+" "+pct(score.coverage)+" (min. "+pct(score.minimum_coverage)+")"),
        el("span",t("Pouzdanost nalaza","Finding confidence")+" "+pct(score.confidence)),
        el("strong",t("Preporuka za izdanje","Release advice")+" · "+score.release_advice)
    );
    const reasons={
        NO_SCORE:t("Nema ocenjenih oblasti","No weighted areas evaluated"),
        COVERAGE:t("Nedovoljna pokrivenost","Insufficient coverage"),
        MANDATORY_EVIDENCE:t("Nedostaju obavezni dokazi","Missing mandatory evidence"),
        STOPPED:t("Pregled je zaustavljen","Assessment stopped")
    };
    if(score.reasons.length) node.append(el("div",score.reasons.map(key=>reasons[key]).join(" · ")));
    if(gaps.length) node.append(el("div",t("Obavezne provere","Required gaps")+" ("+gaps.length+") · "+gaps.join(", ")));
    if(score.failed_required.length) node.append(el("div",t("Otvorena obavezna odstupanja","Open required failures")+" · "+score.failed_required.join(", ")));
    if(score.policy_gate) node.append(el("span",t("Pravila","Policy")+" · "+score.policy_gate));
}
function metrics() {
    showScore();
    const positive=data.score.release_advice==="HOLD"?"warn":"good";
    const totals=coverage.counts;
    const items=[
        [t("Pokrivenost","Coverage"),pct(coverage.percent),coverage.evaluated+" / "+coverage.applicable+" "+t("primenljivih","applicable"),positive,"M4 12l5 5L20 6"],
        [t("Odstupanja","Failed controls"),totals.FAIL||0,t("Uključuje izuzetke","Includes exceptions"),"bad","M12 3 2 21h20L12 3M12 9v5m0 3v1"],
        [t("Preporuke","Recommendations"),totals.WARN||0,t("Za unapređenje","For improvement"),"warn","M12 8v5m0 3v1M12 2a10 10 0 1 0 .01 0"],
        [t("Prihvaćeni rizici","Accepted risks"),accepted.size,t("Na datum pregleda","At assessment"),positive,"M12 2 3 6v6q0 6 9 10 9-4 9-10V6ZM8 12l3 3 5-6"]
    ];
    byId("metrics").replaceChildren(...items.map(([name,value,hint,cls,path])=>{
        const node=el("article"), icon=el("span",null,cls);
        const svg=svgNode("svg",{viewBox:"0 0 24 24","aria-hidden":true,fill:"none",stroke:"currentColor","stroke-width":2});
        svg.append(svgNode("path",{d:path}));
        icon.append(svg);
        node.append(el("b",name),icon,el("strong",value),el("small",hint));
        return node;
    }));
}
function charts() {
    text("severityTitle",t("Ozbiljnost nalaza","Finding severity"));
    const issues=rows.filter(row=>["FAIL","WARN"].includes(row.status));
    const ring=el("div",null,"ring"), legend=el("div",null,"legend");
    const center=el("b",issues.length);
    center.append(el("small",t("nalaza","findings")));
    ring.append(center);
    let edge=0;
    const slices=levels.map((level,i)=>{
        const n=issues.filter(row=>row.severity===level).length;
        const dot=el("span",null,"dot"), line=el("div",null,"flex"), label=el("span",severity(level));
        dot.style.background=colors[i];
        label.prepend(dot);
        line.append(label,el("b",n));
        legend.append(line);
        const start=edge;
        edge+=360*n/(issues.length||1);
        return colors[i]+" "+start+"deg "+edge+"deg";
    });
    ring.style.background=issues.length ? "conic-gradient("+slices.join(",")+")" : "var(--line)";
    byId("severityChart").replaceChildren(ring,legend);
    text("componentsTitle",t("Pokrivenost po komponenti","Coverage by component"));
    const groups=new Map();
    for (const row of rows) {
        const key=component(row);
        const group=groups.get(key)||{done:0,total:0};
        if(row.status!=="N/A") group.total++;
        if(["PASS","FAIL","WARN"].includes(row.status)) group.done++;
        groups.set(key,group);
    }
    const list=byId("components");
    list.replaceChildren();
    for (const [name,{done,total}] of groups) {
        const line=el("div",null,"flex"),bar=el("div",null,"bar"),fill=el("i");
        line.append(el("b",name),el("span",done+"/"+total+" · "+pct(total?100*done/total:null),"muted"));
        fill.style.width=100*done/(total||1)+"%";
        bar.append(fill);
        list.append(line,bar);
    }
    drawTrend();
}
function drawTrend() {
    text("trendTitle",t("Trend izdanja","Release trend"));
    const selector=byId("compare"), area=byId("trend");
    const past=timeline.slice(0,-1);
    selector.hidden=!past.length;
    options(selector,past.map((p,i)=>[String(i),p.revision]),t("Uporedi sa","Compare with"),String(compared));
    area.replaceChildren();
    if(!past.length) {
        area.append(el("p",t("Bez ranijih izveštaja. Za trend dodaj --history final.json.","No previous reports. Add --history final.json to show a trend."),"muted"));
        const table=makeTable([t("Ozbiljnost","Severity"),t("Pre","Before"),t("Sada","Now")]);
        for(const [key,val] of Object.entries(result.trend)) addRow(table,[severity(key),val.before??"—",val.after]);
        area.append(table,el("small",t("Otvoreni zapisi iz osnove","Open baseline records")));
        return;
    }
    const old=timeline[compared];
    const line=el("div",null,"flex");
    line.append(el("b",t("Odstupanja","Failures")+"  "+old.failed+" → "+current.failed),
        el("span",pct(old.coverage)+" → "+pct(current.coverage),"muted"));
    area.append(line);
    const svg=svgNode("svg",{viewBox:"0 0 380 138","aria-hidden":"true"});
    const maximum=Math.max(1,...timeline.map(p=>p.failed));
    const points=timeline.map((p,i)=>[20+340*i/past.length,106-81*p.failed/maximum]);
    for(const y of [25,52,79,106]) svg.append(svgNode("line",{x1:12,y1:y,x2:368,y2:y,stroke:"var(--line)"}));
    const coords=points.map(pair=>pair.join(",")).join(" ");
    svg.append(svgNode("polygon",{points:"20,106 "+coords+" 360,106",fill:"var(--accent)",opacity:0.09}),
        svgNode("polyline",{points:coords,fill:"none",stroke:"var(--accent)","stroke-width":3}));
    points.forEach(([x,y],i)=>{
        const point=svgNode("circle",{cx:x,cy:y,r:i===compared?6:4,fill:"var(--accent)"});
        const title=svgNode("title",{});
        title.textContent=timeline[i].revision+" · "+timeline[i].failed;
        point.append(title);
        svg.append(point);
        if(points.length<9 || i===0 || i===past.length) {
            const label=svgNode("text",{x,y:y-10,fill:"var(--ink)","text-anchor":"middle","font-size":12});
            label.textContent=timeline[i].failed;
            svg.append(label);
        }
    });
    area.append(svg,el("small",old.revision+" → "+current.revision+" · "+t("Preporuke","Warnings")+" "+old.warned+" → "+current.warned));
    if(timeline.some(p=>!p.comparable)) area.append(el("small",t("Obim se razlikuje između izdanja.","Release scopes differ.")));
}
function makeTable(labels) {
    const table=el("table"),head=table.createTHead().insertRow();
    for (const label of labels) {
        const th=el("th"); th.scope="col"; th.append(label); head.append(th);
    }
    table.createTBody();
    return table;
}
function addRow(table,items) {
    const row=table.tBodies[0].insertRow();
    for(const item of items) row.insertCell().append(item??"—");
    return row;
}

function tabNames() {
    return {all:t("Sve kontrole","All controls"),issues:t("Nalazi","Findings"),
        risk:t("Prihvaćeni rizici","Accepted risks"),fix:t("Plan ispravki","Remediation plan")};
}
function tabRows(key) {
    return rows.filter(row=>key==="all" || (key==="issues" && ["FAIL","WARN"].includes(row.status))
        || (key==="risk" && accepted.has(row.id)) || (key==="fix" && actionable(row)));
}
function showTabs() {
    const nav=byId("tabs");
    nav.setAttribute("aria-label",t("Izbor prikaza","View selection"));
    nav.replaceChildren(...Object.entries(tabNames()).map(([key,label])=>{
        const b=button(label+" · "+tabRows(key).length,()=>{
            tab=key; clearFilters(); showTabs(); byId("tab-"+key).focus();
        });
        b.id="tab-"+key;
        b.setAttribute("aria-pressed",String(tab===key));
        return b;
    }));
}
function clearFilters() {
    for(const id of ["status","level","component","due","search"]) byId(id).value="";
    sortKey=""; ascending=true; expanded.clear(); refresh();
}
function filters() {
    const search=byId("search");
    search.placeholder=t("Pretraži ID, nalaz ili vlasnika…","Search ID, finding or owner…");
    search.setAttribute("aria-label",search.placeholder);
    const distinct=values=>Array.from(new Set(values)).sort().map(v=>[v,v]);
    const menu=(id,name,values)=>options(byId(id),[["",name],...values],name);
    menu("status",t("Svi statusi","All statuses"),distinct(rows.map(row=>row.status)));
    menu("level",t("Sve ozbiljnosti","All severities"),levels.map(v=>[v,severity(v)]));
    menu("component",t("Sve komponente","All components"),distinct(rows.map(component)));
    menu("due",t("Svi rokovi","All deadlines"),Object.entries(dueLabels()));
    text("reset",t("Poništi","Reset"));
}
function maskOwner(value) {
    const sensitive = /@|\b(?:authorization|cookie|set-cookie|password|passwd|secret|token|api[_-]?key|access[_-]?token)["']?\s*[:=]|\bbearer\s+|\b(?:gh[pousr]_|github_pat_|sk_live_|AKIA)[A-Za-z0-9_-]{8,}/i;
    return sensitive.test(value) ? "[REDACTED]" : value;
}
function editField(row,key,label) {
    const field=el(key==="state"?"select":"input");
    field.setAttribute("aria-label",label+" "+row.id);
    if(key==="state") options(field,Object.entries(stateLabels()),label+" "+row.id,state(row));
    else {
        field.type=key==="deadline"?"date":"text";
        field.maxLength=100;
        field.value=key==="deadline"?deadline(row):owner(row);
    }
    const output=el("span",null,"printValue");
    function mirror(){ output.textContent=key==="state"?stateLabels()[state(row)]:(key==="owner"?owner(row):field.value)||"—"; }
    mirror();
    field.oninput=()=>{
        const change=draft.get(row.id)||{};
        if(key==="deadline" && !field.value) delete change[key];
        else change[key]=key==="owner"?maskOwner(field.value):field.value;
        draft.set(row.id,change);
        mirror();
    };
    field.onchange=()=>{
        if (key==="owner") field.value=owner(row);
        if (key==="deadline" || sortKey===key || byId("search").value) {
            refresh();
            document.getElementById(key+"-"+row.id)?.focus();
        }
    };
    field.id=key+"-"+row.id;
    const box=el("div");
    box.append(field,output);
    return box;
}
function columns() {
    const names={id:"ID",title:t("Kontrola / nalaz","Control / finding"),severity:t("Ozbiljnost","Severity"),
        status:"Status",owner:t("Vlasnik","Owner"),deadline:tab==="risk"?t("Važi do","Expires"):t("Rok","Deadline"),
        fix:t("Ispravka","Remediation"),reason:t("Razlog","Reason"),state:t("Radni status","Draft status")};
    const keys=["id","title","severity",tab==="fix"?"fix":tab==="risk"?"reason":"status","owner","deadline"];
    if(tab==="fix") keys.push("state");
    return keys.map(k=>[k,names[k]]);
}
function value(row,key) {
    const risk=accepted.get(row.id);
    if(key==="owner") return owner(row);
    if(key==="deadline") return deadline(row);
    if(key==="state") return stateLabels()[state(row)];
    if(key==="reason") return risk?.reason;
    if(key==="title") return row.title||row.evidence;
    return row[key]||"";
}
function detail(row) {
    const dl=el("dl");
    const fields={evidence:t("Dokaz","Evidence"),verification:t("Potvrda","Verification"),review:t("Druga ocena","Review"),
        review_note:t("Beleška","Review note"),confidence:t("Pouzdanost","Confidence"),impact:t("Uticaj","Impact"),
        fix:t("Ispravka","Remediation"),effort:t("Procena","Effort"),retest:t("Ponovna provera","Retest"),
        retest_evidence:t("Potvrda ispravke","Retest evidence"),location:t("Lokacija","Location"),observed_on:t("Datum dokaza","Observed"),
        condition:t("Uslov","Condition"),standard:"Standard",deadline:t("Izvorni rok","Original deadline"),owner:t("Izvorni vlasnik","Original owner"),
        ticket:t("Tiket","Ticket"),reason:t("Razlog","Reason"),approved:t("Odobreno","Approved"),
        compensation:t("Kompenzacija","Compensation"),expires:t("Važi do","Expires")};
    const record={...row,...accepted.get(row.id)};
    for(const [k,label] of Object.entries(fields)) if(record[k]) dl.append(el("dt",label),el("dd",record[k]));
    if(Object.hasOwn(decisions,row.id)) dl.append(el("dt",t("Odluka","Decision")),el("dd",decisions[row.id]));
    return dl;
}
function cell(row,key,label) {
    if(tab==="fix"&&["state","owner","deadline"].includes(key)) return editField(row,key,label);
    if(key==="id") {
        const open=expanded.has(row.id);
        const b=button((open?"− ":"+ ")+row.id,()=>{
            if(open) expanded.delete(row.id); else expanded.add(row.id);
            refresh(); byId("row-"+row.id).focus();
        });
        b.id="row-"+row.id; b.setAttribute("aria-expanded",String(open)); return b;
    }
    if(key==="status") return pill(row.status);
    if(key==="severity"&&row.severity) return pill(severity(row.severity),row.severity);
    const box=el("div",value(row,key)||"—");
    if(key==="title") box.append(el("small",[component(row),Object.hasOwn(changes,row.id)?changes[row.id]:"",
        Object.hasOwn(decisions,row.id)?decisions[row.id]:""].filter(Boolean).join(" · ")));
    if(key==="deadline"&&deadline(row)) box.append(el("small",dueLabels()[dueCode(row)]));
    return box;
}
function filteredRows() {
    const query=byId("search").value.trim().toLowerCase();
    const matches=(id,val)=>!byId(id).value || byId(id).value===val;
    const filtered=tabRows(tab).filter(row=>matches("status",row.status)&&matches("level",row.severity)
        &&matches("component",component(row))&&matches("due",dueCode(row))
        &&(!query||[...Object.values(row),...Object.values(accepted.get(row.id)||{}),owner(row),component(row)]
            .join(" ").toLowerCase().includes(query)));
    if(sortKey) filtered.sort((a,b)=>{
        const order=k=>k?levels.indexOf(k):levels.length;
        const left=value(a,sortKey),right=value(b,sortKey);
        return (ascending?1:-1)*(sortKey==="severity"?order(left)-order(right):left.localeCompare(right,language,{numeric:true}));
    });
    return filtered;
}
function refresh() {
    visible=filteredRows();
    const defs=columns();
    const table=makeTable(defs.map(([key,label])=>{
        const b=button(label+(key===sortKey?(ascending?" ↑":" ↓"):" ↕"),()=>{
            ascending=sortKey!==key||!ascending; sortKey=key; refresh(); byId("sort-"+key).focus();
        });
        b.id="sort-"+key;
        return b;
    }));
    for(const [i,[key]] of defs.entries()) if(key===sortKey)
        table.tHead.rows[0].cells[i].setAttribute("aria-sort",ascending?"ascending":"descending");
    for(const row of visible) {
        const cells=defs.map(([key,label])=>cell(row,key,label));
        addRow(table,cells);
        if(expanded.has(row.id)) {
            const extra=addRow(table,[detail(row)]); extra.className="expanded"; extra.cells[0].colSpan=defs.length;
        }
    }
    const results=byId("results");
    results.setAttribute("aria-label",tabNames()[tab]);
    results.replaceChildren(table);
    text("message",t("Prikazano","Showing")+" "+visible.length+" / "+tabRows(tab).length+" · "+
        t("Rokovi na dan","Deadlines as of")+" "+input.run_date+" · "+t("Otvori ID za detalje","Open an ID for details"));
    byId("csv").disabled=!visible.length;
    text("help",tab==="fix"?t("Radna kopija u memoriji. Izvezi CSV pre zatvaranja. Izmene ne menjaju CI.",
        "Draft in memory. Export CSV before closing. Edits do not change CI."):"");
}
function csvCell(value) {
    let s=String(value??"").replace(/[\r\n]+/g," ");
    if(/^[\s\u0000-\u001f\ufeff]*[=+\-@＝＋－＠]/u.test(s)||/^[\t\r\n]/.test(s)) s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
}
function exportCsv() {
    const defs=columns();
    const extra=[t("Komponenta","Component"),t("Dokaz","Evidence"),t("Odluka","Decision"),
        t("Tiket","Ticket"),t("Kompenzacija","Compensation"),t("Ponovna provera","Retest"),
        t("Stanje roka","Deadline status")];
    const lines=[[...defs.map(d=>d[1]),...extra]];
    for(const row of visible) {
        const risk=accepted.get(row.id);
        lines.push([...defs.map(([k])=>value(row,k)),component(row),row.evidence,
            Object.hasOwn(decisions,row.id)?decisions[row.id]:"",risk?.ticket,risk?.compensation,row.retest,dueCode(row)]);
    }
    const csv=lines.map(line=>line.map(csvCell).join(",")).join("\r\n");
    const url=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8"}));
    const link=el("a");
    link.href=url; link.download="mb-"+tab+".csv";
    link.click(); setTimeout(()=>URL.revokeObjectURL(url),1500);
}

function panel(id,title,...children) {
    const section=byId(id);
    section.querySelector("summary").textContent=title;
    section.querySelector("div").replaceChildren(...children);
}
function supportingTables() {
    const historyTable=makeTable([t("Izdanje","Release"),t("Datum","Date"),t("Kontrole","Controls"),
        t("Obuhvat","Coverage"),"FAIL","WARN","CI"]);
    for(const point of timeline) addRow(historyTable,[point.revision,point.date,point.count,pct(point.coverage),
        point.failed,point.warned,point.gate]);
    const log=makeTable(["ID",t("Promena","Change"),t("Istorija zapisa","Record history")]);
    for(const record of data.baseline) {
        const trail=record.history.map(e=>e.revision+" · "+severity(e.severity)+" "+e.state).join(" → ");
        addRow(log,[record.id,Object.hasOwn(changes,record.id)?changes[record.id]:"—",trail]);
    }
    panel("history",t("Istorija i poređenje izdanja","Release history and comparison"),historyTable,log);
    const matrix=result.compliance;
    byId("matrix").hidden=!matrix;
    if(matrix) {
        const table=makeTable(["Standard",t("Referenca","Reference"),"Status",t("Dokazi","Evidence"),t("Van plana","Outside plan")]);
        for(const section of Object.values(matrix.frameworks)) {
            for(const item of section.items) {
                const evidence=item.records.map(r=>r.id+" · "+r.status+" "+(r.decision||"")+" "+r.evidence).join(" / ");
                addRow(table,[section.name+" "+section.edition,item.id+" "+(item.level||"")+" "+item.topic,
                    item.status,evidence,item.missing.join(", ")]);
            }
        }
        panel("matrix",t("Usklađenost","Compliance"),
            el("p",t("Mapa dokaza bez sertifikacije ili ukupne ocene usklađenosti.","Evidence mapping only. No certification or overall compliance score.")),table,
            el("p",t("Bez mapiranja","Unmapped")+" · "+(matrix.unmapped_controls.join(", ")||"—")));
    }
    panel("about",t("Obim i ograničenja","Scope and limitations"),el("p",plan.scope),el("p",input.limits),el("p",input.tools),
        el("p",t("Grafikoni prikazuju ceo plan. PDF koristi trenutni prikaz i otvorene odeljke. CSV sadrži filtrirane redove. Proveri radne izmene pre deljenja.",
        "Charts use the full plan. PDF uses the current view and open sections. CSV exports filtered rows. Review edits before sharing.")));
}
function render() {
    document.documentElement.lang=t("sr-Latn","en");
    document.documentElement.dataset.theme=theme;
    document.title=plan.project+" · MB Security Audit";
    text("org",data.organization||"MB Security Audit");
    if(byId("logo").hasAttribute("src")) {
        byId("logo").hidden=false;
        document.querySelector(".brand svg").style.display="none";
    }
    text("kicker",t("Bezbednosni pregled","Security review")+"   /   "+plan.mode);
    text("project",plan.project);
    text("context",[plan.env,plan.revision,input.run_date,result.completion].join("   ·   "));
    const verdict = byId("verdict");
    verdict.replaceChildren(pill("CI  ·  "+result.gate,result.gate==="ALLOW" && data.score.release_advice==="HOLD"?"REVIEW":result.gate));
    if (result.release_review) {
      const decision = result.release_review.decision;
      verdict.append(pill("Release · "+decision,decision === "BLOCK" ? "BLOCK" : "REVIEW"));
    }
    text("theme",theme==="light"?t("◐  Tamna","◐  Dark"):t("◑  Svetla","◑  Light"));
    text("language",t("English","Srpski"));
    text("print",t("Štampa / PDF","Print / PDF"));
    text("csv",t("↓  Izvezi CSV","↓  Export CSV"));
    text("note",t("Lokalni izveštaj · Bez mrežnih zahteva","Local report · No network requests"));
    metrics(); charts(); showTabs(); filters(); refresh(); supportingTables();
}
byId("language").onclick=()=>{ language=t("en","sr-Latn"); render(); };
byId("theme").onclick=()=>{ theme=theme==="light"?"dark":"light"; render(); };
byId("compare").onchange=event=>{ compared=Number(event.target.value); drawTrend(); };
byId("print").onclick=()=>window.print();
byId("csv").onclick=exportCsv;
byId("reset").onclick=clearFilters;
byId("search").oninput=refresh;
for(const key of ["status","level","component","due"]) byId(key).onchange=refresh;
render();
