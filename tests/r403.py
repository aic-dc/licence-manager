import asyncio, os, subprocess, tempfile
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT403")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R403'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true; remember(); gateMoved(); goId('ident');}"""
HELPS = """[...document.querySelectorAll('#view .f > .help')].filter(h=>h.offsetParent).map(h=>{const r=h.getBoundingClientRect(), f=h.closest('.f').getBoundingClientRect(), i=h.closest('.f').querySelector('input,textarea'), ir=i?i.getBoundingClientRect():f, lh=parseFloat(getComputedStyle(h).lineHeight); const p=document.createElement('span'); p.style.cssText='position:absolute;visibility:hidden;font:inherit;width:100ch'; h.appendChild(p); const ch90=p.getBoundingClientRect().width; p.remove(); return {t:h.textContent, w:Math.round(r.width), right:Math.round(r.right), fieldRight:Math.round(ir.right), col:Math.round(f.width), lines:Math.round(r.height/lh), ch90:Math.round(ch90)}})"""
STEPS = ["ident", "deployer", "caps", "recip", "rev", "pubpage"]
async def widths(b, page, w):
  pg = await b.new_page(viewport={"width": w, "height": 1300}); E = pg.evaluate
  await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=page, content_type="text/html"))
  await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(600)
  out = {}
  for st in STEPS:
    await E("goId(%r)" % st); await pg.wait_for_timeout(300); out[st] = await E(HELPS)
  return pg, out
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    pg, H = await widths(b, PAGE, 1440)
    d = H["ident"][0]
    chk("1440 - the Deliverable step: its help on one line, as wide as it needs within its field", [d["t"][:40], d["lines"], d["w"], d["right"], d["fieldRight"]], d["lines"] == 1 and d["right"] <= d["fieldRight"])
    u = H["pubpage"][0]
    chk("1440 - the Licence Page step: the help no further right than its field, as wide as 100ch allows", [u["lines"], u["w"], u["ch90"], u["right"], u["fieldRight"]], u["right"] <= u["fieldRight"] and abs(u["w"] - min(u["col"], u["ch90"])) <= 1 and u["w"] > 600)
    a = [x for x in H["caps"] if len(x["t"]) > 300][0]
    chk("1440 - a help over 90 characters (AI Capabilities, its 328-character help) wraps at 100ch", [len(a["t"]), a["w"], a["ch90"], a["lines"], a["col"]], abs(a["w"] - a["ch90"]) <= 1 and a["lines"] > 1 and a["col"] > a["ch90"])
    every = [x for st in STEPS for x in H[st]]
    chk("1440 - no help in these steps is capped at the old 64ch", sorted(set(x["w"] for x in every)), all(x["w"] > 450 for x in every))
    if SHOT:
      for st, nm in (("pubpage", "Licence Page"), ("ident", "Deliverable")):
        await pg.evaluate("goId(%r)" % st); await pg.wait_for_timeout(400); await pg.evaluate("document.querySelector('#view .kicker').scrollIntoView()"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=SHOT + "/403 - built, %s.png" % nm)
    await pg.close()
    old = tempfile.NamedTemporaryFile(suffix=".html", delete=False)
    was = subprocess.run(["git", "show", "beffd46:docs/index.html"], cwd=_T, capture_output=True).stdout; a0, a1 = b"The legal actor that produces the Deliverable", b"The legal actor that produces or provides the Deliverable"
    chk("the help under Legal name, reworded since, is put into the earlier page so that its width and lines are compared too", was.count(a0), was.count(a0) == 1); old.write(was.replace(a0, a1)); old.close()
    pg1, A = await widths(b, PAGE, 420); pg2, B = await widths(b, old.name, 420)
    strip = lambda D: {k: [(x["t"], x["w"], x["lines"]) for x in v] for k, v in D.items()}
    chk("420 - every help as at beffd46", [k for k in STEPS if strip(A)[k] != strip(B)[k]], strip(A) == strip(B) and sum(len(v) for v in A.values()) >= 8)
    os.unlink(old.name)
    print("r403", "PASS" if ok else "FAIL")
asyncio.run(main())
