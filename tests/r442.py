import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT442")
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R442'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]

# what differs between the diagram steps that sync: where the parties are, how one is opened
STEPS = {
  "map": {"keys": ["c1", "c3", "c5"], "fail": "c3", "setup": "const c=capsOf(); [[1,'anthropic'],[3,'capgemini'],[5,'openai']].forEach(([i,h])=>{c[i].supplier.has_own_licence=true; c[i].supplier.its_licence_page='https://'+h+'.example/licence'}); remember(); draw()",
          "fr": "#view .prbox[data-pr=\"%s\"] .nmx .matrix", "big": "#view .cmopen .nmx.big .matrix", "all": "#view .cdd.prd .cmsyncp:not(.one) .lk.red", "one": "#view .cmopen .cmsyncp.one", "open": "capsOf()[1].supplier.watch_page=true; remember(); capPick(1)", "what": "Suppliers", "box": "card", "boxes": "cards"},
  "dnop": {"keys": ["o0", "o1", "o2"], "fail": "o1", "setup": "ensureP('R').downstream=true; cdAgs().push({kind:'Licence agreement', form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}); S.deployment.downstream_operators=[['Anthropic','anthropic'],['Capgemini','capgemini'],['OpenAI','openai']].map(([n,h])=>({name:n, has_own_licence:true, its_licence_page:'https://'+h+'.example/licence', deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-01'}]})); remember(); goId('dnop')",
          "fr": "#view .prbox[data-pr=\"%s\"] .nmx .matrix", "big": "#view .dnopen .nmx.big .matrix", "all": "#view .cdd.prd .cmsyncp:not(.one) .lk.red", "one": "#view .dnopen .cmsyncp.one", "open": "dnList()[0].watch_page=true; remember(); dnPick(0)", "what": "Operators", "box": "box", "boxes": "boxes"}}

# per frame: each comet's laid line and colour, each card's Matrix frame
REC = """(T)=>{const a=window._rec=[], t0=performance.now(); const f=()=>{ if (window._rec!==a) return; const t=performance.now()-t0, r={t, c:{}, fr:{}, loose: document.querySelectorAll('svg.syncdots circle:not(g.comet circle), svg.cardfx circle:not(g.comet circle)').length, card: null};
  document.querySelectorAll('svg.syncdots g.comet').forEach(g=>{const l=g.querySelector('.laid'); r.c[g.dataset.to]=[parseFloat(l.getAttribute('stroke-dasharray')), l.getTotalLength(), l.getAttribute('stroke'), +l.getAttribute('opacity')]});
  T.keys.forEach(i=>{const m=document.querySelector(T.fr.replace('%s', i)); if(m) r.fr[i]=getComputedStyle(m).borderTopColor});
  const v=document.querySelector('#view svg.cardfx'), o=document.querySelector(T.big); if (o) r.big=getComputedStyle(o).borderTopColor;
  if (v) { const gs=v.querySelectorAll('g.comet'), l=gs[0]&&gs[0].querySelector('.laid'); r.card=[gs.length, l?parseFloat(l.getAttribute('stroke-dasharray')):0, l?l.getTotalLength():0, l?l.getAttribute('stroke'):null]; }
  a.push(r); if (t<4200) requestAnimationFrame(f)}; f(); return 0}"""
