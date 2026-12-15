import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R373'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
PL = "The sites that are being checked can see your internet address, as on any visit."
SG = "The site that is being checked can see your internet address, as on any visit."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; HITS = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    def mk(host):
      async def served(r, *a): HITS.append(host); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
      return served
    for host in ("anthropic.example", "openai.example"): await pg.route("https://%s/**" % host, mk(host))

    await pg.route("https://pinecone.example/**", mk("pinecone.example"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
    await E("const c=capsOf(); c[1].supplier.has_own_licence=true; c[1].supplier.its_licence_page='https://anthropic.example/licence'; c[5].supplier.has_own_licence=true; c[5].supplier.its_licence_page='https://openai.example/licence'; remember(); draw()"); await pg.wait_for_timeout(400)
    CLR = "(()=>{const t=document.getElementById('toast'); t.textContent=''; t.classList.remove('on'); return true})()"
    TS = "(()=>{const t=document.getElementById('toast'); return [t.textContent, t.classList.contains('on')]})()"
    STAND = "/internet address/.test(document.querySelector('#view').innerText)"
    t = await E(STAND); chk("no standing line on the map", t, t is False)
    await E("goId('prop')"); await pg.wait_for_timeout(600)
    await E(CLR); await pg.locator("#view .cdd.prd .cmsyncp:not(.one) input.sw").check(); await pg.wait_for_timeout(150); t = await E(TS)
    chk("Sync all's switch on (on Propagation, 484) - the notice, plural", t, t == [PL, True])
    await pg.wait_for_timeout(1000); await E(CLR); await pg.locator("#view .cdd.prd .cmsyncp:not(.one)").get_by_role("button", name="Sync now").click(); await pg.wait_for_timeout(150); t = await E(TS)
    chk("Sync all's Sync now - plural", t, t == [PL, True])
    await pg.wait_for_timeout(1000); await E("goId('map')"); await pg.wait_for_timeout(600)
    await pg.wait_for_timeout(1000)
    await E("capPick(1)"); await pg.wait_for_timeout(400); await pg.locator("#view .cmopen .cmsyncp input.sw").uncheck(); await pg.wait_for_timeout(300)
    t = await E(STAND); chk("no standing line in the open card", t, t is False)
    await E(CLR); await pg.locator("#view .cmopen .cmsyncp input.sw").check(); await pg.wait_for_timeout(150); t = await E(TS)
    chk("a card's switch on - the notice, singular", t, t == [SG, True])
    await pg.wait_for_timeout(1000); await E(CLR); await pg.locator("#view .cmopen .cmsyncp").get_by_role("button", name="Sync now").click(); await pg.wait_for_timeout(150); t = await E(TS)
    chk("a card's Sync now - singular", t, t == [SG, True])
    await pg.wait_for_timeout(1000); await E("capClose()"); await pg.wait_for_timeout(400)
    await E(CLR); HITS.clear(); await E("async()=>{await saveNow(); await openLicence(S.id);}"); await pg.wait_for_timeout(1200); t = await E(TS)
    chk("the licence opened again with sync on - the pages read, no notice", [t, sorted(set(HITS))], t[1] is False and t[0] == "" and len(HITS) > 0)
    await E("""(()=>{const csv=SH_COLS.join(',')+'\\n'+['Vector Store','','Upstream Supplier\\'s','Pinecone','no','yes','https://pinecone.example/l'].join(',')+'\\n'; shDrop(new File([csv],'more.csv',{type:'text/csv'}))})()"""); await pg.wait_for_timeout(800)
    t = await E("[!!document.querySelector('#view .cmsheet'), /internet address/.test((document.querySelector('#view .cmsheet')||{}).innerText||'')]"); chk("the preview, no standing line", t, t == [True, False])
    await pg.locator("#view .cmsheet input.sw").check(); await E(CLR); await pg.locator("#view .cmsheet .cmshok").click(); await pg.wait_for_timeout(150); t = await E(TS)
    chk("an import confirmed with the switch on - the notice", t, t[1] is True and t[0] in (PL, SG))
    await pg.wait_for_timeout(800); await pg.close()
    print("errors:", errs); ok &= not errs
    print("r373", "PASS" if ok else "FAIL")
asyncio.run(main())
