const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright-core");
const {AxeBuilder} = require("@axe-core/playwright");

async function test() {
    const folder = path.resolve(process.argv[2]);
    const browser = await chromium.launch({channel: process.env.MB_BROWSER || "chrome", headless: true});
    try {
        const context = await browser.newContext({viewport: {width: 1400, height: 1000}, offline: true});
        const page = await context.newPage();
        const errors = [];
        page.on("pageerror", error => errors.push(error.message));
        page.on("request", request => {
            if (!request.url().startsWith("file:")) errors.push(request.url());
        });
        page.setDefaultTimeout(5000);
        const url = pathToFileURL(path.join(folder,"report.html")).href;
        const source = await fs.readFile(path.join(folder,"report.html"),"utf8");
        assert(!source.includes("syntheticOnly"));
        // Synthetic legacy fields must never select a resource, even on re-render.
        const example = await fs.readFile(path.join(__dirname, "../../docs/examples/dashboard.html"), "utf8");
        for (const [name, html] of [["generated", source], ["example", example]]) {
            const file = path.join(folder, name + "-legacy.html");
            const marker = 'id="data">';
            const legacy = html.replace(marker + "{", marker + '{"logo":"unused-local-image.png",');
            assert.notEqual(legacy, html);
            await fs.writeFile(file, legacy);
            await page.goto(pathToFileURL(file).href);
            const initial = await page.getAttribute("html", "lang");
            if (name === "example") assert.equal(initial, "en");
            for (let i = 0; i < 2; ++i) {
                assert.equal(await page.getAttribute("#logo", "src"), null);
                assert(await page.locator(".brand svg").isVisible());
                await page.click("#language");
                assert.equal(await page.getAttribute("html", "lang") === initial, i === 1);
            }
        }
        await page.goto(pathToFileURL(path.join(folder, "branded", "report.html")).href);
        const logo = page.locator("#logo");
        assert(await logo.isVisible());
        assert.equal(await logo.evaluate(image => image.naturalWidth), 1);
        assert(await page.locator(".brand svg").isHidden());
        await page.goto(url);
        const count = () => page.locator("#results tbody tr:not(.expanded)").count();
        const checkAccessibility = async () => {
            const axe = await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
            const failures = axe.violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>[n.target,n.failureSummary])]);
            assert.deepEqual(failures, []);
        };
        assert.equal(await count(),18);
        await page.screenshot({path:path.join(folder,"dashboard.png")});
        await checkAccessibility();
        assert.equal(await page.getAttribute("html","lang"),"en");
        assert.match(await page.innerText("#csv"), /Export CSV/);
        await page.click("#language");
        assert.equal(await page.getAttribute("html","lang"),"sr-Latn");
        assert.match(await page.innerText("#csv"), /Izvezi CSV/);
        await checkAccessibility();
        await page.click("#language");
        await page.click("#theme");
        assert.equal(await page.getAttribute("html","lang"),"en");
        assert.equal(await page.getAttribute("html","data-theme"),"dark");
        await page.selectOption("#compare","0");
        assert.match(await page.innerText("#trend"),/9 → 3/);
        await page.screenshot({path:path.join(folder,"dark.png")});
        await checkAccessibility();
        await page.click("#tab-issues");
        assert.equal(await count(),5);
        await page.selectOption("#level","High");
        assert.equal(await count(),2);
        await page.selectOption("#due","late");
        assert.equal(await count(),1);
        await page.click("#reset");
        await page.selectOption("#status","WARN");
        assert.equal(await count(),2);
        await page.selectOption("#component","MAG");
        assert.equal(await count(),1);
        await page.fill("#search","not-present");
        assert.equal(await count(),0);
        assert(await page.isDisabled("#csv"));
        await page.click("#tab-risk");
        assert.equal(await count(),1);
        await page.locator("#results tbody button").first().press("Enter");
        assert.match(await page.innerText("#results"),/OPS-42/);
        await page.click("#tab-fix");
        assert.equal(await count(),4);
        const originalGate = await page.innerText("#verdict");
        const owner = page.locator('[id="owner-AUTH.20"]');
        await owner.fill("someone@example.invalid");
        await owner.press("Tab");
        assert.equal(await owner.inputValue(),"[REDACTED]");
        await owner.fill("=1+2");
        await page.locator('[id="owner-AUTH.20"]').press("Tab");
        await page.locator('[id="state-AUTH.20"]').selectOption("doing");
        await page.locator('[id="deadline-AUTH.20"]').fill("2030-01-15");
        await page.click("#sort-severity");
        await page.fill("#search","AUTH.20");
        assert.equal(await count(),1);
        assert.equal(await page.innerText("#verdict"),originalGate);
        const download=page.waitForEvent("download");
        await page.click("#csv");
        const csv=await fs.readFile(await (await download).path(),"utf8");
        assert.match(csv,/"'=1\+2"/);
        assert.match(csv,/In progress/);
        assert.match(csv.split("\n")[0], /Evidence.*Decision.*Ticket.*Retest.*Deadline status/);
        assert.match(csv,/2030-01-15/);
        assert(!csv.includes("syntheticOnly") && !csv.includes("AUTH.15"));
        await page.click("#reset");
        await page.click("#matrix summary");
        assert.match(await page.innerText("#matrix"),/PR.DS-11/);
        await page.click("#history summary");
        await checkAccessibility();
        await page.evaluate(()=>{window.print=()=>document.title="printed";});
        await page.click("#print");
        assert.equal(await page.title(),"printed");
        const pdf=await page.pdf({path:path.join(folder,"export.pdf"),preferCSSPageSize:true,tagged:true});
        assert.equal(pdf.subarray(0,5).toString(),"%PDF-");
        await page.setViewportSize({width:375,height:812});
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        await page.goto(pathToFileURL(path.join(folder, "portfolio", "report.html")).href);
        assert.equal(await page.locator("article:visible").count(), 4);
        await page.selectOption("#technology", "Laravel");
        assert.equal(await page.locator("article:visible").count(), 2);
        await page.selectOption("#client", "Atlas");
        assert.equal(await page.locator("article:visible").count(), 1);
        await page.selectOption("#env", "staging");
        assert.equal(await page.locator("article:visible").count(), 0);
        await page.selectOption("#technology", "");
        assert.equal(await page.locator("article:visible").count(), 1);
        await page.goto(pathToFileURL(path.join(folder, "client", "report.html")).href);
        assert.equal(await page.locator("article:visible").count(), 3);
        assert.doesNotMatch(await page.content(), /Boreal|privateShop|QA-rollback/);
        assert.match(await page.title(), /Izveštaj/);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        console.log("PASS portfolio filters, isolated client DOM and mobile layout");
        const reports = path.join(folder, "audiences");
        const files = (await fs.readdir(reports)).filter(name => name.endsWith(".html"));
        assert.equal(files.length, 18);
        for (const name of files) {
            await page.goto(pathToFileURL(path.join(reports, name)).href);
            assert.doesNotMatch(await page.content(), /Boreal|privateShop|QA-rollback/);
            assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
            const result = await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
            assert.deepEqual(result.violations.map(v => [name, v.id, v.nodes[0].failureSummary]), []);
        }
        console.log("PASS 18 audience reports, mobile layout, isolation and axe");
        await page.goto(pathToFileURL(path.join(folder,"gaps","report.html")).href);
        const card=await page.innerText("#scorecard");
        for(const part of ["100/100","42%","INCOMPLETE","Required gaps (8)","HOLD","Insufficient coverage"]) {
            assert(card.includes(part),card);
        }
        assert.match(await page.innerText("#verdict"), /CI\s+·\s+BLOCK/);
        assert.equal(await page.locator("#scorecard .good,#metrics .good,#verdict .good").count(),0);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        await checkAccessibility();
        await page.click("#language");
        assert.match(await page.innerText("#scorecard"), /Obavezne provere/);
        assert.deepEqual(errors,[]);
        console.log("PASS offline dashboard, filters, history, draft, export, mobile and axe");
    } finally {
        await browser.close();
    }
}
test().catch(error=>{ console.error(error); process.exitCode=1; });
