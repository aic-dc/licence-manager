# the line under a sync says what the sync did: it follows the last reading, not the switch
import asyncio, json, os, sys, re
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479, r492
SHOT = os.environ.get("SHOT501")
FAIL = set()
RED = "rgb(211, 25, 10)"
SUP = "(() => { const p = document.querySelector('#view .cmopen .cmmx .qh'); return p ? [p.textContent, getComputedStyle(p).color, document.querySelector('#view .cmopen .nmx.big .matrix').getAttribute('aria-label')] : null; })()"
OPL = "(() => { const p = document.querySelector('#view .dnopen .dnfound') || document.querySelector('#view .dnopen .cmmx .qh'); return p ? [p.textContent, getComputedStyle(p).color] : null; })()"
FAILED = "The Licence Page could not be read; keep it up to date manually until it can be."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 600 else str(got)[:600] + "…"); ok &= bool(cond)
    pg, E, e2 = await r479.page(b, 1440, setup=False)
    async def served(r):
      host = r.request.url.split("/")[2]; await asyncio.sleep(.2)
      if host in FAIL: await r.fulfill(status=500, body="no", headers={"Access-Control-Allow-Origin": "*"}); return
      await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(r492.IDX[host]))
    for host in r492.IDX: await pg.route("https://%s/**" % host, served)
    await E(r492.SET, r492.ME); await pg.wait_for_timeout(800)
    async def sync(scope):
      await pg.locator(scope + " .cmsyncp.one").get_by_text("Sync now").click(); await pg.wait_for_timeout(2600)
    async def shot(state):
      if SHOT: await pg.screenshot(path=SHOT + "/501 - built, %s.png" % state, full_page=True)
    # an open Supplier's card, the switch off
    await E("goId('map')"); await pg.wait_for_timeout(500); await E("capPick(1)"); await pg.wait_for_timeout(700)
    t = await E("[capsOf()[1].supplier.watch_page === true, !!document.querySelector('#view .cmopen .cmsyncp.one')]")
    chk("Supplier: the switch off, Sync now in the card", t, t == [False, True])
    FAIL.add("helios.example"); await sync("#view .cmopen"); t = await E(SUP)
    chk("Supplier, switch off - Sync now to a page that cannot be read: the failure line, red", t, t and t[0] == FAILED and t[1] == RED and "filled in manually" not in t[2]); await shot("a Supplier, not read, switch off")
    FAIL.discard("helios.example"); await sync("#view .cmopen"); t = await E(SUP)
    chk("Supplier, switch off - to one that can: the synced line, red; the Matrix not called filled in manually", t, t and re.fullmatch(r"Synced with the Licence Page today at \d\d:\d\d\.", t[0]) and t[1] == RED and "filled in manually" not in t[2]); await shot("a Supplier, synced, switch off")
    ed = await E("!!document.querySelector('#view .cmopen .nmx.big .matrix button.mk')")
    chk("Supplier, switch off - the Matrix stays editable after a reading (364.2)", ed, ed)
    await E("capClose()"); await pg.wait_for_timeout(500); await E("capPick(1)"); await pg.wait_for_timeout(700); t2 = await E(SUP)
    chk("Supplier - closing and opening the card keeps the line", [t[0], t2[0]], t2 and t2[0] == t[0] and t2[1] == RED)
    await pg.locator("#view .cmopen .nmx.big .matrix button.mk").first.click(); await pg.wait_for_timeout(600); t = await E(SUP)
    chk("Supplier - a dot changed by hand after the reading: Filled in manually., not red, and so named", t, t and t[0] == "Filled in manually." and t[1] != RED and t[2] == "The Licence Matrix, filled in manually"); await shot("a Supplier, filled in manually")
    await E("capsOf()[1].supplier.watch_page = true; remember(); draw()"); await pg.wait_for_timeout(500)
    await sync("#view .cmopen"); t = await E(SUP)
    chk("Supplier, switch on - the synced line, red", t, t and t[0].startswith("Synced with the Licence Page today at ") and t[1] == RED)
    FAIL.add("helios.example"); await sync("#view .cmopen"); t = await E(SUP); FAIL.discard("helios.example")
    chk("Supplier, switch on - not read: the failure line, red", t, t and t[0] == FAILED and t[1] == RED)
    await E("capClose()"); await pg.wait_for_timeout(500)
    # an open Operator's box, the switch off
    await E("goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(1)"); await pg.wait_for_timeout(600)
    FAIL.add("lunar.example"); await sync("#view .dnopen"); t = await E(OPL); FAIL.discard("lunar.example")
    chk("Operator, switch off - never read, not read now: the failure line, red", t, t and t[0] == FAILED and t[1] == RED)
    await E("dnClose()"); await pg.wait_for_timeout(400); await E("dnPick(0)"); await pg.wait_for_timeout(600)
    await sync("#view .dnopen"); t = await E(OPL)
    chk("Operator, switch off - read: Read today at …, red (492.3)", t, t and t[0].startswith("Read today at ") and t[1] == RED); await shot("an Operator, read, switch off")
    first = t[0]
    await E("dnClose()"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(600); t = await E(OPL)
    chk("Operator - closing and opening the box keeps the line", t, t and t[0] == first and t[1] == RED)
    FAIL.add("rainbow.example"); await sync("#view .dnopen"); t = await E(OPL); FAIL.discard("rainbow.example")
    m = t and re.fullmatch(r"The Licence Page could not be read today at (\d\d:\d\d)\. Last read today at (\d\d:\d\d)\. (Two of its Deployments .*)", t[0])
    chk("Operator - read earlier, not read now: the failure with its time, the last reading, then the rest of the old line, red", t, m and first.endswith(m.group(3)) and t[1] == RED); await shot("an Operator, read earlier, not read now")
    await E("dnList()[0].watch_page = true; remember(); draw()"); await pg.wait_for_timeout(400); await sync("#view .dnopen"); t = await E(OPL)
    chk("Operator, switch on - read: Read today at …, red", t, t and t[0].startswith("Read today at ") and t[1] == RED)
    print("errors:", errs + e2); ok &= not (errs + e2)
    print("r501", "PASS" if ok else "FAIL")
asyncio.run(main())
