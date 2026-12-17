import asyncio, base64
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R363'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
CAPS = [{"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": {"name": "Anthropic", "has_own_licence": False}}, {"part": "Sorts the waste", "supplied": False}, {"name": "  ", "part": "Plans the routes", "supplied": True, "supplier": {"name": "Capgemini", "related_party": True, "has_own_licence": False}}]
DT = """([b, name, type]) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)), dt = new DataTransfer(); dt.items.add(new File([u], name, {type})); return dt; }"""
HEAD = "(()=>{const s=document.querySelector('#view .cmsheet'); return s ? [s.querySelector('.cmshh') ? s.querySelector('.cmshh').textContent : s.innerText.split('\\n')[0], [...s.querySelectorAll('button')].map(b=>b.textContent)] : null})()"
TOCSV = """async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0)), s=await xlsxSheets(u), rows=s[0].rows().map(r=>[...r]); return rows;}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce", accept_downloads=True); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); return pg
    async def drop(pg, data, name, type):
      dt = await pg.evaluate_handle(DT, [base64.b64encode(data).decode(), name, type]); sel = "#view .stladdrow .cdadd"
      await pg.dispatch_event(sel, "dragenter", {"dataTransfer": dt}); await pg.dispatch_event(sel, "dragover", {"dataTransfer": dt}); await pg.dispatch_event(sel, "drop", {"dataTransfer": dt}); await pg.wait_for_timeout(500)
    def csv(rows): return ("\r\n".join(",".join('"' + c.replace('"', '""') + '"' for c in r) for r in rows) + "\r\n").encode()
    pg = await page(1440); E = pg.evaluate
    async with pg.expect_download() as dl: await pg.get_by_role("button", name="Download the map as a spreadsheet (.xlsx)").click()
    d = await dl.value; data = open(await d.path(), "rb").read()
    rows = await E(TOCSV, base64.b64encode(data).decode())
    chk("the download - two rows with no name, in the map's order", [r[:2] for r in rows[1:]], [r[0].strip() for r in rows[1:]] == ["Sun Box", "", ""] and rows[2][1] == "Sorts the waste" and rows[3][1] == "Plans the routes")
    await drop(pg, data, "Back.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    t = await E(HEAD); chk("dropped back - nothing to add or update, no gap; only Close", t, t and t[0] == "3 rows: nothing to change" and t[1] == ["Close"])
    t = await E("[...document.querySelectorAll('#view .cmsheet .bad')].map(e=>e.textContent)"); chk("no row in red", t, t == [])
    await pg.get_by_role("button", name="Close").click(); await pg.wait_for_timeout(300)
    r3 = rows + [["", "Reads the meters", "Native Capability", "", "", "", ""]]
    await drop(pg, csv(r3), "Back.csv", "text/csv")
    t = await E(HEAD); chk("a third blank row added in the sheet - 1 to add, with today's gap", t, t and t[0] == "4 rows: 1 to add; 1 has a gap" and "Add 1" in t[1])
    t = await E("[...document.querySelectorAll('#view .cmsheet .bad')].map(e=>e.textContent)"); chk("the gap is the added row's", t, t == ["AI Capability is empty: added without a name"])
    await pg.get_by_role("button", name="Add 1").click(); await pg.wait_for_timeout(400)
    t = await E("S.deployment.ai_capabilities.map(c=>[c.name||'', c.part||'', c.supplied])")
    chk("confirmed - the unnamed AI Capabilities as they were, one added after them", t, len(t) == 4 and t[1] == ["", "Sorts the waste", False] and t[2] == ["  ", "Plans the routes", True] and t[3] == ["", "Reads the meters", False])
    r4 = [r[:] for r in rows]; r4[3][1] = "Plans the night routes"
    await drop(pg, csv(r4 + [["", "Reads the meters", "Native Capability", "", "", "", ""]]), "Back.csv", "text/csv")
    t = await E(HEAD); chk("the second blank row's role changed in the sheet - matched in order: 1 to update", t, t and t[0] == "4 rows: 1 to update" and "Update 1" in t[1])
    await pg.get_by_role("button", name="Update 1").click(); await pg.wait_for_timeout(400)
    t = await E("S.deployment.ai_capabilities.map(c=>c.part||'')"); chk("the second unnamed AI Capability takes it", t, t == ["Lights the yard", "Sorts the waste", "Plans the night routes", "Reads the meters"])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r363", "PASS" if ok else "FAIL")
asyncio.run(main())
