import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R391'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
import os
SHOT = os.environ.get("SHOT391")
AGR = "[{form:'General terms of sale', dealing:'To consumers', refers_to_licence:true}, {form:'Reseller agreement 2024', dealing:'To resellers', refers_to_licence:false, reason_if_not:'Existing contract, renewal due in March'}, {form:'Pilot agreement', dealing:'To one business'}]"
PREP = "ensureP('A').core=true; S.supplied=true; S.decl.entries.published_at={domain:'flowers.example', page:'https://flowers.example/aic-dc/flowers'}; S.deployment.supply_agreements=" + AGR + "; remember(); goId('agree')"
LINES = "[...document.querySelectorAll('#view .item')].filter(x=>x.querySelector('.reftick')).map(x=>{const t=x.querySelector('.reftick'), b=t.querySelector('.rtk'); return {name:x.querySelector('.ih .it').textContent, cls:t.className, box:b?b.getAttribute('aria-checked'):null, words:(t.querySelector('.rtw')||{}).textContent||null, why:(t.querySelector('.rtr')||{}).textContent||null, todo:x.querySelector('.ih .ist').textContent, shut:x.classList.contains('shut')}})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(600); E = pg.evaluate
      await E(PREP); await pg.wait_for_timeout(500); await E("document.querySelectorAll('#view .item').forEach(x=>x.classList.add('shut'))"); await pg.wait_for_timeout(100)
      T = await E("today()")
      L = await E(LINES)
      chk("%d - the three closed lines: ticked and referenced; the red box, the gap and its reason; To do" % w, L, len(L) == 3 and L[0]["box"] == "true" and L[0]["words"] == "The licence is referenced" and L[1]["box"] == "false" and "gap" in L[1]["cls"] and L[1]["words"] == "Not yet: recorded as a gap" and L[1]["why"] == "Existing contract, renewal due in March" and L[2]["box"] is None and L[2]["todo"] == "To do" and not L[0]["todo"] and not L[1]["todo"])
      t = await E("[...document.querySelectorAll('#view .reftick.gap .rtb')].map(x=>getComputedStyle(x).borderTopColor).concat([...document.querySelectorAll('#view .reftick.on .rtb')].map(x=>getComputedStyle(x).backgroundColor))")
      chk("%d - the gap's box in the red, the tick's in the azure" % w, t, t == ["rgb(180, 35, 24)", "rgb(24, 95, 165)"])
      if SHOT: await pg.locator("#view .item").first.locator("xpath=..").screenshot(path=SHOT + "/391 - built, %d.png" % w)
      t = await E("[...document.querySelectorAll('#view .item')].map(x=>{x.classList.remove('shut'); const f=[...x.querySelectorAll('.f')].find(f=>/Does it refer to the licence/.test(f.textContent)); return f ? getComputedStyle(f).display !== 'none' : false})")
      chk("%d - the yes/no inside stays only where unanswered" % w, t, t == [False, False, True])
      t = await E("[...document.querySelectorAll('#view .item')].map(x=>!!x.querySelector('.accq') && !x.querySelector('.ih .accq'))")
      chk("%d - the Access questions still sit inside each entry, not on the line" % w, t, t == [True, True, True])
      await E("document.querySelectorAll('#view .item').forEach(x=>x.classList.add('shut'))")
      await pg.locator("#view .reftick[data-i='0'] .rtk").click(); await pg.wait_for_timeout(400)
      t = await E("(()=>{const a=S.deployment.supply_agreements[0], it=document.querySelector('#view .reftick[data-i=\"0\"]').closest('.item'), ae=document.activeElement, f=ae&&ae.closest('.f'); return [a.refers_to_licence, a.gap_from, a.gap_closed, it.classList.contains('shut'), f?/Why not yet\\?/.test(f.textContent):false]})()")
      chk("%d - unticking the first: false, gap_from today, the entry opened at Why not yet?" % w, t, t == [False, T, None, False, True])
      await pg.locator("#view .reftick[data-i='1'] .rtk").click(); await pg.wait_for_timeout(400)
      t = await E("(()=>{const a=S.deployment.supply_agreements[1]; return [a.refers_to_licence, a.gap_closed, (document.querySelector('#view .reftick[data-i=\"1\"] .rtw')||{}).textContent]})()")
      chk("%d - ticking the second: true, gap_closed today" % w, t, t == [True, T, "The licence is referenced"])
      await E("document.querySelectorAll('#view .item').forEach(x=>{x.classList.remove('shut')}); 0")
      await E("(()=>{const x=[...document.querySelectorAll('#view .item')][2], f=[...x.querySelectorAll('.f')].find(f=>/Does it refer to the licence/.test(f.textContent)); [...f.querySelectorAll('button')].find(b=>b.textContent.trim()==='no').click()})()"); await pg.wait_for_timeout(500)
      t = await E("(()=>{const a=S.deployment.supply_agreements[2]; return [a.refers_to_licence, a.gap_from, (document.querySelector('#view .reftick[data-i=\"2\"] .rtw')||{}).textContent||null]})()")
      chk("%d - answering no inside the third: a gap from today, its line shows the red box" % w, t, t == [False, T, "Not yet: recorded as a gap"])
      t = await E("JSON.stringify(record())")
      chk("%d - the published record carries no gap dates; refers_to_licence kept" % w, [("gap_from" in t), ("gap_closed" in t), t.count("refers_to_licence")], "gap_from" not in t and "gap_closed" not in t and t.count("refers_to_licence") >= 3)
      if w == 420:
        await E("S.deployment.supply_agreements[0].refers_to_licence=true; S.deployment.supply_agreements[2].reason_if_not='Signed before the licence, renewal next year'; remember(); draw()"); await pg.wait_for_timeout(400)
        await E("document.querySelectorAll('#view .item').forEach(x=>x.classList.add('shut'))"); await pg.wait_for_timeout(100)
        t = await E("[...document.querySelectorAll('#view .item')].filter(x=>x.querySelector('.reftick:not(.none)')).map(x=>{const R=e=>e.getBoundingClientRect(), rm=R(x.querySelector('.ih .rm')), it=R(x.querySelector('.ih .it')), tk=R(x.querySelector('.reftick')); const over=[...x.querySelectorAll('.ih .it, .reftick .rtw, .reftick .rtr')].some(e=>{const r=R(e); return r.right>rm.left+1 && r.bottom>rm.top+1 && r.top<rm.bottom-1}); return {over, under: tk.top >= it.bottom - 1, left: Math.round(tk.left) <= Math.round(it.left) + 2}})")
        chk("420 - no line's text overlaps Remove; the tick sits under the name", t, t and all(not x["over"] and x["under"] and x["left"] for x in t))
        if SHOT: await pg.locator("#view .item").first.locator("xpath=..").screenshot(path=SHOT + "/391 - built, 420.png")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r391", "PASS" if ok else "FAIL")
asyncio.run(main())