red = lambda c: bool(c) and c.startswith("rgb(") and (lambda v: v[0] > 120 and v[1] < 90)([int(float(x)) for x in c[4:-1].split(",")[:3]])
async def run(b, step, chk, errs, shot, tag):
    T = STEPS[step]; K = T["keys"]; ok_, bad = (K[0], K[2]), T["fail"]
    async def page(tag):
      ctx = await b.new_context(viewport={"width": 1440, "height": 1500}, record_video_dir=shot + "/_v" + tag + step if shot else None, record_video_size={"width": 1440, "height": 1500} if shot else None)
      pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=PAGE, content_type="text/html"))
      def mk(host, fail):
        async def served(r, *a):
          await asyncio.sleep(.3)
          if fail: await r.fulfill(status=500, body="no", headers={"Access-Control-Allow-Origin": "*"}); return
          await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(host)))
        return served
      for host, fail in (("anthropic.example", False), ("capgemini.example", True), ("openai.example", False)): await pg.route("https://%s/**" % host, mk(host, fail))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
      await E(SETUP, CAPS); await pg.wait_for_timeout(700)
      await E(T["setup"]); await pg.wait_for_timeout(600)
      return ctx, pg, E
    ctx, pg, E = await page("all")
    await E("goId('prop')"); await pg.wait_for_timeout(700)
    await E(REC, T); await pg.locator(T["all"]).click(); await pg.wait_for_timeout(4400); rec = await E("window._rec")
    got = sorted({k for r in rec for k in r["c"]}); chk("%s: Sync all, now on Propagation (484), with three %s: one comet to each of their boxes" % (step, T["what"]), got, got == sorted(K))
    for i in ok_:
      run = [r for r in rec if i in r["c"]]; full = next((r["t"] for r in run if r["c"][i][0] >= r["c"][i][1] - .01), None); r0 = next((r["t"] for r in rec if red(r["fr"].get(i))), None)
      chk(T["box"] + " %s: its comet vermilion, laying its line round the Matrix's frame, which turns red only once the comet has closed it" % i, [run[0]["c"][i][2], full and round(full), r0 and round(r0)], run[0]["c"][i][2] == "#D3190A" and full and r0 and r0 >= full - 20 and all(r["c"][i][0] <= r["c"][i][1] + .01 for r in run))
      chk(T["box"] + " %s: then its line fades and the frame comes back" % i, [rec[-1]["c"].get(i), rec[-1]["fr"].get(i)], i not in rec[-1]["c"] and not red(rec[-1]["fr"].get(i)))
    run = [r for r in rec if bad in r["c"]]; gr = [r for r in run if r["c"][bad][2] == "#9AA7B4"]
    chk("the failing one: its comet turns grey and stops short, never closing the frame, its frame never red", [len(gr), gr and round(gr[0]["c"][bad][0]), gr and round(gr[-1]["c"][bad][0]), gr and round(gr[0]["c"][bad][1]), [r["fr"].get(bad) for r in rec if red(r["fr"].get(bad))][:1]],
        gr and len({round(r["c"][bad][0], 1) for r in gr}) == 1 and gr[0]["c"][bad][0] < gr[0]["c"][bad][1] - 1 and not any(red(r["fr"].get(bad)) for r in rec) and gr[-1]["c"][bad][3] < gr[0]["c"][bad][3] + .001)
    chk("no dot of the old kind anywhere", max(r["loose"] for r in rec), max(r["loose"] for r in rec) == 0)
    # a card's own Sync
    vids = {}; await pg.close(); await ctx.close(); vids["all"] = shot and await pg.video.path(); ctx, pg, E = await page("one")
    await E("goId('%s')" % step); await pg.wait_for_timeout(600); await E(T["open"]); await pg.wait_for_timeout(800)
    await E("s => document.querySelector(s).scrollIntoView({block:'center'})", T["one"]); await pg.wait_for_timeout(300)
    await E(REC, T); await pg.locator(T["one"] + " .lk.red").click(); await pg.wait_for_timeout(3000); rec = await E("window._rec")
    run = [r for r in rec if r["card"] and r["card"][0]]; full = next((r["t"] for r in run if r["card"][1] >= r["card"][2] - .01), None); r0 = next((r["t"] for r in rec if red(r.get("big"))), None)
    fl = step == "dnop" and await E("(e => e && e.textContent)(document.querySelector('#view .dnopen .dnfound'))")
    chk("an open " + T["box"] + "'s own Sync: one vermilion comet to its big Matrix and round its frame, the frame red once it has closed it (an Operator's read gives its found line in place of the Matrix, 492)", [max(r["card"][0] for r in run), run[0]["card"][3], full and round(full), r0 and round(r0), fl], max(r["card"][0] for r in run) == 1 and run[0]["card"][3] == "#D3190A" and full and ((r0 and r0 >= full - 20) or (fl and fl.startswith("Read "))))
    chk("and the comet gone, the frame its own colour again", [rec[-1]["card"], rec[-1].get("big")], not rec[-1]["card"] and not red(rec[-1].get("big")))
    chk("no dot of the old kind anywhere", max(r["loose"] for r in rec), max(r["loose"] for r in rec) == 0)
    await pg.close(); await ctx.close(); vids["one"] = shot and await pg.video.path()
    return vids
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    await run(b, "map", chk, errs, SHOT, "442")
    print("errors:", errs); ok &= not errs
    print("r442", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
