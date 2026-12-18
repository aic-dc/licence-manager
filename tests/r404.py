import asyncio, base64, io, os, re, zipfile, subprocess
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R404'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; _e.published_at={page:'https://flowers.example/aic-dc/'}; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ['R','S','O','G','A','V'].forEach(l=>{ensureP(l).core=true;}); remember(); gateMoved(); goId('ident');}"""
DOCX = """(async()=>{ const u=declDocx(prune(S.decl.entries)); const a=new Uint8Array(await new Blob([u]).arrayBuffer()); let s=''; for(let i=0;i<a.length;i+=8192) s+=String.fromCharCode(...a.subarray(i,i+8192)); return btoa(s)})()"""
WANT = {"R": "v0.9.17", "S": "v0.9.12", "O": "v0.9.17", "G": "v0.9.17", "A": "v0.9.16", "V": "v0.9.13"}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(500)
    t = await E("(()=>{const o=declOut(S.decl.entries).profiles; return Object.fromEntries(Object.keys(o).map(l=>[l,o[l].module_version]))})()")
    chk("the Declaration of a licence holding all six: R, O and G at v0.9.17, A at v0.9.16; S and V where they were", t, t == WANT)
    t = await E("(()=>{const o=JSON.parse(JSON.stringify(S)); Object.values(o.decl.entries.profiles).forEach(q=>q.module_version='v0.9.16'); return Object.fromEntries(Object.entries(upgrade(o).decl.entries.profiles).map(([l,q])=>[l,q.module_version]))})()")
    chk("a licence prepared before: its unsigned Declaration brought to the same versions", t, t == WANT)
    x = await E(DOCX); doc = re.sub(r"<[^>]+>", "", zipfile.ZipFile(io.BytesIO(base64.b64decode(x))).read("word/document.xml").decode())
    vs = {l: re.findall(r"%s Module (v[\d.]+)" % n, doc) for l, n in (("R", "Reciprocity"), ("S", "Sustainability"), ("O", "Openness"), ("G", "Governance"), ("A", "Access"), ("V", "Value"))}
    chk("the Declaration document: the Licence Page's URL, no internet domain", ["https://flowers.example/aic-dc/" in doc, "internet domain" in doc.lower(), "flowers.example" in doc.replace("https://flowers.example/aic-dc/", "")], "https://flowers.example/aic-dc/" in doc and "internet domain" not in doc.lower() and "flowers.example" not in doc.replace("https://flowers.example/aic-dc/", ""))
    chk("the Declaration document: each Module at its version", vs, all(v and set(v) == {WANT[l]} for l, v in vs.items()))
    t = await E("record().published_at"); chk("the record keeps the domain from the URL's host", t, t == {"page": "https://flowers.example/aic-dc/", "domain": "flowers.example"})
    for sup in ("false", "undefined"):
      await E("S.supplied=%s; delete S.deployment.supply_agreements; remember(); S.at='agree'; draw()" % sup); await pg.wait_for_timeout(500)
      t = await E("[S.at, !!document.querySelector('#view .cdsec .cdw'), [...document.querySelectorAll('#view button')].some(b=>b.getAttribute('aria-label')==='Add an agreement'), (document.querySelector('#view .cdfoot')||{}).textContent, stepDone('agree'), document.querySelector('#view').innerText.includes('come with the first supply'), document.querySelector('#view').innerText.includes('Recipients says first')]")
      chk("Supply of the Deliverable %s: the diagram and + Add an agreement; with none, complete" % ("no" if sup == "false" else "unanswered"), t, t == ["agree", True, True, "This step looks complete.", True, False, False])
    await E("S.supplied=false; remember(); draw()"); await pg.wait_for_timeout(300)
    await pg.get_by_role("button", name="Add an agreement", exact=True).click(); await pg.wait_for_timeout(700)
    t = await E("[(S.deployment.supply_agreements||[]).length, !!document.querySelector('#view .cdopen'), stepDone('agree'), (document.querySelector('#view .cdfoot')||{}).textContent]")
    chk("with supply answered no, an agreement can be added; while it is unfinished the step is not complete", t, t[0] == 1 and t[1] and t[2] is False)
    await pg.locator("#view .cdopen button.cdkind").click(); await pg.wait_for_timeout(300); await pg.locator("#view .cdopen .cdklist .cdkrow", has_text="Licence agreement").locator(".t").click(); await pg.wait_for_timeout(300); await pg.locator("#view .cdopen .cd-form").fill("Pilot terms"); await pg.locator("#view .cdopen .cd-dealing").fill("Moon Box to a pilot partner"); await pg.wait_for_timeout(200)
    await pg.locator("#view .cdopen .cdq button", has_text="no").first.click(); await pg.wait_for_timeout(400)
    t = await E("[S.deployment.supply_agreements[0].carriage, stepDone('agree'), (document.querySelector('#view .cdfoot')||{}).textContent]")
    chk("a Pre-existing Agreement may be entered before the first supply", t, t[0] == "to_notify" and t[1] is True and t[2] == "This step looks complete.")
    await E("S.at='recip'; draw()"); await pg.wait_for_timeout(400)
    OPEN = "document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"; await E(OPEN)
    await pg.locator("#view .f.yn", has_text="Is the Deliverable supplied").locator("button", has_text="yes").click(); await pg.wait_for_timeout(300); await E(OPEN)
    await pg.locator("#view .f.yn", has_text="Is the Deliverable supplied").locator("button", has_text="no").click(); await pg.wait_for_timeout(300)
    t = await E("[S.supplied, (S.deployment.supply_agreements||[]).length, !!document.querySelector('#view [role=alert]')]")
    chk("Recipients takes no after yes while an agreement is entered, and keeps the agreement", t, t == [False, 1, False])
    texts = []
    for st in await E("steps().map(s=>s.id)"):
      await E("S.at=%r; draw()" % st); await pg.wait_for_timeout(150); texts.append(await E("document.body.innerText"))
    chk("no visible text reads come with the first supply", [i for i, x in enumerate(texts) if "come with the first supply" in x], not any("come with the first supply" in x for x in texts))
    g = subprocess.run(["grep", "-rn", "drawRequire\\|requireOnly", os.path.join(_T, "..", "src")], capture_output=True, text=True).stdout
    chk("grep finds no drawRequire in src/", g.strip(), not g.strip())
    print("errors:", errs); ok &= not errs
    print("r404", "PASS" if ok else "FAIL")
asyncio.run(main())
