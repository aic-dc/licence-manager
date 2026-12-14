import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT397")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R397'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
CAPS = [{"name": "Moon Box", "part": "The Deliverable", "supplied": False}]
AGS = [{"form": "General terms of sale", "dealing": "Moon Box to consumers", "carriage": "referenced", "refers_to_licence": True},
       {"form": "Reseller agreement 2024", "dealing": "Moon Box to resellers, for resale", "refers_to_licence": False, "reason_if_not": "Signed in 2024, renewed next year"},
       {"form": "Enterprise agreement with the City", "dealing": "Moon Box to the City of Utrecht", "carriage": "notified", "notified_on": "2026-12-16", "refers_to_licence": False},
       {"form": "Pilot agreement", "dealing": "Moon Box to a school"}]
BOXES = """[...document.querySelectorAll('#view .cdcol>[data-i]')].map(b=>{const c=b.querySelector('.cdchip'); return {k: (b.querySelector(':scope>.k')||{}).textContent||null, nm: (b.querySelector('.nm')||{}).textContent, chip: c ? [c.textContent, getComputedStyle(c).backgroundColor, getComputedStyle(c).color] : null, todo: !!b.querySelector('.cdst'), open: b.classList.contains('cdopen')}})"""
HEADS = """(()=>{const v=document.querySelector('#view .cdd>svg.cdlinks'), o=v.getBoundingClientRect(), bx=[...document.querySelectorAll('#view .cdcol>[data-i]')].map(b=>b.getBoundingClientRect()); return {n: v.querySelectorAll('path.hd').length, dash: [...v.querySelectorAll('path')].filter(p=>{const d=getComputedStyle(p).strokeDasharray; return d && d!=='none'}).length,
  touch: [...v.querySelectorAll('path.hd')].map(p=>{const b=p.getBBox(), tx=o.left+b.x+b.width, ty=o.top+b.y+b.height/2; return bx.findIndex(r=>Math.abs(tx-r.left)<=1.6 && ty>r.top && ty<r.bottom)})}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 600 else str(got)[:600] + "…"); ok &= bool(cond)
    async def page(width, motion="no-preference"):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(500)
      await pg.evaluate("ags => { S.supplied = true; S.deployment.supply_agreements = ags; remember(); goId('agree'); }", AGS); await pg.wait_for_timeout(900)
      return pg
    pg = await page(1440); E = pg.evaluate
    t = await E("[...document.querySelector('#view .cdframe').children].map(e=>e.className)"); chk("the frame holds the Deliverable only", t, t == ["cdhead", "cddv"])
    t = await E("(document.querySelector('#view .cddv .nm')||{}).textContent"); chk("the Deliverable named", t, t == "Moon Box")
    t = await E(BOXES)
    chk("four boxes, their kind lines", [x["k"] for x in t], [x["k"] for x in t] == ["Carrying Agreement", "Pre-existing Agreement", "Pre-existing Agreement", "Carrying Agreement"])
    chk("the three chips in their colours, none on the fourth", [x["chip"] for x in t], [x["chip"] for x in t] == [["✓The licence is referenced", "rgb(234, 241, 249)", "rgb(31, 95, 168)"], ["◷To be notified", "rgb(252, 239, 220)", "rgb(138, 75, 0)"], ["✉Notified on 16 December 2026", "rgb(229, 242, 233)", "rgb(43, 110, 63)"], None])
    chk("To do on the fourth only", [x["todo"] for x in t], [x["todo"] for x in t] == [False, False, False, True])
    t = await E("/recorded as a gap|Why not yet\\?|within three days/i.test(document.body.innerText)"); chk("no gap, no Why not yet?, no teaching line", t, t is False)
    t = await E(HEADS); chk("four arrowheads, each touching a box's left edge, solid; the one dashed line the branch to Add an agreement", t, t["n"] == 4 and sorted(t["touch"]) == [0, 1, 2, 3] and t["dash"] == 1)
    t = await E("(document.querySelector('#view .nav.dock .dst')||{}).textContent"); chk("the foot", t, t == "1 entry is still needed here. You can go on and come back.")
    if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/397 - built, four documents, 1440.png", full_page=False)
    before = await E("(()=>{const d=document.querySelector('#view .cdd').getBoundingClientRect().top; return [...document.querySelectorAll('#view .cdcol>[data-i]')].map(b=>Math.round(b.getBoundingClientRect().top-d))})()")
    await pg.locator('#view .cdbox[data-i="3"]').click(); await pg.wait_for_timeout(700)
    after = await E("(()=>{const d=document.querySelector('#view .cdd').getBoundingClientRect().top; return [...document.querySelectorAll('#view .cdcol>[data-i]')].map(b=>Math.round(b.getBoundingClientRect().top-d))})()")
    chk("opening the fourth keeps the others in place", [before, after], before[:3] == after[:3] and abs(before[3] - after[3]) <= 1)
    t = await E(HEADS); chk("and the arrows on their boxes", t, sorted(t["touch"]) == [0, 1, 2, 3])
    q = pg.locator("#view .cdopen")
    await q.locator(".cdq").nth(0).get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(300)
    await pg.locator("#view .cdopen .cdq").nth(1).get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    await pg.locator("#view .cdopen input.cd-date").fill("2026-12-16"); await pg.locator("#view .cdopen input.cd-date").dispatch_event("change"); await pg.wait_for_timeout(300)
    if SHOT: await pg.locator("#view .cdw").screenshot(path=SHOT + "/397 - built, a box open, 1440.png")
    await E("cdClose()"); await pg.wait_for_timeout(600)
    t = (await E(BOXES))[3]; chk("answered no, yes, a date: a notified box", t, t["k"] == "Pre-existing Agreement" and t["chip"][0] == "✉Notified on 16 December 2026" and not t["todo"])
    t = await E("(document.querySelector('#view .nav.dock .dst')||{}).textContent"); chk("the step looks complete", t, t == "This step looks complete.")
    t = await E("record().deployment.supply_agreements")
    chk("the record: no tool fields; which are pre-existing, and when notice was given", t, all(not ({"kind", "carriage", "notified_on", "gap_from", "gap_closed", "refers_to_licence", "reason_if_not"} & set(a)) for a in t) and "pre_existing" not in t[0] and [t[2].get("pre_existing"), t[2].get("notice_given_on")] == [True, "2026-12-16"] and t[3].get("pre_existing") is True and t[3].get("notice_given_on"))
    # the library
    await pg.locator("#view .cdadd").click(); await pg.wait_for_timeout(600)
    t = await E("[document.querySelectorAll('#view .cdcol>[data-i]').length, !!document.querySelector('#view .cdopen select.cdkind'), document.activeElement && document.activeElement.matches('select.cdkind'), [...document.querySelectorAll('#view .cdopen select.cdkind option')].map(o=>o.textContent)]")
    chk("+ Add an agreement opens a new box with the kinds", t, t[0] == 5 and t[1] and t[3] == ["Choose…", "General terms of sale or service", "Licence agreement", "Enterprise agreement", "Reseller agreement", "Internal service rules", "Something else…"])
    await pg.locator("#view .cdopen select.cdkind").select_option("Reseller agreement"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelector('#view .cdopen .cd-form').value, S.deployment.supply_agreements[4].kind]"); chk("Reseller agreement fills the name", t, t == ["Reseller agreement", "Reseller agreement"])
    await pg.locator("#view .cdopen .cd-form").fill("Reseller agreement 2024"); await pg.locator("#view .cdopen .cd-form").press("Tab"); await pg.wait_for_timeout(200)
    await E("cdClose()"); await pg.wait_for_timeout(600)
    t = (await E(BOXES))[4]["nm"]; chk("renamed: Reseller agreement 2024", t, t == "Reseller agreement 2024")
    await pg.locator('#view .cdbox[data-i="4"]').click(); await pg.wait_for_timeout(600)
    await pg.locator("#view .cdopen select.cdkind").select_option("__new"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cdopen .cdnew .cdnewin").fill("Data licence"); await pg.locator("#view .cdopen .cdnew .cdnewin").press("Enter"); await pg.wait_for_timeout(500)
    t = await E("[[...document.querySelectorAll('#view .cdopen select.cdkind option')].map(o=>o.textContent).includes('Data licence'), S.deployment.supply_agreements[4].kind, S.deployment.supply_agreements[4].form]")
    chk("Something else…: Data licence in the dropdown, the box keeps its own name", t, t == [True, "Data licence", "Reseller agreement 2024"])
    t = await E("(async()=>JSON.parse(await (await store.dir.getFileHandle('carrying-kinds.json')).getFile().then(f=>f.text())).kinds)()"); chk("kept in the folder", t, t == ["Data licence"])
    if SHOT: await pg.locator("#view .cdopen .cdlibl .lk").click(); await pg.wait_for_timeout(300); await pg.locator("#view .cdopen").screenshot(path=SHOT + "/397 - built, the library, 1440.png"); await pg.locator("#view .cdopen .cdlibl .lk").click(); await pg.wait_for_timeout(300)
    t = await E("record().deployment.supply_agreements[4]"); chk("the record carries no kind", t, "kind" not in t and t["form"] == "Reseller agreement 2024")
    # a second licence in the same folder
    await E("cdClose()"); await pg.wait_for_timeout(500); await E("saveNow()"); await pg.wait_for_timeout(300)
    await E("(async()=>{ cdLib = null; cdLibOf = null; await newLicence(); const _e=S.decl.entries; _e.deliverable='Sun Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=[{name:'Sun Box', part:'The Deliverable', supplied:false}]; remember(); gateMoved(); goId('agree'); })()"); await pg.wait_for_timeout(900)
    await pg.locator("#view .cdadd").click(); await pg.wait_for_timeout(700)
    t = await E("[...document.querySelectorAll('#view .cdopen select.cdkind option')].map(o=>o.textContent)"); chk("a second licence in the folder offers Data licence", t, "Data licence" in t)
    await pg.locator("#view .cdopen .cdlibl .lk").click(); await pg.wait_for_timeout(300)
    await pg.locator('#view .cdopen .cdlib li[data-kind="Data licence"]').get_by_role("button", name="Remove").click(); await pg.wait_for_timeout(500)
    t = [await E("[...document.querySelectorAll('#view .cdopen select.cdkind option')].map(o=>o.textContent).includes('Data licence')"), await E("(async()=>JSON.parse(await (await store.dir.getFileHandle('carrying-kinds.json')).getFile().then(f=>f.text())).kinds)()")]
    chk("Edit the library removes it", t, t == [False, []])
    t = await E("(async()=>{ const l = await store.list(); return l.length })()"); chk("the folder's licences listed as before, the library file aside", t, t == 2)
    await pg.close()
    # 420
    pg = await page(420); E = pg.evaluate
    t = await E("(()=>{const f=document.querySelector('#view .cdframe').getBoundingClientRect(); return [...document.querySelectorAll('#view .cdcol>[data-i]')].map(b=>b.getBoundingClientRect()).every(r=>r.top > f.bottom)})()"); chk("420 - the boxes stack under the frame", t, t)
    t = await E(HEADS); chk("420 - a branch to each", t, t["n"] == 4 and sorted(t["touch"]) == [0, 1, 2, 3])
    t = await E("document.documentElement.scrollWidth <= innerWidth"); chk("420 - nothing wider than the page", t, t)
    if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/397 - built, four documents, 420.png", full_page=False)
    await pg.locator('#view .cdbox[data-i="3"]').click(); await pg.wait_for_timeout(700)
    t = await E(HEADS); chk("420 - a box open, the branches on their boxes", t, sorted(t["touch"]) == [0, 1, 2, 3])
    if SHOT: await pg.locator("#view .cdw").screenshot(path=SHOT + "/397 - built, a box open, 420.png")
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r397", "PASS" if ok else "FAIL")
asyncio.run(main())
