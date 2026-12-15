import asyncio, os, json
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT419")
LIC = """(async(dv)=>{ await newLicence(); const _e=S.decl.entries; _e.deliverable=dv; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; S.deployment.ai_capabilities=[{name:dv, part:'The Deliverable', supplied:false}]; S.deployment.supply_agreements=[{form:'General terms of sale', dealing:dv+' to consumers', carriage:'referenced'}, {}]; _e.published_at={page:'https://orbit.example/aic-dc/'+dv.replace(' ','')}; remember(); gateMoved(); S.at='agree'; draw(); cdSel=1; draw(); })"""
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R419'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; cdLib=null; cdLibOf=null; await %s('Moon Box');}""" % LIC
KS = "[...document.querySelectorAll('#view .cdopen .cdklist .cdkrow .t')].map(x=>x.textContent)"
FILE = "(async()=>JSON.parse(await (await store.dir.getFileHandle('carrying-kinds.json')).getFile().then(f=>f.text())).kinds)()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      btn = pg.locator("#view .cdopen button.cdkind")
      t = await E("(()=>{const b=document.querySelector('#view .cdopen button.cdkind'), f=b.parentElement; return [b.getAttribute('role'), b.textContent, Math.round(b.getBoundingClientRect().width), Math.round(f.getBoundingClientRect().width), !!document.querySelector('#view .cdopen select')]})()")
      chk("%d - Kind of agreement: the Manager's own combobox, Choose…, its control's width in the standard open box (475), no select" % w, t, t[0] == "combobox" and t[1] == "Choose…" and abs(t[2] - t[3]) <= 2 and not t[4])
      await btn.click(); await pg.wait_for_timeout(300)
      t = await E("[%s, (document.querySelector('#view .cdopen .cdkfoot')||{}).textContent, document.querySelector('#view .cdopen .cdklist').getAttribute('role'), document.querySelector('#view .cdopen button.cdkind').getAttribute('aria-expanded')]" % KS)
      chk("%d - the list: the five kinds and + Add a kind of agreement" % w, t, t == [["General terms of sale or service", "Licence agreement", "Enterprise agreement", "Reseller agreement", "Internal service rules"], "+ Add a kind of agreement", "listbox", "true"])
      row = pg.locator("#view .cdopen .cdklist .cdkrow", has_text="Licence agreement")
      await row.hover(); await pg.wait_for_timeout(200)
      t = await E("[...document.querySelectorAll('#view .cdopen .cdkrow')].filter(r=>getComputedStyle(r.querySelector('.cdkact')).display!=='none').map(r=>[r.querySelector('.t').textContent, [...r.querySelectorAll('.cdkact .lk')].map(x=>x.textContent)])")
      chk("%d - Rename and Remove on the line under the pointer" % w, t, t == [["Licence agreement", ["Rename", "Remove"]]] or (w == 420 and ["Licence agreement", ["Rename", "Remove"]] in t))
      if SHOT and w == 1440: await pg.screenshot(path=SHOT + "/419 - built, the list open, %d.png" % w, clip=await E("(()=>{const r=document.querySelector('#view .cdopen').getBoundingClientRect(); return {x:Math.max(0,r.left-10), y:Math.max(0,r.top+window.scrollY-10), width:r.width+20, height:Math.min(900,r.height+300)}})()"), full_page=True)
      await row.get_by_role("button", name="Rename").click(); await pg.wait_for_timeout(300)
      ed = pg.locator("#view .cdopen .cdkedit input"); await ed.fill("Software licence"); await ed.press("Enter"); await pg.wait_for_timeout(400)
      t = [await E(KS), await E(FILE)]
      chk("%d - Licence agreement renamed Software licence, in the list and in the folder" % w, t, "Software licence" in t[0] and "Licence agreement" not in t[0] and t[0].index("Software licence") == 1 and "Software licence" in t[1])
      await pg.locator("#view .cdopen .cdklist .cdkrow", has_text="Internal service rules").hover()
      await pg.locator("#view .cdopen .cdklist .cdkrow", has_text="Internal service rules").get_by_role("button", name="Remove").click(); await pg.wait_for_timeout(400)
      t = [await E(KS), await E(FILE)]; chk("%d - Internal service rules removed" % w, t, "Internal service rules" not in t[0] and "Internal service rules" not in t[1])
      await pg.locator("#view .cdopen .cdkfoot").click(); await pg.wait_for_timeout(300)
      ed = pg.locator("#view .cdopen .cdkedit input"); await ed.fill("Data licence")
      if SHOT: await pg.screenshot(path=SHOT + "/419 - built, adding a kind, %d.png" % w, clip=await E("(()=>{const r=document.querySelector('#view .cdopen').getBoundingClientRect(); return {x:Math.max(0,r.left-10), y:Math.max(0,r.top+window.scrollY-10), width:Math.min(r.width+20, window.innerWidth-Math.max(0,r.left-10)), height:Math.min(900,r.height+300)}})()"), full_page=True)
      await ed.press("Enter"); await pg.wait_for_timeout(400)
      t = await E("[S.deployment.supply_agreements[1].kind, S.deployment.supply_agreements[1].form, document.querySelector('#view .cdopen button.cdkind').textContent, document.querySelector('#view .cdopen button.cdkind').getAttribute('aria-expanded')]")
      chk("%d - + Add a kind of agreement: Data licence added and chosen, the empty Name filled" % w, t, t == ["Data licence", "Data licence", "Data licence", "false"])
      t = await E(FILE); chk("%d - the folder's kinds" % w, t, t == ["General terms of sale or service", "Software licence", "Enterprise agreement", "Reseller agreement", "Data licence"])
      # keyboard alone
      await btn.focus(); await pg.keyboard.press("ArrowDown"); await pg.wait_for_timeout(250)
      t = await E("[document.querySelector('#view .cdopen button.cdkind').getAttribute('aria-expanded'), (document.querySelector('#view .cdopen .cdkrow.hi .t')||{}).textContent]")
      chk("%d - keyboard: ArrowDown opens on the chosen kind" % w, t, t == ["true", "Data licence"])
      await pg.keyboard.press("Home"); await pg.keyboard.press("ArrowDown"); await pg.wait_for_timeout(150)
      await pg.keyboard.press("Tab"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300); await pg.keyboard.press("ControlOrMeta+a"); await pg.keyboard.type("Software licence 2"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(400)
      t = await E("[%s[1], document.activeElement && document.activeElement.matches('button.cdkind'), S.deployment.supply_agreements[1].form]" % KS)
      chk("%d - keyboard: Tab to Rename, Enter renames, Enter saves, the focus back on the dropdown, the Name untouched" % w, t, t == ["Software licence 2", True, "Data licence"])
      await pg.keyboard.type("en"); await pg.wait_for_timeout(150); t = await E("(document.querySelector('#view .cdopen .cdkrow.hi .t')||{}).textContent"); chk("%d - type-ahead" % w, t, t == "Enterprise agreement")
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
      t = await E("[!!document.querySelector('#view .cdopen .cdklist'), document.querySelector('#view .cdopen button.cdkind').textContent]"); chk("%d - Escape closes, the choice unchanged" % w, t, t == [False, "Data licence"])
      t = await E("/library/i.test(document.body.innerText)"); chk("%d - no visible text reads library" % w, t, t is False)
      # a second licence in the same folder
      await E("saveNow()"); await pg.wait_for_timeout(300)
      await E("(async()=>{ cdLib=null; cdLibOf=null; await (%s)('Sun Box'); })()" % LIC); await pg.wait_for_timeout(900)
      await btn.click(); await pg.wait_for_timeout(300)
      t = await E(KS); chk("%d - a second licence in the folder: the same kinds" % w, t, t == ["General terms of sale or service", "Software licence 2", "Enterprise agreement", "Reseller agreement", "Data licence"])
      if SHOT and w == 420: await pg.screenshot(path=SHOT + "/419 - built, the list open, %d.png" % w, full_page=False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r419", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
