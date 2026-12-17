# Sync all on Propagation under the jacket; each party's window has its own Sync; states recomputed after a sync
import asyncio, json, os, shutil, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r442, r479
SHOT = os.environ.get("SHOT483")
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://openai.example/licence", "record": {"matrix": [{"profile": "S", "upstream": False, "core": True, "downstream": False}, {"profile": "G", "upstream": False, "core": True, "downstream": False}]}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg, E, e2 = await r479.page(b, w)
      async def served(r):
        await asyncio.sleep(.3); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX))
      await pg.route("https://openai.example/**", served)
      t = await E("""(() => { const p = document.querySelector('#view .cdd.prd>.cmsyncp.prstrip, #view .cdd.prd .prmid .cmsyncp:not(.one)'), j = document.querySelector('#view .prjk .nmx'); if (!p || !j) return null; return [p.querySelector('.ti, h3, b, .k') ? p.innerText.split('\\n')[0] : p.innerText.slice(0, 40), Math.round(p.getBoundingClientRect().top - j.getBoundingClientRect().bottom)]; })()""")
      chk("%d: Sync all AIC-DC licences under the jacket" % w, t, t and "sync all aic-dc licences" in t[0].lower() and t[1] >= 0)
      await E("const s = capsOf()[4].supplier; s.its_licence_page = 'https://openai.example/licence'; remember(); draw()"); await pg.wait_for_timeout(500)
      L = await r479.lanes(E); chk("%d: Lingo not read: ?" % w, L.get("Lingo"), L.get("Lingo", [None])[0] == "?")
      await pg.locator("#view .cdd.prd .cmsyncp:not(.one) .lk.red").click(); await pg.wait_for_timeout(3500)
      L = await r479.lanes(E); chk("%d: after Sync all, Lingo's state recomputed from its Matrix" % w, L.get("Lingo"), L.get("Lingo", ["?"])[0] in ("Match", "Mismatch", "To do"))
      await r479.opn(pg, E, "Lingo"); await pg.locator("#view .prcard .prsyl").click(); await pg.wait_for_timeout(300)
      t = await E("(() => { const o = document.querySelector('#view .prwin .cmsyncp.one'); return o && [/sync this aic-dc licence/i.test(o.innerText), !!document.querySelector('#view .prwin .cmurl input'), [...o.querySelectorAll('button, .lk')].some(x => /Sync now/.test(x.textContent))]; })()")
      chk("%d: Lingo's card, its red link pressed (509): Sync this AIC-DC licence, its URL, Sync now" % w, t, t and all(t))
      t = await E("SYNC_AT.prop.el('c4') && SYNC_AT.prop.el('c4').closest('.prbox, .prwin') ? true : (document.querySelector('#view .prwin .prpm.theirs .nmx .matrix') ? true : false)")
      chk("%d: its own Sync runs to its Matrix in the window" % w, t, t)
      errs += e2; await pg.close()
    vids = await r442.run(b, "map", chk, errs, SHOT, "483")
    if SHOT:
      if vids.get("all"): shutil.move(vids["all"], os.path.join(SHOT, "483 - built, sync on Propagation.webm"))
      for k in ("all", "one"):
        shutil.rmtree(os.path.join(SHOT, "_v" + k + "map"), ignore_errors=True)
        if vids.get(k) and os.path.exists(vids[k]): os.remove(vids[k])
    print("errors:", errs); ok &= not errs
    print("r483", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
