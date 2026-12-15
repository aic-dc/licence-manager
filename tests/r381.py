import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R381'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cdd.prd .cmsyncp:not(.one)'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: [...p.querySelectorAll('.swl, .help')].map(e=>e.textContent).join(' '), now: p.querySelector('.lk.red').textContent}})()"
PL = "The sites that are being checked can see your internet address, as on any visit."
SG = "The site that is being checked can see your internet address, as on any visit."
HELP = "Check and update all the Licence Pages each time the Licence Manager opens"
FOOT = """(()=>{const d=document.querySelector('#view .cmd'), f=d.querySelector(':scope>.cmframe'), wide=f && getComputedStyle(f).display!=='none', box=wide?f:d, b=box.getBoundingClientRect(), cs=getComputedStyle(box), dl=d.querySelector('.cmaddrow .cmdownrow').getBoundingClientRect(), ad=d.querySelector('.cmaddrow').getBoundingClientRect(), sp=d.querySelector(':scope>.cmsyncp'), side = wide ? d.querySelector('.cmaddrow').getBoundingClientRect().left - b.left - parseFloat(cs.borderLeftWidth) : parseFloat(cs.paddingLeft);
  return {gap: Math.round((b.bottom - parseFloat(cs.borderBottomWidth) - dl.bottom)*10)/10, side: Math.round(side*10)/10, sync: sp ? Math.round(Math.abs(sp.getBoundingClientRect().bottom - ad.bottom)*10)/10 : null, wide}})()"""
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
      t = await E(FOOT); chk("%d - no licence: the download link ends one side padding above the frame's inner bottom" % width, t, abs(t["gap"] - t["side"]) <= 2)
      await E("const c=capsOf(); c[1].supplier.has_own_licence=true; c[1].supplier.its_licence_page='https://anthropic.example/licence'; c[5].supplier.has_own_licence=true; c[5].supplier.its_licence_page='https://openai.example/licence'; remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E(FOOT); chk("%d - with licences: the same gap; Sync all is on Propagation, not on the map (484)" % width, t, abs(t["gap"] - t["side"]) <= 2 and t["sync"] is None)
      await E("goId('prop')"); await pg.wait_for_timeout(600)
      t = await E("[document.querySelector('#view .cdd.prd .cmsyncp:not(.one) .swl').textContent, !document.querySelector('#view .cdd.prd .cmsyncp:not(.one) .help')]"); chk("%d - the panel's line, the switch's label" % width, t, t == [HELP, True])
      t = await E("/Reads the Licence Pages each time the map opens\./.test(document.body.innerText)"); chk("%d - the old line nowhere" % width, t, t is False)
      await E("(()=>{const t=document.getElementById('toast'); t.textContent=''; t.classList.remove('on')})()")
      await pg.locator("#view .cdd.prd .cmsyncp:not(.one) input.sw").check(); await pg.wait_for_timeout(150)
      t = await E("document.getElementById('toast').textContent"); chk("%d - Sync all's switch on (Propagation, 484): the notice in the new words" % width, t, t == PL)
      await pg.wait_for_timeout(1000)
      await E("capsOf()[5].supplier.watch_page=false; delete capsOf()[5].supplier.watch_page; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("document.querySelector('#view .cdd.prd .cmsyncp:not(.one) .help').textContent"); chk("%d - some sync: the count follows" % width, t, t == "1 of 2 Licence Pages sync.")
      await E("goId('map')"); await pg.wait_for_timeout(500); await E("capPick(5)"); await pg.wait_for_timeout(400); await E("(()=>{const t=document.getElementById('toast'); t.textContent=''; t.classList.remove('on')})()")
      await pg.locator("#view .cmopen .cmsyncp input.sw").check(); await pg.wait_for_timeout(150)
      t = await E("document.getElementById('toast').textContent"); chk("%d - a card's switch on: the notice, singular" % width, t, t == SG)
      await pg.wait_for_timeout(1000)
      t = await E("/you read see|Its site sees/.test(document.documentElement.outerHTML + document.body.innerText)"); chk("%d - no old words anywhere" % width, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r381", "PASS" if ok else "FAIL")
asyncio.run(main())
