import asyncio, os, sys, tempfile
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import lines_catalogue as LC
import r419, r421
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT422")
NOTE = "No Operator named; the agreement stands for them."
FOOT = r421.FOOT
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    async def page(path, setup):
      pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=path, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(setup); await pg.wait_for_timeout(700); return pg
    pg = await page(PAGE, r421.SETUP); E = pg.evaluate
    # 1. a Requirement received naming Reciprocity, R's Commitment empty: a warning only
    base = await E("[allMissing().length, signCount().n]")
    await E("S.deployment.requirements_received=[{profile:'R', set_by:'Lunar Logistics', position:'downstream operator'}]; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const b=document.querySelector('#view tr[data-l=\"R\"] button.mxd[data-k=\"core\"]'); return [b.className.split(' ').includes('amber'), b.className.split(' ').includes('on')]})()")
    chk("Reciprocity's Commitment, empty and required: its dot amber", t, t == [True, False])
    t = await E(FOOT); chk("the foot line", t, t == [LC.AMBER[0], 0, 1])
    t = await E("[allMissing().length, signCount().n, allMissing().filter(x=>/Reciprocity/.test(x[1])).map(x=>x[1]), allNotes().map(x=>x[1])]")
    chk("the checklist not held up by it: as many open entries as before, it among the notes", [base, t], t[0] == base[0] and t[1] == base[1] and t[2] == [] and t[3] == ["Reciprocity · Commitment: required by a Requirement received (UT.7.5)"])
    await E("openTodo()"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const g=document.querySelector('#todo .tnotes'); return g ? [g.querySelector('h3').firstChild.textContent, g.querySelector('p').textContent, [...g.querySelectorAll('li')].map(li=>li.firstChild.textContent)] : null})()")
    chk("What is still to do: Notes, which do not hold up issue", t, t == ["Notes", "These do not hold up issue.", ["Reciprocity · Commitment: required by a Requirement received (UT.7.5)"]])
    t = await E("[...document.querySelectorAll('#todo .tgroup:not(.tnotes) li')].some(li=>/required by a Requirement received/.test(li.textContent))"); chk("and not among the groups before signing", t, t is False)
    if SHOT: await pg.screenshot(path=SHOT + "/422 - built, the note in What is still to do.png")
    await E("document.getElementById('todo').remove()")
    # 2. a UT.7.4 amber dot still blocks
    await E("ensureP('R').upstream=true; remember(); draw()"); await pg.wait_for_timeout(400)
    t = await E("[document.querySelector('#view tr[data-l=\"R\"] button.mxd[data-k=\"upstream\"]').classList.contains('amber'), allMissing().filter(x=>/UT\\.7\\.4/.test(x[1])).map(x=>x[1])]")
    chk("Reciprocity required of Upstream Suppliers who do not hold it: amber, and it blocks", t, t[0] and t[1] == ["Reciprocity required of Upstream Suppliers: a Supplier on the Component Map does not hold it (UT.7.4)"])
    await pg.close()
    # 3. Kind of agreement: no command keys; Tab reaches Rename, then Remove
    pg = await page(PAGE, r419.SETUP); E = pg.evaluate
    KS = r419.KS
    await pg.locator("#view .cdopen button.cdkind").focus(); await pg.keyboard.press("ArrowDown"); await pg.keyboard.press("ArrowDown"); await pg.wait_for_timeout(250)
    hi = await E("(document.querySelector('#view .cdopen .cdkrow.hi .t')||{}).textContent")
    k0 = await E(KS)
    await pg.keyboard.press("F2"); await pg.wait_for_timeout(250)
    await pg.keyboard.press("Delete"); await pg.wait_for_timeout(250)
    t = await E("[%s, !!document.querySelector('#view .cdopen .cdkedit'), document.activeElement.matches('button.cdkind')]" % KS)
    chk("F2 and Delete do nothing", [hi, t], t == [k0, False, True] and hi == "Licence agreement")
    AE = "(()=>{const a=document.activeElement; return [a.textContent, (a.closest('.cdkrow')||{}).querySelector ? a.closest('.cdkrow').querySelector('.t').textContent : null]})()"
    await pg.keyboard.press("Tab"); await pg.wait_for_timeout(150); t1 = await E(AE)
    await pg.keyboard.press("Tab"); await pg.wait_for_timeout(150); t2 = await E(AE)
    if SHOT: await pg.screenshot(path=SHOT + "/422 - built, Tab on Remove.png", clip=await E("(()=>{const r=document.querySelector('#view .cdopen').getBoundingClientRect(); return {x:Math.max(0,r.left-10), y:Math.max(0,r.top-10), width:r.width+20, height:Math.min(700,r.height+200)}})()"))
    await pg.keyboard.press("Shift+Tab"); await pg.wait_for_timeout(150); t3 = await E(AE)
    chk("Tab from the highlighted kind: Rename, then Remove; Shift+Tab back to Rename", [t1, t2, t3], t1 == ["Rename", "Licence agreement"] and t2 == ["Remove", "Licence agreement"] and t3 == t1)
    await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cdopen .cdkedit input'), document.activeElement.matches('.cdkedit input'), (document.activeElement||{}).value]")
    chk("Enter on Rename opens the field", t, t == [True, True, "Licence agreement"])
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(250)
    await pg.keyboard.press("Tab"); await pg.keyboard.press("Tab"); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cdopen .cdklist'), !!document.activeElement.closest('#view .cdopen'), document.activeElement.matches('button.cdkind'), %s]" % KS)
    chk("Tab on from Remove: the list closes, the focus on the next control, nothing removed", t, t[:3] == [False, True, False] and t[3] == [] )
    await pg.close()
    # 4. the catalogue check: fails on a copy whose note's words changed, passes on the build
    src = open(PAGE, encoding="utf-8").read(); assert src.count(NOTE) == 1
    fd, cp = tempfile.mkstemp(suffix=".html"); os.close(fd); open(cp, "w", encoding="utf-8").write(src.replace(NOTE, "No Operator named; the agreement stands for each of them."))
    PRE = "Object.assign(S.deployment.supply_agreements[0], {pre_existing:true, downstream:true}); remember(); draw()"
    res = []
    for path in (cp, PAGE):
      pg = await page(path, r421.SETUP); await pg.evaluate(PRE); await pg.wait_for_timeout(300)
      got = await pg.evaluate(LC.GATHER); res.append([x for x in got if not LC.known(x[1])]); await pg.close()
    os.remove(cp)
    chk("on a copy with the note's words changed, the check fails on it", res[0], [x[1] for x in res[0]] == ["No Operator named; the agreement stands for each of them."])
    chk("on the build it passes", res[1], res[1] == [])
    print("errors:", errs); ok &= not errs
    print("r422", "PASS" if ok else "FAIL")
asyncio.run(main())
