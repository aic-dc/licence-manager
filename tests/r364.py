import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R364'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://openai.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
OPEN = r"""(n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard)')].find(x=>x.querySelector('.cmtx>.nm').textContent===n); return c ? c.dataset.cap : null})"""
END = r"""(n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard)')].find(x=>x.querySelector('.cmtx>.nm').textContent===n); const sp=c&&c.querySelector('.cmspine'); const lab=sp?sp.querySelector('.nmx').getAttribute('aria-label'):''; return sp ? {on: (lab.match(/a (Commitment|Requirement)/g)||[]).length, line: getComputedStyle(sp).borderLeftWidth} : null})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.route("https://openai.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
    i = int(await E(OPEN + "('Chat GPT')"))
    t = await E(END + "('Chat GPT')"); chk("Chat GPT before any licence answer - no Matrix end", t, t is None)
    await E("capPick(%d)" % i); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    t = await E("(()=>{const o=document.querySelector('#view .cmopen'); return [o.querySelector('.cmlich') && o.querySelector('.cmlich').textContent, o.querySelectorAll('.cmmx .mk[role=checkbox]').length, o.querySelector('.cmmx .qh') && o.querySelector('.cmmx .qh').textContent, (o.querySelector('[data-input]')||{}).value]})()")
    chk("on yes with no address - the heading and the Matrix at once, its marks clickable, Filled in manually.", t, t[0] == "AIC-DC Licence for Chat GPT issued by OpenAI" and t[1] == 18 and t[2] == "Filled in manually." and not t[3])
    await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E(END + "('Chat GPT')"); chk("its closed piece - an empty Matrix end at once, the 1 px line before it", t, t == {"on": 0, "line": "1px"})
    await E("capPick(%d)" % i); await pg.wait_for_timeout(300)
    await pg.get_by_role("checkbox", name="Governance: a Commitment", exact=True).click(); await pg.wait_for_timeout(300)
    await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E(END + "('Chat GPT')"); chk("G Core set by hand - on the closed piece's Matrix end", t, t and t["on"] == 1)
    t = await E("[capsOf()[%d].supplier.hand_matrix.G.core, JSON.stringify(record()).includes('hand_matrix')]" % i); chk("kept with that Supplier's licence for Chat GPT, not in the record", t, t == [True, False])
    await E("saveNow()"); await pg.wait_for_timeout(300); lid = await E("S.id")
    await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence('%s')" % lid); await pg.wait_for_timeout(900); await E("goId('map')"); await pg.wait_for_timeout(700)
    t = await E(END + "('Chat GPT')"); chk("after a reload - still there", t, t and t["on"] == 1)
    await E("capPick(%d)" % i); await pg.wait_for_timeout(300)
    f = pg.locator("#view .cmopen [data-input]"); await f.fill("https://openai.example/licence"); await f.press("Tab"); await pg.wait_for_timeout(400)
    t = await E("(()=>{const o=document.querySelector('#view .cmopen'); return [o.querySelector('.cmmx .qh').textContent, [...o.querySelectorAll('.cmmx .mk.on')].length, !!o.querySelector('.cmchg')]})()")
    chk("an address given with the switch off - the hand-set Matrix kept", t, t == ["Filled in manually.", 1, False])
    await pg.locator("#view .cmopen .cmsyncp input.sw").check(); await pg.wait_for_timeout(1200)
    t = await E("(()=>{const o=document.querySelector('#view .cmopen'); return [!!o.querySelector('.cmchg'), o.querySelector('.cmchg') ? o.querySelector('.cmchg b').textContent : null, partyMx(capsOf()[%d].supplier).matrix.G.core]})()" % i)
    chk("the switch on with a page that reads differently - the change note; the hand-set Matrix not overwritten", t, t == [True, "The Licence Page has changed.", True])
    await pg.get_by_role("button", name="Accept the new Matrix").click(); await pg.wait_for_timeout(400)
    t = await E("[partyMx(capsOf()[%d].supplier).matrix.G.core, partyMx(capsOf()[%d].supplier).matrix.R.core, !!document.querySelector('#view .cmopen .cmchg')]" % (i, i))
    chk("Accept the new Matrix replaces it", t, t == [False, True, False])
    await pg.locator("#view .cmopen .cmsyncp input.sw").uncheck(); await pg.wait_for_timeout(300)
    f = pg.locator("#view .cmopen [data-input]"); await f.fill(""); await f.press("Tab"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cmopen .cmmx')]"); await E("capClose()"); await pg.wait_for_timeout(300); t.append(await E(END + "('Chat GPT')"))
    chk("no - the Matrix and the Matrix end go", t, t == [False, None])
    await E("capPick(%d)" % i); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    t = await E("[...document.querySelectorAll('#view .cmopen .cmmx .mk.on')].map(x=>x.closest('tr').dataset.l)"); chk("yes again, no address - the hand-set Matrix back", t, t == ["G"])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r364", "PASS" if ok else "FAIL")
asyncio.run(main())
