import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
MX = {"R": [False, True, False], "O": [False, True, True]}
def index():
  return {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": l, "upstream": v[0], "core": v[1], "downstream": v[2]} for l, v in MX.items()]}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1300}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    async def nimbus(r):
      await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(index()))
    await pg.route("https://nimbus.example/**", nimbus)
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E = pg.evaluate; ok = True
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    await E("PRE_RELEASE=false")
    await E("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('R349',{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=[{name:'Fault predictor', part:'Flags pumps likely to fail', supplied:false},{name:'Vision model', part:'Reads site photos', supplied:true, supplier:{name:'Nimbus Cloud', has_own_licence:true, watch_page:true, its_licence_page:'https://nimbus.example/licence'}}]; remember(); gateMoved(); goId('map');}""")
    await pg.wait_for_timeout(500)
    await pg.get_by_role("button", name="Read the Suppliers' pages again").click(); await pg.wait_for_timeout(800)
    t = await E("!!S.partyMx['https://nimbus.example/licence'].read_at"); chk("the Supplier's licence page read", t, t is True)
    MX["O"] = [False, True, False]
    await pg.get_by_role("button", name="Read the Suppliers' pages again").click(); await pg.wait_for_timeout(800)
    t = await E("!!S.partyMx['https://nimbus.example/licence'].found"); chk("then changed", t, t is True)
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const b=document.querySelector('#view .cmed .cmchg .cmchgh b'); return b && b.textContent})()"); chk("the note's bold", t, t == "The Licence Page has changed.")
    t = await E("document.querySelector('#view .cmed .cmchg .cmchgh').textContent.replace(/\\d\\d:\\d\\d/,'hh:mm')"); chk("the whole line", t, t == "The Licence Page has changed. Checked today at hh:mm.")
    t = await E("[document.querySelector('#view .kicker').textContent, /its licence page/i.test(document.querySelector('#view').innerText)]"); chk("no visible its licence page on the Component Map, card open", t, t == ["Component Map", False])
    await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E("/its licence page/i.test(document.querySelector('#view').innerText)"); chk("nor with the card closed", t, t is False)
    await b.close()
    print("errors:", errs); print("r349", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
