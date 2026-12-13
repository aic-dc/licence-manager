import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R382'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.bottom-document.querySelector('#view .cmaddrow').getBoundingClientRect().bottom), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: [...p.querySelectorAll('.swl, .help')].map(e=>e.textContent).join(' '), now: p.querySelector('.lk.red').textContent}})()"
import os
SHOT = os.environ.get("SHOT382")
Q = """(()=>{const o=document.querySelector('#view .cmopen'), p=o.querySelector('.cmsyncp'), u=p&&p.querySelector('.cmurl input, .cmurl textarea'), sw=p&&p.querySelector('input.sw'), pr=p&&p.getBoundingClientRect(), ur=u&&u.getBoundingClientRect(), wr=sw&&sw.getBoundingClientRect(), lab=p&&p.querySelector('.cmurl label');
  return p ? {inside: !!u && ur.left >= pr.left && ur.right <= pr.right && ur.top >= pr.top && ur.bottom <= pr.bottom, below: !!u && ur.top >= wr.bottom, label: lab ? lab.textContent.trim() : null, outside: [...o.querySelectorAll('.cmurl')].filter(x=>!p.contains(x)).length, noAddr: /No Licence Page given yet/.test(o.innerText), sw: sw.disabled, now: p.querySelector('.lk.red').disabled, fits: !!u && ur.right <= pr.right - 1 && ur.left >= pr.left + 1} : null})()"""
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
      await E("capsOf()[1].supplier.has_own_licence=true; remember(); capPick(1)"); await pg.wait_for_timeout(500)
      t = await E(Q)
      chk("%d - yes, no address: the field inside the red panel, below its switch; no line saying so; the switch and Sync now unavailable" % width, t, t and t["inside"] and t["below"] and t["label"] == "URL of the Licence Page published by Anthropic" and t["outside"] == 0 and not t["noAddr"] and t["sw"] and t["now"])
      if SHOT: await pg.locator("#view .cmopen").screenshot(path=SHOT + "/382 - built, %d.png" % width)
      chk("%d - the field fits the panel" % width, t["fits"], t["fits"])
      await pg.get_by_label("URL of the Licence Page published by Anthropic").fill("https://anthropic.example/licence"); await pg.wait_for_timeout(100)
      t = await E(Q); chk("%d - an address typed: the switch and Sync now available at once" % width, [t["sw"], t["now"]], t["sw"] is False and t["now"] is False)
      HITS.clear(); await pg.locator("#view .cmopen .cmsyncp input.sw").click(); await pg.wait_for_timeout(1200)
      t = [await E("[capsOf()[1].supplier.its_licence_page, capsOf()[1].supplier.watch_page]"), HITS[:1]]
      chk("%d - the switch clicked straight after typing: the address kept, sync on, the page read" % width, t, t[0] == ["https://anthropic.example/licence", True] and t[1] == ["anthropic.example"])
      t = await E(Q); chk("%d - after the redraw: the field still inside, holding the address" % width, [t["inside"], await E("document.querySelector('#view .cmopen .cmsyncp .cmurl input, #view .cmopen .cmsyncp .cmurl textarea').value")], t["inside"] and True)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r382", "PASS" if ok else "FAIL")
asyncio.run(main())
