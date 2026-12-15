import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R395'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
import os
SHOT = os.environ.get("SHOT395")
MOCK = {"delay": {}, "fail": set()}
REC = """(()=>{const a=window._rec=[]; const t0=performance.now(); const f=()=>{ if (window._rec!==a) return;const lp=g=>{const l=g.querySelector('.laid'); if(!l||+l.getAttribute('opacity')<=.01) return []; const q=parseFloat(l.getAttribute('stroke-dasharray'))||0, o=[]; for(let d=0; d<=q+.01; d+=6){const p=l.getPointAtLength(Math.min(d,q)); o.push([p.x,p.y,l.getAttribute('stroke')])} return o}; const lps=s=>[...document.querySelectorAll(s)].flatMap(lp); const t=performance.now()-t0, m=document.querySelector('#view .cmd .cmcap[data-cap="1"] .nmx .matrix'), o=document.querySelector('#view .cmopen .nmx.big .matrix'), oc=o?getComputedStyle(o):null;
  a.push({t, map: m?getComputedStyle(m).borderTopColor:null, card: oc?oc.borderTopColor:null, vis: oc?(oc.visibility+','+oc.opacity+','+oc.display):null, d1: lps('svg.syncdots g.comet[data-to="1"]').length, g1: lps('svg.syncdots g.comet[data-to="1"]').filter(p=>p[2]==='#9AA7B4').length, cd: lps('#view svg.cardfx g.comet').length, cg: lps('#view svg.cardfx g.comet').filter(p=>p[2]==='#9AA7B4').length});
  if (t<7000) requestAnimationFrame(f)}; f(); return 0})()"""
