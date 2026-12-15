import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R394'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
import os
SHOT = os.environ.get("SHOT394")
CLOCK = "window._clk=null; const _pn=performance.now.bind(performance); performance.now=()=>window._clk==null?_pn():window._clk; 0"
AT = lambda ms: "(()=>{window._clk=window._t0+%d; syncPaint(); return 0})()" % ms
DOTS = """(()=>{const lp=g=>{const l=g.querySelector('.laid'); if(!l||+l.getAttribute('opacity')<=.01) return []; const q=parseFloat(l.getAttribute('stroke-dasharray'))||0, o=[]; for(let d=0; d<=q+.01; d+=6){const p=l.getPointAtLength(Math.min(d,q)); o.push([p.x,p.y,l.getAttribute('stroke')])} return o}; const cs=[]; document.querySelectorAll('svg.syncdots g.comet').forEach(g=>lp(g).forEach(([x,y])=>cs.push([x, y, g.dataset.to]))); return cs})()"""
NC = "document.querySelectorAll('svg.syncdots g.comet').length"
GEO = """(()=>{const sx=scrollX, sy=scrollY, R=e=>{const r=e.getBoundingClientRect(); return [r.left+sx, r.top+sy, r.right+sx, r.bottom+sy]}, P=document.querySelector('#view .cmd>.cmsyncp'), F=document.querySelector('#view .cmd>.cmframe'), cards={}; document.querySelectorAll('#view .cmd .cmcap[data-cap]').forEach(c=>cards[c.dataset.cap]=R(c)); return {P:R(P), F:R(F), cards}})()"""
LINES = """(()=>{const v=document.querySelector('#view .cmd>svg.cmlinks'), o=v.getBoundingClientRect(), pts=[]; v.querySelectorAll('path.ln').forEach(p=>{const L=p.getTotalLength(); for(let d=0; d<=L; d+=3){const q=p.getPointAtLength(d); pts.push([q.x+o.left+scrollX, q.y+o.top+scrollY])}}); return {pts, look:[...v.querySelectorAll('path.ln, path.hd')].map(p=>{const c=getComputedStyle(p); return c.stroke+'|'+c.fill+'|'+c.visibility+'|'+c.display+'|'+c.opacity})}})()"""
FR = """(()=>[1,5].map(i=>{const m=document.querySelector('#view .cmd .cmcap[data-cap="'+i+'"] .nmx .matrix'); return m?getComputedStyle(m).borderTopColor:null}))()"""
def sides(dots, r, tag):
  on = [d for d in dots if d[2] == tag]; near = lambda a, b: abs(a - b) <= 2.5
  return [any(near(d[1], r[1]) and r[0] - 2 <= d[0] <= r[2] + 2 for d in on), any(near(d[0], r[2]) and r[1] - 2 <= d[1] <= r[3] + 2 for d in on), any(near(d[1], r[3]) and r[0] - 2 <= d[0] <= r[2] + 2 for d in on), any(near(d[0], r[0]) and r[1] - 2 <= d[1] <= r[3] + 2 for d in on)]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; HITS = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 400 else str(got)[:400] + "…"); ok &= bool(cond)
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
      f0 = await E(FR); L0 = await E(LINES)
      HITS.clear(); await pg.locator("#view .cmd>.cmsyncp .lk.red").click()
      if rm:
        await pg.wait_for_timeout(200); t = [await E(NC), await E(FR)]
        rd = lambda c: (lambda v: v[0] > 120 and v[1] < 90)([int(x) for x in c[4:-1].split(",")[:3]])
        chk(W + " - no comet; the two Matrix frames red as the readings are written", t, t[0] == 0 and all(rd(c) for c in t[1]))
        await pg.wait_for_timeout(1300); t = [await E(NC), await E(FR)]
        chk(W + " - back after about a second", t, t[0] == 0 and t[1] == f0); await pg.close(); continue
      await pg.wait_for_timeout(400); t = await E(NC); chk(W + " - a real Sync now: a comet under way to each card", t, t == 2)
      await pg.wait_for_timeout(3200); t = [await E("document.querySelectorAll('svg.syncdots').length"), await E(FR)]
      chk(W + " - and by 3.6 s gone, the frames their own colour", t, t == [0, f0])
      chk(W + " - both pages read", sorted(set(HITS)), sorted(set(HITS)) == ["anthropic.example", "openai.example"])
      # stepped
      await E(CLOCK); await E("draw()"); await pg.wait_for_timeout(300)
      await E("(()=>{window._clk=1e6; window._t0=1e6; syncFx(capsOf().map(c=>c.supplier).filter(Boolean), ['https://anthropic.example/licence','https://openai.example/licence']); Object.keys(SYNC_FX.lines).forEach(i => { SYNC_FX.wAt[i] = window._t0 + 1600 + SYNC_FX.lines[i]; }); return 0})()")
      G = await E(GEO); P, Fr, C = G["P"], G["F"], G["cards"]
      looks = []
      for ms in (100, 400, 800, 1200, 1700, 1750, 2000, 2200, 2400, 3400):
        if ms == 3400 and SHOT and width == 1440:
          os.makedirs(SHOT + "/_gif394", exist_ok=True)
          for n, g in enumerate(range(0, 2800, 100)):
            await E(AT(g)); await pg.locator("#view .cmw").screenshot(path=SHOT + "/_gif394/%03d.png" % n, animations="disabled", scale="css")
        await E(AT(ms)); d = await E(DOTS); looks.append((await E(LINES))["look"])
        if ms == 100 and width == 420:
          lane = (Fr[0] + C["1"][0]) / 2
          chk(W + " - 0.1 s: the line leaves the red panel's top edge, up the frame's left margin", [round(P[1]), sorted({round(x[1]) for x in d})[-1], round(lane), sorted({round(x[0]) for x in d})], d and abs(max(x[1] for x in d) - P[1]) <= 3 and all(abs(x[0] - lane) <= 2 for x in d))
        if ms == 400:
          lane = (Fr[0] + C["1"][0]) / 2; L = (await E(LINES))["pts"]
          first = [x for x in d if (width == 1440 and P[2] - 1 <= x[0] <= lane + 1) or (width == 420 and abs(x[0] - lane) <= 2)]
          oncon = [x for x in d if any(abs(x[0] - q[0]) <= 1.5 and abs(x[1] - q[1]) <= 1.5 for q in L)]
          along = [1 for a in oncon for b2 in oncon if a is not b2 and abs(a[0] - b2[0]) + abs(a[1] - b2[1]) <= 8]
          chk(W + " - 0.4 s: the line between the panel's edge and the lane, none of it running along a connector (a crossing is one point)", [len(d), len(first), len(oncon), len(along)], d and first and not along)
          if width == 1440: chk(W + " - the line starts at the panel's right edge, level with its title", [round(P[2]), round(min(x[0] for x in d)), round(P[1]), round(min(x[1] for x in d if x[0] < lane - 2))], abs(min(x[0] for x in d) - P[2]) <= 1.5 and P[1] + 6 <= min(x[1] for x in d if x[0] < lane - 2) <= P[1] + 30)
        if ms == 1750:
          chk(W + " - 1.75 s: the line laid along all four sides of Sun Box and Chat GPT, none on any other card", [sides(d, C["1"], "1"), sides(d, C["5"], "5"), sorted({x[2] for x in d})],
              all(sides(d, C["1"], "1")) and all(sides(d, C["5"], "5")) and not [x for x in d if any(k not in ("1", "5") and r[0] + 3 < x[0] < r[2] - 3 and r[1] + 3 < x[1] < r[3] - 3 for k, r in C.items())])
        if ms == 2200:
          f = await E(FR); chk(W + " - 2.2 s: nothing left on Sun Box's loop; its Matrix frame red", [len([x for x in d if x[2] == "1"]), f[0]], not [x for x in d if x[2] == "1"] and f[0] == "rgb(211, 25, 10)")
        if ms == 3400:
          f = await E(FR); chk(W + " - 3.4 s: no line; both frames their own colour", [len(d), f, f0], not d and f == f0)
        if SHOT and width == 1440 and ms in (400, 800, 1200, 1700, 2000, 2400):
          await pg.locator("#view .cmw").screenshot(path=SHOT + "/394 - built, syncing at %.1f s.png" % (ms / 1000), animations="disabled")
      chk(W + " - no connector's colour or visibility changed at any time", len(set(map(tuple, looks + [L0["look"]]))), len(set(map(tuple, looks + [L0["look"]]))) == 1)
      await E("syncClear(); window._clk=null"); await pg.close()
    print("errors:", errs); ok &= not errs
    print("r394", "PASS" if ok else "FAIL")
asyncio.run(main())
