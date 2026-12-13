import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R374'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
import os
FOOT = "(()=>{const p=document.querySelector('#view .nav.dock .mapopen'); return p ? [...p.querySelectorAll('a')].map(a=>a.textContent) : null})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width):
      pg = await b.new_page(viewport={"width": width, "height": 1100}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(500)
      await pg.evaluate("""()=>{const c=capsOf(); c.forEach(x=>{ if (x.supplier && x.supplier.related_party===undefined) x.supplier.related_party=false; }); delete c[1].part; delete c[5].supplier.has_own_licence; c.push({name:'Flower Waterer', part:'Waters the flowers', supplied:true, supplier:{name:''}}); remember(); draw();}"""); await pg.wait_for_timeout(500)
      return pg
    pg = await page(1440); E = pg.evaluate
    WANT = ["Sun Box: its role", "Chat GPT: whether OpenAI has issued an AIC-DC licence for it", "Flower Waterer: who supplies it"]
    if os.environ.get("SHOT374"): await pg.screenshot(path=os.environ["SHOT374"] + "/374 - built, 1440.png")
    t = [await E(FOOT), await E("stepDone('map')")]
    chk("three open - not done; the foot lists exactly those three, in the map's order", t, t == [WANT, False])
    t = await E("(()=>{const p=document.querySelector('#view .nav.dock .mapopen'); return [p.textContent.startsWith('Still to answer: '), getComputedStyle(p).color === getComputedStyle(document.documentElement).getPropertyValue('--warn').trim() || getComputedStyle(p).color]})()")
    chk("the warning line, Still to answer:", t, t[0])
    t = await E("allMissing().filter(x=>x[0]==='map').map(x=>x[1])"); chk("the Issue checklist has the same three", t, t == ["The Component Map › " + w for w in WANT])
    ACT = "(()=>{const a=document.activeElement, o=a&&a.closest('#view .cmopen, #view .cmsupopen'); return [capSel, supSel, !!o, a ? (a.matches('.cmhf.pt') ? 'role' : a.matches('.cmlicq button') ? 'licence' : a.matches('select.cmwho') ? 'who' : a.matches('.cmsoq button') ? 'related' : a.matches('.cmmx button.mk') ? 'matrix' : a.tagName + '.' + a.className) : null]})()"
    for k, (idx, q) in enumerate([(1, "role"), (5, "licence"), (6, "who")]):
      await pg.locator("#view .nav.dock .mapopen a").nth(k).click(); await pg.wait_for_timeout(500)
      t = await E(ACT); chk("link %d opens its card at its question" % (k + 1), t, t == [idx, None, True, q])
      await E("capClose()"); await pg.wait_for_timeout(300)
    await pg.locator("#view .nav.dock .mapopen a").nth(0).click(); await pg.wait_for_timeout(400)
    await pg.locator("#view .cmopen .cmohead .cmhf.pt").fill("Lights the yard"); await pg.locator("#view .cmopen .cmohead .cmhf.pt").press("Tab"); await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(FOOT); chk("the role given - two left", t, t == WANT[1:])
    await pg.locator("#view .nav.dock .mapopen a").nth(0).click(); await pg.wait_for_timeout(400)
    await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="no", exact=True).click(); await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(FOOT); chk("Chat GPT's licence answered - one left", t, t == WANT[2:])
    await pg.locator("#view .nav.dock .mapopen a").nth(0).click(); await pg.wait_for_timeout(400)
    await pg.locator("#view .cmopen select.cmwho").select_option(label="Anthropic"); await pg.wait_for_timeout(400)
    t = await E(FOOT); chk("Flower Waterer's Supplier chosen - its licence question now open", t, t == ["Flower Waterer: whether Anthropic has issued an AIC-DC licence for it"])
    await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="no", exact=True).click(); await E("capClose()"); await pg.wait_for_timeout(400)
    t = [await E(FOOT), await E("stepDone('map')"), await E("allMissing().filter(x=>x[0]==='map').length")]
    chk("all answered - done, no warning in the foot, none in the checklist", t, t == [None, True, 0])
    A = await E("capsOf().findIndex(c=>c.name==='Astral Plane')")
    await E("i=>{capPick(i)}", A); await pg.wait_for_timeout(400); await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    t = [await E(FOOT), await E("stepDone('map')")]; chk("yes for Astral Plane, an empty Matrix - its Licence Matrix open", t, t == [["Astral Plane: its Licence Matrix"], False])
    await pg.locator("#view .cmopen .cmmx button.mk").first.click(); await pg.wait_for_timeout(300)
    t = [await E(FOOT), await E("stepDone('map')")]; chk("one mark set - done again", t, t == [None, True])
    await E("capClose()"); await pg.wait_for_timeout(300)
    await E("capsOf().forEach(c=>{ if (c.supplier && c.supplier.name==='Capgemini') delete c.supplier.related_party; }); remember(); draw()"); await pg.wait_for_timeout(300)
    t = await E(FOOT); chk("Capgemini's Related Party answer cleared - listed", t, t == ["Capgemini: whether it is a Related Party"])
    await pg.locator("#view .nav.dock .mapopen a").nth(0).click(); await pg.wait_for_timeout(600)
    t = await E(ACT); chk("its link opens Capgemini's box at the question", t, t[0] is None and t[1] and t[2] and t[3] == "related")
    await E("supClose()"); await pg.wait_for_timeout(300)
    await E("const c=capsOf(); for (let n=0;n<5;n++) c.push({name:'Extra '+(n+1), supplied:true, supplier:{name:''}}); remember(); draw()"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const p=document.querySelector('#view .nav.dock .mapopen'); return [p.querySelectorAll('a').length, p.textContent.trim().endsWith(' and ' + (mapOpen().length - 5) + ' more.'), mapOpen().length]})()")
    chk("past six - the first five and n more", t, t[0] == 5 and t[1] and t[2] > 6)
    await pg.close()
    pg = await page(420); E = pg.evaluate
    t = await E("(()=>{const p=document.querySelector('#view .nav.dock .mapopen'), n=document.querySelector('#view .nav.dock'); return [p.querySelectorAll('a').length, p.scrollWidth <= p.clientWidth + 1, n.getBoundingClientRect().right <= innerWidth + 1, document.documentElement.scrollWidth <= innerWidth, Math.round(p.getBoundingClientRect().height) > 20, (()=>{const a=n.querySelector('.dk.b').getBoundingClientRect(), z=n.querySelector('.dk.n').getBoundingClientRect(), d=p.getBoundingClientRect(); return a.right <= z.left && a.top >= d.bottom && z.top >= d.bottom})()]})()")
    if os.environ.get("SHOT374"): await pg.screenshot(path=os.environ["SHOT374"] + "/374 - built, 420.png")
    chk("at 420 - the foot wraps without overflow, the line above the two ends, the ends apart", t, t[0] == 3 and t[1] and t[2] and t[3] and t[4] and t[5])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r374", "PASS" if ok else "FAIL")
asyncio.run(main())
