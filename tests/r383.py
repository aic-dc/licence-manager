import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R383'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
import os
SHOT = os.environ.get("SHOT383")
ST = """(()=>{const v=document.querySelector('#view .cmd>svg.cmlinks'); const sup=k=>[...v.querySelectorAll('path.ln[data-sup="'+k+'"]')].map(e=>getComputedStyle(e).visibility); const on=i=>{const l=v.querySelector('g.syncfx path.br.on[data-to="'+i+'"]'); return {dots: v.querySelectorAll('g.syncfx circle[data-to="'+i+'"]').length, line: l && getComputedStyle(l).display!=='none' ? getComputedStyle(l).stroke : null, hd: [...v.querySelectorAll('path.hd[data-to="'+i+'"]:not(.on)')].map(e=>getComputedStyle(e).visibility)}};
  return {a: sup('anthropic'), o: sup('openai'), c: sup('capgemini'), cD: v.querySelectorAll('g.syncfx [data-to="2"],g.syncfx [data-to="3"]').length, i1: on(1), i5: on(5), any: !!v.querySelector('g.syncfx')}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; HITS = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for width, rm in ((1440, False), (420, False), (1440, True)):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce" if rm else "no-preference"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      def mk(host):
        async def served(r, *a): HITS.append(host); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
        return served
      for host in ("anthropic.example", "openai.example"): await pg.route("https://%s/**" % host, mk(host))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      await E("const c=capsOf(); c[1].supplier.has_own_licence=true; c[1].supplier.its_licence_page='https://anthropic.example/licence'; c[5].supplier.has_own_licence=true; c[5].supplier.its_licence_page='https://openai.example/licence'; remember(); draw()"); await pg.wait_for_timeout(500)
      W = "%d%s" % (width, " reduced" if rm else "")
      t0 = await E(ST); chk(W + " - still: no motion", t0, not t0["any"])
      HITS.clear(); await pg.locator("#view .cmd>.cmsyncp .lk.red").click()
      if rm:
        await pg.wait_for_timeout(250); t = await E(ST)
        chk(W + " - no dots; both lines red at once", t, t["i1"]["dots"] == 0 and t["i5"]["dots"] == 0 and t["i1"]["line"] == "rgb(211, 25, 10)" and t["i5"]["line"] == "rgb(211, 25, 10)")
        await pg.wait_for_timeout(700); t = await E(ST); chk(W + " - back after 0.6 s", t, not t["any"] and t["a"] == ["visible"] and t["o"] == ["visible"])
        await pg.close(); continue
      await pg.wait_for_timeout(450); t = await E(ST)
      chk(W + " - 0.45 s: dots on Sun Box's line and on Chat GPT's, the top one ahead; those lines and heads hidden; Capgemini's untouched", t, t["i1"]["dots"] > 0 and t["i5"]["dots"] > 0 and t["i1"]["dots"] > t["i5"]["dots"] and t["i1"]["line"] is None and t["a"] == ["hidden"] and t["o"] == ["hidden"] and t["i1"]["hd"] == ["hidden"] and t["i5"]["hd"] == ["hidden"] and t["c"] == ["visible"] and t["cD"] == 0)
      t = await E("[...document.querySelectorAll('#view .cmd>svg.cmlinks g.syncgrey path.br')].map(e=>e.dataset.to)"); chk(W + " - Moon Box's branch kept grey while Anthropic's line gives way", t, t == ["0"])
      if width == 420:
        t = await E("(()=>{const s=document.querySelector('#view .cmsup[data-sup=\"anthropic\"]').getBoundingClientRect(), o=document.querySelector('#view .cmd>svg.cmlinks').getBoundingClientRect(), xs=[...document.querySelectorAll('#view g.syncfx circle[data-to=\"1\"]')].map(c=>+c.getAttribute('cx')); return [Math.round(s.left-o.left+12), Math.min(...xs)]})()")
        chk(W + " - the dots follow the side line", t, abs(t[0] - t[1]) <= 1)
      await pg.wait_for_timeout(700); t = await E(ST)
      chk(W + " - 1.15 s: both arrived, the lines back in red", t, t["i1"]["line"] == "rgb(211, 25, 10)" and t["i5"]["line"] == "rgb(211, 25, 10)" and t["c"] == ["visible"])
      await pg.wait_for_timeout(1400); t = await E(ST)
      chk(W + " - 2.55 s: grey again, no dots, the lines as before", t, not t["any"] and t["a"] == ["visible"] and t["o"] == ["visible"] and t["c"] == ["visible"])
      chk(W + " - both pages read", sorted(set(HITS)), sorted(set(HITS)) == ["anthropic.example", "openai.example"])
      if SHOT and width == 1440:
        for ms in (0, 300, 600, 900, 1300, 2000):
          await E("draw()"); await pg.wait_for_timeout(300)
          await E("(()=>{syncFx(capsOf().map(c=>c.supplier).filter(Boolean), ['https://anthropic.example/licence','https://openai.example/licence']); SYNC_FX.t0 -= %d; SYNC_FX.arrive -= %d; SYNC_FX.end -= %d; syncPaint()})()" % (ms, ms, ms))
          await E("(()=>{const F=SYNC_FX; F.end += 1e6; window._f=F; })()"); await pg.wait_for_timeout(30)
          await E("(()=>{const F=window._f; F.t0 = performance.now() - %d; syncPaint()})()" % ms)
          await pg.locator("#view .cmd").screenshot(path=SHOT + "/383 - built, syncing at %s s.png" % ("%g" % (ms / 1000)), animations="disabled")
          await E("SYNC_FX=null; syncPaint()")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r383", "PASS" if ok else "FAIL")
asyncio.run(main())
