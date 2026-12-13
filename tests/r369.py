import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R369'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: [...p.querySelectorAll('.swl, .help')].map(e=>e.textContent).join(' '), now: p.querySelector('.lk.red').textContent}})()"
import os
SHOT = os.environ.get("SHOT369")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; HITS = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for width in (1440, 420):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      def mk(host):
        async def served(r, *a): HITS.append(host); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
        return served
      for host in ("anthropic.example", "openai.example"): await pg.route("https://%s/**" % host, mk(host))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      await E("capsOf()[1].supplier.has_own_licence=true; remember(); capPick(1)"); await pg.wait_for_timeout(400)
      Q = "(()=>{const o=document.querySelector('#view .cmopen'), p=o.querySelector('.cmsyncp'), u=o.querySelector('.cmurl input[data-input]'), m=o.querySelector('.cmmx'); return p ? {t: p.querySelector('.t').textContent, ttr: getComputedStyle(p.querySelector('.t')).textTransform, col: getComputedStyle(p).borderTopColor, help: [...p.querySelectorAll('.swl, .help')].map(e=>e.textContent).join(' '), sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, nowOff: p.querySelector('.lk.red').disabled, below: p.contains(u), above: !m || p.getBoundingClientRect().bottom <= m.getBoundingClientRect().top + 1, old: [!!o.querySelector('.cmsync'), !!o.querySelector('.cmsite'), /Import and sync|as on any visit/.test(o.innerText)]} : null})()"
      t = await E(Q)
      chk("%d - yes, no address - the red panel holding the address, its switch and Sync now off" % width, t, t and t["t"] == "Sync this AIC-DC licence" and t["ttr"] == "uppercase" and t["col"] == "rgb(211, 25, 10)" and t["help"] == "Check and update the Licence Page each time the Licence Manager opens" and t["swOff"] and t["nowOff"] and t["below"] and t["old"] == [False, False, False])
      await pg.get_by_label("URL of the Licence Page published by").fill("https://anthropic.example/licence"); await pg.get_by_label("URL of the Licence Page published by").press("Tab"); await pg.wait_for_timeout(500)
      HITS.clear(); await pg.get_by_role("switch", name="Check and update the Licence Page each time the Licence Manager opens").check(); await pg.wait_for_timeout(1200)
      t = await E(Q)
      chk("%d - the address, switched on - read, the panel holding it above the Matrix's heading, its line" % width, [t, HITS[:1]], t and t["sw"] and t["help"] == "Check and update the Licence Page each time the Licence Manager opens" and t["below"] and t["above"] and HITS == ["anthropic.example"])
      HITS.clear(); await pg.locator("#view .cmopen .cmsyncp").get_by_role("button", name="Sync now").click(); await pg.wait_for_timeout(1000)
      chk("%d - Sync now reads the page" % width, HITS, HITS == ["anthropic.example"])
      if SHOT:
        await pg.locator("#view .cmopen").screenshot(path=SHOT + "/369 - built, %d.png" % width)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r369", "PASS" if ok else "FAIL")
asyncio.run(main())