red = lambda c: bool(c) and c.startswith("rgb(") and (lambda v: v[0] > 120 and v[1] < 90)([int(float(x)) for x in c[4:-1].split(",")[:3]])
first = lambda rec, k: next((r["t"] for r in rec if red(r[k])), None)
LINE = "(()=>{const p=document.querySelector('#view .cmopen .cmmx .qh'); return p ? [p.textContent, getComputedStyle(p).color] : null})()"
CARDDOTS = """(()=>{const o=document.querySelector('#view .cmopen .nmx.big .matrix').getBoundingClientRect(), v=document.querySelector('#view svg.cardfx'); if(!v) return null; const b=v.getBoundingClientRect(); const lp=g=>{const l=g.querySelector('.laid'); if(!l||+l.getAttribute('opacity')<=.01) return []; const q=parseFloat(l.getAttribute('stroke-dasharray'))||0, o=[]; for(let d=0; d<=q+.01; d+=6){const p=l.getPointAtLength(Math.min(d,q)); o.push([p.x,p.y,l.getAttribute('stroke')])} return o}; return {f:[o.left,o.top,o.right,o.bottom], d:[...v.querySelectorAll('g.comet')].flatMap(lp).map(([x,y])=>[x+b.left, y+b.top, 'run'])}})()"""
HIT = """(()=>{const v=document.querySelector('#view svg.cardfx'); if(!v) return []; const b=v.getBoundingClientRect(), bad=[], lic=document.querySelector('#view .cmopen .cmlic');
  const rects=[]; const w=document.createTreeWalker(lic, NodeFilter.SHOW_TEXT); let t; while((t=w.nextNode())){ if(!t.nodeValue.trim()) continue; const r=document.createRange(); r.selectNodeContents(t); [...r.getClientRects()].forEach(x=>rects.push([x, t.nodeValue.trim().slice(0,20)])); }
  lic.querySelectorAll('input, select, textarea, button, .sw').forEach(e=>rects.push([e.getBoundingClientRect(), e.tagName]));
  const lp=g=>{const l=g.querySelector('.laid'); if(!l||+l.getAttribute('opacity')<=.01) return []; const q=parseFloat(l.getAttribute('stroke-dasharray'))||0, o=[]; for(let d=0; d<=q+.01; d+=6){const p=l.getPointAtLength(Math.min(d,q)); o.push([p.x,p.y,l.getAttribute('stroke')])} return o}; const fb=lic.querySelector('.nmx.big .matrix').getBoundingClientRect(); [...v.querySelectorAll('g.comet')].flatMap(lp).forEach(([cx,cy])=>{const x=cx+b.left, y=cy+b.top; if (x>=fb.left-3 && x<=fb.right+3 && y>=fb.top-3 && y<=fb.bottom+3) return; rects.forEach(([r,n])=>{ if (r.width && x>r.left-1 && x<r.right+1 && y>r.top-1 && y<r.bottom+1) bad.push(n); }); }); return [...new Set(bad)]})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; HITS = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    async def page(width, rm=False):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce" if rm else "no-preference"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      def mk(host):
        async def served(r, *a):
          HITS.append(host); await asyncio.sleep(MOCK["delay"].get(host, 0))
          if host in MOCK["fail"]: await r.fulfill(status=500, body="no", headers={"Access-Control-Allow-Origin": "*"}); return
          await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
        return served
      for host in ("anthropic.example", "openai.example"): await pg.route("https://%s/**" % host, mk(host))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700)
      await pg.evaluate("const c=capsOf(); [0,1].forEach(i=>{c[i].supplier.has_own_licence=true; c[i].supplier.its_licence_page='https://anthropic.example/licence'}); c[5].supplier.has_own_licence=true; c[5].supplier.its_licence_page='https://openai.example/licence'; remember(); draw()"); await pg.wait_for_timeout(500)
      return pg
    async def sync(pg, ms, where="#view .cmd>.cmsyncp"):
      await pg.evaluate(REC); await pg.locator(where + " .lk.red").click(); await pg.wait_for_timeout(ms); return await pg.evaluate("window._rec")
    # the map
    pg = await page(1440); E = pg.evaluate
    MOCK["delay"] = {"anthropic.example": .3, "openai.example": .3}; HITS.clear()
    rec = await sync(pg, 3600); r0 = first(rec, "map"); dl = max([r["t"] for r in rec if r["d1"] > 0] or [0])
    chk("the map, reading after 0.3 s - Sun Box's frame turns red only once its comet has closed it (1.75 s from the start), not before", [r0, round(dl)], r0 is not None and 1650 <= r0 <= 2200)
    chk("its line shown up to then and fading after", [r["d1"] for r in rec if abs(r["t"] - 1500) < 40][:1] + [r["d1"] for r in rec if r["t"] > 2300][:1], [r["d1"] for r in rec if abs(r["t"] - 1500) < 40][0] > 0 and [r["d1"] for r in rec if r["t"] > 2300][0] == 0)
    chk("and back to its own colour after about a second", rec[-1]["map"], rec[-1]["map"] == "rgb(24, 24, 22)")
    if SHOT:
      pass
    MOCK["delay"] = {"anthropic.example": 3, "openai.example": .3}
    rec = await sync(pg, 5000); r0 = first(rec, "map"); held = [r["d1"] for r in rec if 2000 <= r["t"] <= 2900]
    chk("reading after 3 s - the laid line stays until it lands, and the red begins then, not before", [r0, min(held or [0])], r0 is not None and 2950 <= r0 <= 3450 and held and min(held) > 0)
    MOCK["delay"] = {"anthropic.example": .3, "openai.example": .3}
    rec = await sync(pg, 3000); r0 = first(rec, "map"); chk("an unchanged reading still turns the frame red", r0, r0 is not None)
    MOCK["fail"] = {"anthropic.example"}
    rec = await sync(pg, 3000); r0 = first(rec, "map"); g = max(r["g1"] for r in rec)
    chk("a failed reading - no red; its line turns grey and fades", [r0, g, rec[-1]["d1"]], r0 is None and g > 0 and rec[-1]["d1"] == 0)
    MOCK["fail"] = set()
    # the open card
    await E("capsOf()[1].supplier.watch_page=true; remember(); capPick(1)"); await pg.wait_for_timeout(800)
    await E("document.querySelector('#view .cmopen .cmsyncp.one').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
    MOCK["delay"] = {"anthropic.example": 2, "openai.example": .3}
    await E(REC); await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(1150)
    D = await E(CARDDOTS); fl, ft, fr, fb = D["f"]; ds = D["d"]; run = [d for d in ds if "run" in d[2]]; hd = [d for d in ds if "head" in d[2]]
    nc = await E("document.querySelectorAll('#view svg.cardfx g.comet').length")
    sd = [any(abs(d[1] - ft) <= 2.5 for d in ds), any(abs(d[0] - fr) <= 2.5 for d in ds), any(abs(d[1] - fb) <= 2.5 for d in ds), any(abs(d[0] - fl) <= 2.5 and d[1] > ft + 6 for d in ds)]
    chk("the open card, 1.15 s - one comet, its line laid to the Matrix frame and round all four sides", [nc, len(run), sd], nc == 1 and run and all(sd))
    on = [d for d in ds if fl + 3 < d[0] < fr - 3 and ft + 3 < d[1] < fb - 3]
    chk("nothing inside the frame", on, not on)
    t = await E(HIT); chk("no line over text or a field", t, t == [])
    await pg.wait_for_timeout(1900); rec = await E("window._rec"); r0 = first(rec, "card")
    chk("the frame turns red when the reading lands (2 s), not when the comet closes it", r0, r0 is not None and 1950 <= r0 <= 2600)
    vis = sorted({r["vis"] for r in rec if r["vis"]}); tr = [r["card"] for r in rec if r["card"] in ("transparent", "rgba(0, 0, 0, 0)")]
    chk("the frame visible throughout", [vis, len(tr)], vis == ["visible,1,block"] or all(v.startswith("visible,1,") for v in vis) and not tr)
    t = await E(LINE); chk("the read line: Synced with the Licence Page today at hh:mm., in red", t, t and t[0].startswith("Synced with the Licence Page today at ") and t[0].endswith(".") and len(t[0]) == len("Synced with the Licence Page today at 00:00.") and t[1] == "rgb(211, 25, 10)")
    if SHOT: await pg.locator("#view .cmopen .cmlic").screenshot(path=SHOT + "/395 - built, synced, 1440.png")
    MOCK["fail"] = {"anthropic.example"}; MOCK["delay"] = {"anthropic.example": .3}
    rec = await sync(pg, 2500, "#view .cmopen .cmsyncp.one"); r0 = first(rec, "card")
    chk("a failed reading in the card - no red frame, its line grey", [r0, max(r["cg"] for r in rec)], r0 is None and max(r["cg"] for r in rec) > 0)
    t = await E(LINE); chk("the failure line, in red", t, t == ["The Licence Page could not be read; keep it up to date manually until it can be.", "rgb(211, 25, 10)"])
    if SHOT: await pg.locator("#view .cmopen .cmlic").screenshot(path=SHOT + "/395 - built, failed, 1440.png")
    MOCK["fail"] = set()
    await E("delete capsOf()[1].supplier.watch_page; remember(); draw()"); await pg.wait_for_timeout(400)
    t = await E(LINE); chk("switched off: Filled in manually., grey", t, t and t[0] == "Filled in manually." and t[1] != "rgb(211, 25, 10)")
    t = await E("document.querySelector('#view .cmopen .nmx.big .matrix').getAttribute('aria-label')"); chk("the Matrix's name", t, t == "The Licence Matrix, filled in manually")
    if SHOT: await pg.locator("#view .cmopen .cmlic").screenshot(path=SHOT + "/395 - built, off, 1440.png")
    # the labels
    t = await E("[...document.querySelectorAll('#view .cmsyncp .swrow')].map(r=>[r.closest('.one')?'card':'map', r.textContent])")
    chk("the two switch rows", t, sorted(t) == sorted([["card", "Check and update the Licence Page each time the Licence Manager opens"], ["map", "Check and update all the Licence Pages each time the Licence Manager opens"]]))
    sw = pg.get_by_role("switch", name="Check and update the Licence Page each time the Licence Manager opens", exact=True)
    t = [await sw.count(), await sw.is_checked()]; await pg.locator("#view .cmopen .swrow .swl").click(); await pg.wait_for_timeout(500)
    sw = pg.get_by_role("switch", name="Check and update the Licence Page each time the Licence Manager opens", exact=True); t += [await sw.is_checked()]
    chk("the label is the switch's name, and a click on it toggles it", t, t == [1, False, True])
    t = await pg.get_by_role("switch", name="Check and update all the Licence Pages each time the Licence Manager opens", exact=True).count(); chk("the map's switch by its label", t, t == 1)
    t = await E("/each time the map opens|each time this page opens|Set by hand|set by hand/.test(document.body.innerText)"); chk("no old wording visible", t, t is False)
    await E("capClose()"); await pg.wait_for_timeout(600)
    # read when the Licence Manager opens a licence
    await E("goId(steps()[0].id)"); await pg.wait_for_timeout(500); await E("saveNow()"); await pg.wait_for_timeout(300)
    MOCK["delay"] = {}; HITS.clear(); await E("openLicence(S.id)"); await pg.wait_for_timeout(1200)
    t = [await E("S.at"), list(HITS)]; chk("opened on the first step - its Licence Page read once", t, t[0] != "map" and t[1] == ["anthropic.example"])
    await E("goId('map')"); await pg.wait_for_timeout(1200); t = list(HITS); chk("going to the map reads nothing more", t, t == ["anthropic.example"])
    HITS.clear(); await E("openLicence(S.id)"); await pg.wait_for_timeout(1200); t = list(HITS); chk("chosen again - read once more", t, t == ["anthropic.example"])
    await pg.close()
    # 420
    pg = await page(420); E = pg.evaluate
    await E("capsOf()[1].supplier.watch_page=true; remember(); capPick(1)"); await pg.wait_for_timeout(800)
    await E("document.querySelector('#view .cmopen .cmsyncp.one').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
    if SHOT: await pg.locator("#view .cmopen .cmlic").screenshot(path=SHOT + "/395 - built, on, 420.png")
    MOCK["delay"] = {"anthropic.example": .3}; await E(REC); await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(1150)
    t = await E(HIT); chk("420 - no line over text or a field", t, t == [])
    D = await E(CARDDOTS); chk("420 - the line goes round the frame to its right edge", round(max(d[0] for d in D["d"]) - D["f"][2], 1), abs(max(d[0] for d in D["d"]) - D["f"][2]) <= 2.5)
    await pg.wait_for_timeout(1800); t = await E(LINE); chk("420 - synced, the line red", t, t and t[0].startswith("Synced with the Licence Page") and t[1] == "rgb(211, 25, 10)")
    if SHOT: await pg.locator("#view .cmopen .cmlic").screenshot(path=SHOT + "/395 - built, synced, 420.png")
    await pg.close()
    if SHOT:
      pg = await page(1440); E = pg.evaluate
      await E("window._clk=null; const _pn=performance.now.bind(performance); performance.now=()=>window._clk==null?_pn():window._clk; 0")
      await E("capsOf()[1].supplier.watch_page=true; remember(); capPick(1)"); await pg.wait_for_timeout(800)
      await E("document.querySelector('#view .cmopen .cmsyncp.one').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
      await E("(()=>{window._clk=1e6; const sp=capsOf()[1].supplier; cardFx([sp], [sp.its_licence_page]); return 0})()")
      for ms in (300, 600, 900, 1200, 1600, 2300):
        if ms == 1200: await E("CARD_FX.wAt = 1e6 + 1000; 0")
        await E("window._clk = 1e6 + %d; cardPaint(); 0" % ms); await pg.locator("#view .cmopen .cmlic").screenshot(path=SHOT + "/395 - built, card syncing at %.1f s, 1440.png" % (ms / 1000), animations="disabled")
      await E("CARD_FX=null; cardPaint(); capClose()"); await pg.wait_for_timeout(700)
      await E("(()=>{window._clk=2e6; syncFx(capsOf().map(c=>c.supplier).filter(Boolean), ['https://anthropic.example/licence','https://openai.example/licence']); return 0})()")
      for ms in (800, 1700, 2000, 2400, 3200):
        if ms == 2000: await E("Object.keys(SYNC_FX.lines).forEach(i => { SYNC_FX.wAt[i] = 2e6 + 1750 + SYNC_FX.lines[i]; }); 0")
        await E("window._clk = 2e6 + %d; syncPaint(); 0" % ms); await pg.locator("#view .cmw").screenshot(path=SHOT + "/395 - built, map syncing at %.1f s, 1440.png" % (ms / 1000), animations="disabled")
      await E("syncClear(); window._clk=null"); await pg.close()
    # reduced motion
    pg = await page(1440, True); E = pg.evaluate; MOCK["delay"] = {"anthropic.example": .5, "openai.example": .5}
    rec = await sync(pg, 2500); r0 = first(rec, "map"); chk("reduced motion - no comet; the frame red when the reading lands", [r0, max(r["d1"] for r in rec)], r0 is not None and 450 <= r0 <= 900 and max(r["d1"] for r in rec) == 0)
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r395", "PASS" if ok else "FAIL")
asyncio.run(main())
