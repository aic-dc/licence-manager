import asyncio, os, json
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R418'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Trash Sorter'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  const all=mxNorm(['R','S','O','G','A','V'].map(l=>({profile:l, core:true})));
  S.deployment.ai_capabilities=[{name:'Trash Sorter', part:'Sorts the waste', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: all, ut74:{R:false}}}];
  S.deployment.supply_agreements=[{form:'API terms', dealing:"Trash Sorter's interface to developers", carriage:'referenced', downstream:true, operators:[{name:'Lunar Logistics', has_own_licence:true, its_licence_page:'https://lunar.example/aic-dc/route'}]}];
  ensureP('R').upstream=true; _e.published_at={page:'https://flowers.example/aic-dc/'}; remember(); gateMoved(); S.at='map'; draw();}"""
WK = {"deployments": [{"page": "https://lunar.example/aic-dc/route", "record": {"matrix": [{"profile": "O", "core": True}, {"profile": "S", "core": True}]}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.route("https://lunar.example/.well-known/aic-dc", lambda r: r.fulfill(body=json.dumps(WK), content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
    await E("capPick(1)"); await pg.wait_for_timeout(700); cw = await E("Math.round(document.querySelector('#view .cmopencard').getBoundingClientRect().width)"); await E("capClose()"); await pg.wait_for_timeout(600)
    await E("async()=>{supPick(supKey({name:'OpenAI'})); await new Promise(r=>setTimeout(r,700));}")
    t = await E("(()=>{const b=document.querySelector('#view .cmsupopen'); return [b.querySelectorAll('.cm74, .cm74tile').length, /require them to hold|None of them/.test(b.innerText), Math.round(b.getBoundingClientRect().width), b.closest('.cmd').classList.contains('cm2')]})()")
    chk("OpenAI's open box: no tile, no question about its agreement, as wide as an open card (%d px)" % cw, t, t[0] == 0 and not t[1] and (t[3] or abs(t[2] - cw) <= 1))
    t = await E("[JSON.stringify(capsOf()[1].supplier.ut74), ut74Why('R'), mxGround('R','upstream'), allMissing().filter(x=>/required of Upstream/.test(x[1])).length]")
    chk("R required upstream, OpenAI holding R, its stored tile no: the cell settable, nothing counted, the tile kept", t, t == ['{"R":false}', None, None, 0])
    await E("capsOf()[1].supplier.hand_matrix=mxNorm(['S','O'].map(l=>({profile:l, core:true}))); remember(); draw()"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const w=ut74Why('R'); return w ? w.map(x=>typeof x==='string'?x:x.textContent).join('') : null})()")
    chk("OpenAI not holding R: the card names only the holding, not an agreement", t, t == "Closed by your answer under Component Map: OpenAI's Chat GPT does not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4).")
    await E("supClose(); goId('pubpage')"); await pg.wait_for_timeout(400)
    t = await E("(()=>{const h=[...document.querySelectorAll('#view .f > .help')].find(h=>h.offsetParent), lh=parseFloat(getComputedStyle(h).lineHeight); return [Math.round(h.getBoundingClientRect().height/lh), getComputedStyle(h).maxWidth]})()")
    chk("1440 - the Licence Page help on one line, the cap 100ch", t, t[0] == 1)
    await E("S.at='map'; draw()"); await pg.wait_for_timeout(500)
    t = await E("[...document.querySelectorAll('#view .cmsyncp:not(.one)')].length"); chk("the map's sync panel is there", t, t == 1)
    await pg.locator("#view .cmsyncp:not(.one) .lk.red", has_text="Sync now").click(); await pg.wait_for_timeout(3500)
    t = await E("(()=>{const m=mxOf(S.deployment.downstream_operators[0]); return !!m && m.O.core && m.S.core && !m.R.core})()"); chk("Sync now reads the named Operator's Licence Page with the Suppliers'", t, t is True)
    WK["deployments"][0]["record"]["matrix"].append({"profile": "G", "core": True})
    await pg.locator("#view .cmsyncp:not(.one) .lk.red", has_text="Sync now").click(); await pg.wait_for_timeout(3500)
    t = await E("(()=>{const o=S.deployment.downstream_operators[0], m=mxOf(o), L=document.querySelector('#view .cmsyncp:not(.one) .cmslast'); return [!!m && m.O.core && m.S.core && !m.R.core, L ? L.innerText : null, [...(L||document).querySelectorAll('.dnname')].map(b=>b.textContent)]})()")
    chk("its page changed, synced again: the panel's lines name it, linking to its box", t, t[1] and "Lunar Logistics" in t[1] and t[2] == ["Lunar Logistics"])
    await E("document.querySelector('#view .cmsyncp:not(.one) .dnname').click()"); await pg.wait_for_timeout(600)
    t = await E("[S.at, !!document.querySelector('#view .dnopen'), (document.querySelector('#view .dnopen .dnname')||{}).value, (dnClose(), (document.querySelector('#view .dnbox .cmscap')||{}).textContent||null)]")
    chk("its name opens its box in Downstream Operators; closed, the box carries its caption", t, t[0] == "dnop" and t[1] and t[2] == "Lunar Logistics" and t[3] == "changed · review")
    print("errors:", errs); ok &= not errs
    print("r418", "PASS" if ok else "FAIL")
asyncio.run(main())
