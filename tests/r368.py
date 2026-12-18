import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R368'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cdd.prd .cmsyncp:not(.one)'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), j=document.querySelector('#view .prjk .nmx').getBoundingClientRect(), m=document.querySelector('#view .cdd.prd').getBoundingClientRect(); return {under: [r.top >= j.bottom - 1, r.left >= m.left - 1 && r.right <= m.right + 1], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: [...p.querySelectorAll('.swl, .help')].map(e=>e.textContent).join(' '), now: p.querySelector('.lk.red').textContent}})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; HITS = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      def mk(host):
        async def served(r, *a): HITS.append(host); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
        return served
      for host in ("anthropic.example", "openai.example"): await pg.route("https://%s/**" % host, mk(host))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); return pg
    pg = await page(1440); E = pg.evaluate
    await E("goId('prop')"); await pg.wait_for_timeout(500); t = [await E(P), await E("document.querySelectorAll('#view .cmsyncp:not(.one)').length")]; chk("no licence - no Sync all panel on Propagation", t, t == [None, 0]); await E("goId('map')"); await pg.wait_for_timeout(400)
    await E("capPick(1)"); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(200); await E("capClose()"); await pg.wait_for_timeout(400)
    t0 = await E("document.querySelectorAll('#view .cmsyncp:not(.one)').length"); await E("goId('prop')"); await pg.wait_for_timeout(600)
    t = await E(P); t and t.update(onMap=t0)
    chk("yes for Sun Box - the panel on Propagation a strip under the board (504; none on the map), the red outline, no fill, the title in that red; no address yet", t, t and t["onMap"] == 0 and all(t["under"]) and t["outline"] == "rgb(211, 25, 10)" and t["bg"] == "rgba(0, 0, 0, 0)" and t["title"] == "rgb(211, 25, 10)" and t["swOff"] and t["help"] == "Check and update all the Licence Pages each time the Licence Manager opens No Licence Page given yet.")
    await E("goId('map')"); await pg.wait_for_timeout(500)
    t = await E("[!!document.querySelector('#view .cmread'), (()=>{const d=document.querySelector('#view .cmdown').getBoundingClientRect(), a=document.querySelector('#view .stladdrow .cdadd').getBoundingClientRect(); return [Math.round(d.right-document.querySelector('#view .cmw').getBoundingClientRect().right), d.top>=a.bottom]})()]")
    chk("no line under the map; the download under the add box, its right edge at the diagram's (516)", t, t[0] is False and abs(t[1][0]) <= 1 and t[1][1])
    await E("const c=capsOf(); c[1].supplier.its_licence_page='https://anthropic.example/licence'; c[5].supplier.has_own_licence=true; c[5].supplier.its_licence_page='https://openai.example/licence'; remember(); goId('prop')"); await pg.wait_for_timeout(600)
    HITS.clear(); await pg.locator("#view .cmsyncp:not(.one) input.sw").check(); await pg.wait_for_timeout(1200)
    t = await E("[capsOf()[1].supplier.watch_page, capsOf()[5].supplier.watch_page]"); chk("the switch on - both licences sync and both pages are read", [t, sorted(set(HITS))], t == [True, True] and sorted(set(HITS)) == ["anthropic.example", "openai.example"])
    await pg.locator("#view .cmsyncp:not(.one) input.sw").uncheck(); await pg.wait_for_timeout(300)
    t = await E("[capsOf()[1].supplier.watch_page, capsOf()[5].supplier.watch_page]"); chk("off - both off", t, t == [None, None])
    await pg.locator("#view .cmsyncp:not(.one) input.sw").check(); await pg.wait_for_timeout(900)
    await E("goId('map')"); await pg.wait_for_timeout(500); await E("capPick(5)"); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen .cmsyncp input.sw").uncheck(); await pg.wait_for_timeout(200); await E("capClose(); goId('prop')"); await pg.wait_for_timeout(600)
    t = await E(P); chk("one card's switch off - the panel's off, (1 of 2 Licence Pages sync)", t, t["sw"] is False and t["help"] == "Check and update all the Licence Pages each time the Licence Manager opens 1 of 2 Licence Pages sync.")
    HITS.clear(); await pg.locator("#view .cmsyncp:not(.one)").get_by_role("button", name="Sync now").click(); await pg.wait_for_timeout(1200)
    chk("Sync now reads both", sorted(set(HITS)), sorted(set(HITS)) == ["anthropic.example", "openai.example"])
    await pg.close()
    pg = await page(420); E = pg.evaluate
    await E("capsOf()[1].supplier.has_own_licence=true; remember(); goId('prop')"); await pg.wait_for_timeout(600)
    t = await E(P); w = await E("innerWidth")
    chk("at 420 - the strip under the board, inside the page", t, t and all(t["under"]))
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r368", "PASS" if ok else "FAIL")
asyncio.run(main())
