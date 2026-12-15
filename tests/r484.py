# Sync all lives on Propagation only; each party's own sync stays in its open box
import asyncio, json, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r442, r479
IDX = lambda h: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % h, "record": {"matrix": [{"profile": "S", "upstream": False, "core": True, "downstream": False}]}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    pg, E, e2 = await r479.page(b, 1440)
    hits = []
    def mk(h):
      async def served(r):
        hits.append(h); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX(h)))
      return served
    for h in ("openai.example", "lunar.example", "anthropic.example"): await pg.route("https://%s/**" % h, mk(h))
    await E("capsOf()[4].supplier.its_licence_page = 'https://openai.example/licence'; capsOf()[1].supplier.its_licence_page = 'https://anthropic.example/licence'; dnList()[1].its_licence_page = 'https://lunar.example/licence'; remember(); draw()")
    for st in ("map", "dnop"):
      await E("goId('%s')" % st); await pg.wait_for_timeout(700)
      t = await E("document.querySelectorAll('#view .cmsyncp:not(.one)').length"); chk("no Sync all panel on " + st, t, t == 0)
    await E("goId('prop')"); await pg.wait_for_timeout(700)
    await pg.locator("#view .cdd.prd .cmsyncp:not(.one) .lk.red").click(); await pg.wait_for_timeout(3000)
    t = await E("[partyMx(capsOf()[4].supplier), partyMx(capsOf()[1].supplier)].map(r => !!(r && r.matrix && r.read_at)).concat([!!dnList()[1].read_at && Array.isArray(dnList()[1].found)])")
    chk("Propagation's Sync now reads every licensed party with a page (an Operator's for its Deployments, 492)", [t, sorted(set(hits))], all(t) and len(set(hits)) == 3)
    await E("delete S.partyMx; remember(); goId('map')"); await pg.wait_for_timeout(600); hits.clear()
    await E("capPick(4)"); await pg.wait_for_timeout(600)
    await pg.locator("#view .cmopen .cmsyncp.one").get_by_text("Sync now").click(); await pg.wait_for_timeout(2000)
    t = await E("(r => !!(r && r.read_at))(partyMx(capsOf()[4].supplier))"); chk("an AI Capability's own Sync now still works", [t, hits], t and hits == ["openai.example"])
    await E("capClose ? capClose() : null"); await pg.wait_for_timeout(300)
    await E("delete S.partyMx; capsOf()[4].supplier.watch_page = true; remember()"); hits.clear(); await E("saveNow()"); await pg.wait_for_timeout(400)
    await E("delete S.syncLast; openLicence(S.id)"); await pg.wait_for_timeout(500); await E("goId('map')"); await pg.wait_for_timeout(1800)
    t = await E("[...document.querySelectorAll('#view .cmd .cmcap')].map(c => [(c.querySelector('.nm') || {}).textContent, (c.querySelector('.nmx') || {getAttribute: () => null}).getAttribute('aria-label')])")
    chk("with the switch on, reopening the Manager on the map updates its captions", t, hits == ["openai.example"] and any(x[0] == "Lingo" and x[1] and "not held" not in x[1].split(";")[1] for x in t))
    errs += e2; print("errors:", errs); ok &= not errs
    print("r484", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
