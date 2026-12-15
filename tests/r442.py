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

# per frame: each comet's laid line and colour, each card's Matrix frame
REC = """()=>{const a=window._rec=[], t0=performance.now(); const f=()=>{ if (window._rec!==a) return; const t=performance.now()-t0, r={t, c:{}, fr:{}, loose: document.querySelectorAll('svg.syncdots circle:not(g.comet circle), svg.cardfx circle:not(g.comet circle)').length, card: null};
  document.querySelectorAll('svg.syncdots g.comet').forEach(g=>{const l=g.querySelector('.laid'); r.c[g.dataset.to]=[parseFloat(l.getAttribute('stroke-dasharray')), l.getTotalLength(), l.getAttribute('stroke'), +l.getAttribute('opacity')]});
  ['1','3','5'].forEach(i=>{const m=document.querySelector('#view .cmd .cmcap[data-cap="'+i+'"] .nmx .matrix'); if(m) r.fr[i]=getComputedStyle(m).borderTopColor});
  const v=document.querySelector('#view svg.cardfx'), o=document.querySelector('#view .cmopen .nmx.big .matrix'); if (o) r.big=getComputedStyle(o).borderTopColor;
  if (v) { const gs=v.querySelectorAll('g.comet'), l=gs[0]&&gs[0].querySelector('.laid'); r.card=[gs.length, l?parseFloat(l.getAttribute('stroke-dasharray')):0, l?l.getTotalLength():0, l?l.getAttribute('stroke'):null]; }
  a.push(r); if (t<4200) requestAnimationFrame(f)}; f(); return 0}"""
red = lambda c: bool(c) and c.startswith("rgb(") and (lambda v: v[0] > 120 and v[1] < 90)([int(float(x)) for x in c[4:-1].split(",")[:3]])
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    async def page(tag):
      ctx = await b.new_context(viewport={"width": 1440, "height": 1500}, record_video_dir=SHOT + "/_v442" + tag if SHOT else None, record_video_size={"width": 1440, "height": 1500} if SHOT else None)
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
      await E("const c=capsOf(); [[1,'anthropic'],[3,'capgemini'],[5,'openai']].forEach(([i,h])=>{c[i].supplier.has_own_licence=true; c[i].supplier.its_licence_page='https://'+h+'.example/licence'}); remember(); draw()"); await pg.wait_for_timeout(600)
      return ctx, pg, E
    ctx, pg, E = await page("all")
    await E(REC); await pg.locator("#view .cmd>.cmsyncp .lk.red").click(); await pg.wait_for_timeout(4400); rec = await E("window._rec")
    got = sorted({k for r in rec for k in r["c"]}); chk("Sync now with three Suppliers: one comet to each of their cards", got, got == ["1", "3", "5"])
    for i in ("1", "5"):
      run = [r for r in rec if i in r["c"]]; full = next((r["t"] for r in run if r["c"][i][0] >= r["c"][i][1] - .01), None); r0 = next((r["t"] for r in rec if red(r["fr"].get(i))), None)
      chk("card %s: its comet vermilion, laying its line round the Matrix's frame, which turns red only once the comet has closed it" % i, [run[0]["c"][i][2], full and round(full), r0 and round(r0)], run[0]["c"][i][2] == "#D3190A" and full and r0 and r0 >= full - 20 and all(r["c"][i][0] <= r["c"][i][1] + .01 for r in run))
      chk("card %s: then its line fades and the frame comes back" % i, [rec[-1]["c"].get(i), rec[-1]["fr"].get(i)], i not in rec[-1]["c"] and not red(rec[-1]["fr"].get(i)))
    run = [r for r in rec if "3" in r["c"]]; gr = [r for r in run if r["c"]["3"][2] == "#9AA7B4"]
    chk("the failing one: its comet turns grey and stops short, never closing the frame, its frame never red", [len(gr), gr and round(gr[0]["c"]["3"][0]), gr and round(gr[-1]["c"]["3"][0]), gr and round(gr[0]["c"]["3"][1]), [r["fr"].get("3") for r in rec if red(r["fr"].get("3"))][:1]],
        gr and len({round(r["c"]["3"][0], 1) for r in gr}) == 1 and gr[0]["c"]["3"][0] < gr[0]["c"]["3"][1] - 1 and not any(red(r["fr"].get("3")) for r in rec) and gr[-1]["c"]["3"][3] < gr[0]["c"]["3"][3] + .001)
    chk("no dot of the old kind anywhere", max(r["loose"] for r in rec), max(r["loose"] for r in rec) == 0)
    # a card's own Sync
    await pg.close(); await ctx.close(); ctx, pg, E = await page("one")
    await E("capsOf()[1].supplier.watch_page=true; remember(); capPick(1)"); await pg.wait_for_timeout(800)
    await E("document.querySelector('#view .cmopen .cmsyncp.one').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
    await E(REC); await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(3000); rec = await E("window._rec")
    run = [r for r in rec if r["card"] and r["card"][0]]; full = next((r["t"] for r in run if r["card"][1] >= r["card"][2] - .01), None); r0 = next((r["t"] for r in rec if red(r.get("big"))), None)
    chk("a card's own Sync: one vermilion comet to its big Matrix and round its frame, the frame red once it has closed it", [max(r["card"][0] for r in run), run[0]["card"][3], full and round(full), r0 and round(r0)], max(r["card"][0] for r in run) == 1 and run[0]["card"][3] == "#D3190A" and full and r0 and r0 >= full - 20)
    chk("and the comet gone, the frame its own colour again", [rec[-1]["card"], rec[-1].get("big")], not rec[-1]["card"] and not red(rec[-1].get("big")))
    chk("no dot of the old kind anywhere", max(r["loose"] for r in rec), max(r["loose"] for r in rec) == 0)
    await pg.close(); await ctx.close()
    print("errors:", errs); ok &= not errs
    print("r442", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
