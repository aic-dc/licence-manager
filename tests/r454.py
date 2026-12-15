import asyncio, os, sys, base64
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT454")
AG = ["Agreement", "Kind", "The dealing it covers", "Pre-existing", "Carries the reference", "Date of the notice", "Access", "Still open"]
DN = ["Operator", "Agreement", "Date it took effect", "AIC-DC licence", "Licence Page URL", "Licence Matrix", "Still open"]
OPS = "(()=>{const g=cdAgs(); S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:true, its_licence_page:'https://lunar.example/aic-dc/route', deals:[{agreement:agId(g[0]), signed_on:'2025-03-03'}]}, {name:'Orbit Apps', deals:[{agreement:agId(g[1])}]}]; remember(); draw()})()"
FILE = "(async([b64, name])=>{const u=Uint8Array.from(atob(b64), c=>c.charCodeAt(0)); await stDrop(S.at, new File([u], name)); await new Promise(r=>setTimeout(r,300)); return document.getElementById('toast').textContent})"
COLS = "(async b64=>{const u=Uint8Array.from(atob(b64), c=>c.charCodeAt(0)); const sh=await xlsxSheets(u); return sh[0].rows()[0]})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      ctx = await b.new_context(viewport={"width": w, "height": 1400}, accept_downloads=True); pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(500); await E(OPS); await E("goId('agree')"); await pg.wait_for_timeout(600)
      for step, C, nm, first in (("agree", AG, "Carrying the Licence", "API terms"), ("dnop", DN, "Downstream Operators", "Lunar Logistics")):
        await E("goId('%s')" % step); await pg.wait_for_timeout(500)
        t = await E("[...document.querySelectorAll('#view .stbar .cmvw button')].map(b=>[b.textContent, b.getAttribute('aria-pressed')])"); chk("%d %s - the Map / List switch, Map pressed" % (w, step), t, t == [["Map", "true"], ["List", "false"]])
        t = await E("[(document.querySelector('#view .cdaddrow .cdadl')||{}).textContent, (document.querySelector('#view .stdown .lk')||{}).textContent]")
        chk("%d %s - the add box's drop line and the download link" % (w, step), t, t == ["or drop a spreadsheet of " + ("agreements" if step == "agree" else "Downstream Operators") + " here (.xlsx or .csv)", "Download " + ("the agreements" if step == "agree" else "the Downstream Operators") + " as a spreadsheet (.xlsx)"])
        await pg.locator("#view .stbar .cmvw button[data-v=list]").click(); await pg.wait_for_timeout(400)
        t = await E("[...document.querySelectorAll('#view .stlist thead th')].map(x=>x.textContent)"); chk("%d %s - the List, its columns in order" % (w, step), t, t == C)
        if SHOT: await pg.screenshot(path=SHOT + "/454 - built, %s, List, %d.png" % (nm, w), full_page=True)
        await pg.locator("#view .stlist tbody tr").first.click(); await pg.wait_for_timeout(500)
        t = await E("[!!document.querySelector('#view .stw>.stlpanel .cdopen'), !!document.querySelector('#view .stw>.stlist'), !!document.querySelector('#view .stw>.cmlveil')]"); chk("%d %s - a row opens the record over the list, the list behind" % (w, step), t, t == [True, True, True])
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(500)
        t = await E("[!!document.querySelector('#view .stlpanel'), !!document.querySelector('#view .stlist'), (document.activeElement.closest('tr')||{}).dataset ? document.activeElement.closest('tr').dataset.k : null]"); chk("%d %s - closing returns to the list, on its row" % (w, step), t, t == [False, True, "0"])
        await E("S.stView={}; draw()"); await pg.wait_for_timeout(300); t = await E("stView('%s')" % step); chk("%d %s - the switch remembers per step" % (w, step), t, t == "map")
        async with pg.expect_download() as dl: await pg.locator("#view .stdown .lk").click()
        d = await dl.value; raw = open(await d.path(), "rb").read(); b64 = base64.b64encode(raw).decode()
        t = await E(COLS, b64); chk("%d %s - Download: a sheet with the same columns" % (w, step), t, t == C)
        before = await E("JSON.stringify([cdAgs(), dnList()])"); t = await E(FILE, [b64, "back.xlsx"]); after = await E("JSON.stringify([cdAgs(), dnList()])")
        chk("%d %s - the downloaded sheet dropped back changes nothing" % (w, step), [t, before == after], before == after and t.startswith("Nothing to change"))
        if step == "agree": csv = "Agreement,Kind,The dealing it covers,Carries the reference\nAPI terms,Licence agreement,Something else,No\nWholesale terms,,Moon Box to wholesalers,Yes\n"
        else: csv = "Operator,Agreement,Date of signing,AIC-DC licence\nOrbit Apps,Reseller agreement 2024,2024-06-12,No\nComet Corp,API terms,2025-01-02,Yes\n"
        t = await E(FILE, [base64.b64encode(csv.encode()).decode(), "more.csv"])
        if step == "agree":
          r = await E("cdAgs().map(a=>[a.form, a.kind||null, a.dealing, a.carriage])")
          chk("%d %s - one new and one existing: one added; the existing keeps its dealing and carriage, gains its empty kind" % (w, step), [t, r], r == [["API terms", "Licence agreement", "Moon Box to developers", "referenced"], ["Reseller agreement 2024", None, "Moon Box to resellers", "to_notify"], ["Wholesale terms", None, "Moon Box to wholesalers", "referenced"]] and t.startswith("1 added, 1 updated"))
        else:
          r = await E("dnList().map(o=>[o.name, (o.deals||[]).map(d=>[cdName(...dnAg(d.agreement)), d.signed_on||null]), o.has_own_licence===undefined?null:o.has_own_licence])")
          chk("%d %s - one new and one existing: one added; Orbit Apps gains its empty date and licence answer" % (w, step), [t, r], r == [["Lunar Logistics", [["API terms", "2025-03-03"]], True], ["Orbit Apps", [["Reseller agreement 2024", "2024-06-12"]], False], ["Comet Corp", [["API terms", "2025-01-02"]], True]] and t.startswith("1 added, 1 updated"))
        t = await E(FILE, [base64.b64encode(b"Name,Kind\nX,Y\n").decode(), "bad.csv"])
        chk("%d %s - a sheet without the naming column: the Component Map's message" % (w, step), t, t == "This file has no column headed " + C[0] + ".")
      await ctx.close()
    print("errors:", errs); ok &= not errs
    print("r454", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
