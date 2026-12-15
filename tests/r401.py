import asyncio, json, os, re
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT401")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R401'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true; ensureP('O').upstream=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
LIC = lambda host, nm: {"name": nm, "has_own_licence": True, "its_licence_page": "https://%s/licence" % host, "watch_page": True}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": LIC("anthropic.example", "Anthropic")},
        {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": LIC("sun.example", "Sunrise")},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": {"name": "Capgemini", "related_party": True, "has_own_licence": True}},
        {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": LIC("openai.example", "OpenAI")}]
HOSTS = ("anthropic.example", "sun.example", "openai.example", "capgemini.example")
MX = lambda *ps: [{"profile": p, "upstream": False, "core": True, "downstream": False} for p in ps]
MOCK = {"fail": set(), "mx": {}}
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": MOCK["mx"].get(host, MX("R"))}}]}
CAPS_JS = """(()=>{ const out={}; document.querySelectorAll('#view .cmd .cmcap[data-cap]').forEach(b=>{ const i=b.dataset.cap, s=b.querySelector('.cmscap'), sp=b.querySelector('.cmspine'), m=sp&&sp.querySelector('.nmx'), card=b.getBoundingClientRect();
  if (!s) { out[i]={t:null}; return; } const r=s.getBoundingClientRect(), mr=m?m.getBoundingClientRect():null, cs=getComputedStyle(s), f=m?getComputedStyle(m.querySelector('.matrix')):null;
  out[i]={t:s.textContent, color:cs.color, size:cs.fontSize, centred: mr ? Math.abs((r.left+r.right)/2-(mr.left+mr.right)/2) <= 1.5 : true, under: mr ? r.top >= mr.top + mr.height - 1 : true, inside: r.left>=card.left-0.5 && r.right<=card.right+0.5 && r.top>=card.top-0.5 && r.bottom<=card.bottom+0.5, frame: f ? f.borderTopStyle + ' ' + f.borderTopColor : null}; }); return out; })()"""
PANEL = """(()=>{ const p=document.querySelector('#view .cdd.prd .cmsyncp:not(.one) .cmslast'); if(!p) return null; const cs=getComputedStyle(p); return {hair: cs.borderTopColor + ' ' + cs.borderTopWidth, hd: p.querySelector('.cmshd').textContent, hdcase: getComputedStyle(p.querySelector('.cmshd')).textTransform,
  lines: [...p.querySelectorAll('.cmsline')].map(l=>[l.className.replace('cmsline ',''), l.textContent, l.querySelector('.dot')?getComputedStyle(l.querySelector('.dot')).backgroundColor:null, getComputedStyle(l).fontSize])}; })()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 900 else str(got)[:900] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      MOCK["fail"] = set(); MOCK["mx"] = {}
      pg = await b.new_page(viewport={"width": w, "height": 1500}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      def mk(host):
        async def served(r, *a):
          if host in MOCK["fail"]: await r.fulfill(status=500, body="no", headers={"Access-Control-Allow-Origin": "*"}); return
          await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
        return served
      for host in HOSTS: await pg.route("https://%s/**" % host, mk(host))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
      await E(SETUP, CAPS); await pg.wait_for_timeout(700)
      async def sync():
        await E("goId('prop')"); await pg.wait_for_timeout(500); await pg.locator("#view .cdd.prd .cmsyncp:not(.one) .lk.red").click()
      async def panel():
        at = await E("S.at"); await E("goId('prop')"); await pg.wait_for_timeout(400); t = await E(PANEL); await E("goId(%s)" % json.dumps(at)); await pg.wait_for_timeout(400); return t
      t = await E(CAPS_JS); chk("%d - before any sync: no captions, no lines" % w, [t, await panel()], all(v["t"] is None for v in t.values()))
      await sync(); await pg.wait_for_timeout(4000); await E("goId('map')"); await pg.wait_for_timeout(400)
      MOCK["mx"]["sun.example"] = MX("R", "S"); MOCK["fail"] = {"openai.example"}
      await sync(); await pg.wait_for_timeout(4500); await E("goId('map')"); await pg.wait_for_timeout(400)
      hm = await E("hhmm(S.partyMx['https://openai.example/licence'].failed_at)")
      t = await E(CAPS_JS)
      chk("%d - the captions: nothing, changed · review, no URL, not read %s" % (w, hm), [t[k]["t"] for k in "0123"], [t[k]["t"] for k in "0123"] == [None, "changed · review", "no URL", "not read " + hm])
      chk("%d - their colours and size" % w, [[t[k]["color"], t[k]["size"]] for k in "123"], [t[k]["color"] for k in "123"] == ["rgb(138, 75, 0)", "rgb(107, 114, 128)", "rgb(211, 25, 10)"] and all(t[k]["size"] == "10.5px" for k in "123"))
      chk("%d - each centred under its Matrix, inside its card" % w, [[t[k]["centred"], t[k]["under"], t[k]["inside"]] for k in "123"], all(t[k]["centred"] and t[k]["under"] and t[k]["inside"] for k in "123"))
      chk("%d - Sun Box's frame dashed amber" % w, t["1"]["frame"], t["1"]["frame"] == "dashed rgb(201, 133, 26)")
      t = await E("[...document.querySelectorAll('#view .cmd .cmcap .k')].map(k=>k.innerText).filter(x=>/Matrix changed/i.test(x))"); chk("%d - no kind line reads Matrix changed" % w, t, t == [])
      t = await panel()
      chk("%d - the panel: a hairline, the heading with the time, three lines with their dots" % w, t, t and t["hair"] == "rgb(241, 199, 194) 1px" and t["hd"] == "Last sync, today at " + await E("hhmm(S.syncLast.at)") and t["hdcase"] == "uppercase"
          and [l[:2] for l in t["lines"]] == [["chg", "Changed, to review: Sun Box"], ["fail", "Not read: Chat GPT"], ["nourl", "No URL: Control Plane"]] and [l[2] for l in t["lines"]] == ["rgb(138, 75, 0)", "rgb(211, 25, 10)", "rgb(107, 114, 128)"] and all(l[3] == "12px" for l in t["lines"]))
      if SHOT:
        await E("document.querySelector('#view .cmd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/401 - built, after a sync, %d.png" % w, full_page=True)
      await E("saveNow()"); await pg.wait_for_timeout(400); await E("delete S.syncLast; openLicence(S.id)"); await pg.wait_for_timeout(900)
      if await E("S.at") != "map": await E("goId('map')"); await pg.wait_for_timeout(500)
      t = await panel(); chk("%d - the lines survive a reload" % w, [l[1] for l in t["lines"]] if t else t, t and [l[1] for l in t["lines"]] == ["Changed, to review: Sun Box", "Not read: Chat GPT", "No URL: Control Plane"])
      await E("goId('prop')"); await pg.wait_for_timeout(400); await pg.locator("#view .cmslast .cmsline.fail .cmsname").click(); await pg.wait_for_timeout(500)
      t = await E("[capSel, !!document.querySelector('#view .cmopen .cmsyncp.one'), (document.activeElement||{}).closest ? !!document.activeElement.closest('.cmsyncp.one') : false]"); chk("%d - a name opens its card at its sync panel" % w, t, t == [3, True, True])
      await E("capPick(1)"); await pg.wait_for_timeout(500)
      t = await E("(document.querySelector('#view .cmopen .cmohead .k')||{}).innerText"); chk("%d - the open card's head has no flag" % w, t, "changed" not in (t or "").lower())
      await pg.get_by_role("button", name="Accept the new Matrix").click(); await pg.wait_for_timeout(400); await E("capSel=null; draw()"); await pg.wait_for_timeout(300)
      t = await E(CAPS_JS); chk("%d - accepted: Sun Box's caption and dash go" % w, [t["1"]["t"], await E("getComputedStyle(document.querySelector('#view .cmd .cmcap[data-cap=\"1\"] .nmx .matrix')).borderTopStyle")], t["1"]["t"] is None)
      MOCK["fail"] = set(); await E("const s=capsOf()[2].supplier; s.its_licence_page='https://capgemini.example/licence'; s.watch_page=true; remember(); draw()"); await pg.wait_for_timeout(300)
      await sync(); await pg.wait_for_timeout(4500); await E("goId('map')"); await pg.wait_for_timeout(400)
      t = await E(CAPS_JS); u = await panel(); chk("%d - all four unchanged: no captions, Nothing changed." % w, [[v["t"] for v in t.values()], u["lines"] if u else None], all(v["t"] is None for v in t.values()) and u and [l[1] for l in u["lines"]] == ["Nothing changed."])
      if SHOT: await E("document.querySelector('#view .cmd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/401 - built, nothing changed, %d.png" % w)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r401", "PASS" if ok else "FAIL")
asyncio.run(main())
