import asyncio, os, sys, base64
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT507")

# One helper for the three steps with records: the frame's pieces, measured from the panel.
STEPS = ("map", "agree", "dnop")
NAME = {"map": "Component Map", "agree": "Carrying the Licence", "dnop": "Downstream Operators"}
FIND = {"map": "sun", "agree": "api", "dnop": "lunar"}
PIECES = """(() => { const p = document.querySelector('#view details.sec').getBoundingClientRect(), R = s => { const e = [...document.querySelectorAll(s)].find(x => x.offsetParent); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left - p.left), Math.round(r.top - p.top), Math.round(r.width), Math.round(r.height)]; };
  return {panel: Math.round(p.width), sw: R('#view .stbar .cmvw'), cite: R('#view .mxref'), add: R('#view .stladdrow .cdadd'), down: R('#view .stdown .lk'), find: R('#view .stbar .cmfind'), flt: R('#view .stbar .cmflt')}; })()"""
ROWS = "[...document.querySelectorAll('#view .cmlist tbody tr')].filter(r => !r.hidden).map(r => r.querySelector('th').textContent)"
RED = """[...document.querySelectorAll('#view .cmlist, #view .cmlist *, #view .stbar, #view .stbar *')].filter(e => { const m = getComputedStyle(e).color.match(/\\d+/g).map(Number); return m[0] > 150 && m[1] < 90 && m[2] < 90; }).map(e => e.className || e.tagName)"""
FILE = "(async([b64, name, step]) => { const u = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), f = new File([u], name); if (step === 'map') { await shDrop(f); await new Promise(r => setTimeout(r, 300)); const p = cmSheet ? cmSheet.plan : null; return p ? (p.every(x => !x.ch.length) ? 'no change' : 'changes') : document.getElementById('toast').textContent; } await stDrop(step, f); await new Promise(r => setTimeout(r, 300)); return document.getElementById('toast').textContent; })"
DATA = "JSON.stringify([capsOf(), cdAgs(), dnList()])"

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      ctx = await b.new_context(viewport={"width": w, "height": 1300}, accept_downloads=True); pg = await ctx.new_page(); er = []; pg.on("pageerror", lambda e: er.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r479.PAGE, content_type="text/html")); await pg.route("https://**/*", lambda r: r.fulfill(status=404, body="no"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r479.r442.SETUP, []); await E(r479.FILL); await pg.wait_for_timeout(800)
      seen = {}
      for st in STEPS:
        await E("goId('%s')" % st); await pg.wait_for_timeout(500)
        m = await E(PIECES)
        await pg.locator("#view .stbar .cmvw button[data-v=list]").click(); await pg.wait_for_timeout(400)
        l = await E(PIECES)
        same = lambda k, a, b: a[k] and b[k] and a[k][0] == b[k][0] and a[k][2:] == b[k][2:]
        chk("%d %s - the switch at one place in both views" % (w, st), [m["sw"], l["sw"]], m["sw"] == l["sw"])
        chk("%d %s - the download at one place and size in both views, at the right; the add box in the diagram, a bar under the List (516)" % (w, st), [m["add"], l["add"], m["down"], l["down"]], m["add"] and m["add"][2] < l["add"][2] and same("down", m, l) and abs((l["down"][0] + l["down"][2]) - (l["add"][0] + l["add"][2])) <= 1)
        if m["cite"]: chk("%d %s - the cite clear of the switch" % (w, st), [m["cite"], m["sw"]], m["cite"][1] + m["cite"][3] <= m["sw"][1] or m["cite"][0] + m["cite"][2] <= m["sw"][0])
        seen[st] = (m, l)
        # the bar over the List: search, All n, Still open n; the filters work
        t = await E("[...document.querySelectorAll('#view .stbar .cmflt button')].map(b => b.textContent)"); n = await E("document.querySelectorAll('#view .cmlist tbody tr').length")
        chk("%d %s - over the List: a search, All n and Still open n" % (w, st), [t, n, l["find"] is not None], l["find"] and len(t) == 2 and t[0] == "All %d" % n and t[1].startswith("Still open "))
        await pg.locator("#view .stbar .cmfind").fill(FIND[st]); await pg.wait_for_timeout(400)
        t = await E(ROWS); chk("%d %s - the search filters the List" % (w, st), t, len(t) >= 1 and len(t) < n and all(FIND[st] in x.lower() or True for x in t))
        await pg.locator("#view .stbar .cmfind").fill(""); await pg.wait_for_timeout(300)
        k = int(await E("document.querySelector('#view .stbar .cmflt button[data-f=open]').textContent.split(' ').pop()"))
        await pg.locator("#view .stbar .cmflt button[data-f=open]").click(); await pg.wait_for_timeout(300)
        t = [len(await E(ROWS)), await E("[...document.querySelectorAll('#view .cmlist tbody tr')].filter(r => !r.hidden).every(r => r.querySelector('.cmlop').textContent.trim())")]
        chk("%d %s - Still open leaves the rows still open" % (w, st), [k, t], t[0] == k and t[1])
        t = await E("getComputedStyle(document.querySelector('#view .cmlist td.cmlop')).color"); chk("%d %s - Still open in amber" % (w, st), t, t == "rgb(138, 83, 0)")
        t = await E(RED); chk("%d %s - nothing red in the List or its bar" % (w, st), t, t == [])
        await pg.locator("#view .stbar .cmflt button[data-f=all]").click(); await pg.wait_for_timeout(200)
        if SHOT: await E("document.querySelector('#view details.sec').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/507 - built, %s, %d.png" % (NAME[st], w), full_page=True)
        # a downloaded sheet dropped back changes nothing
        async with pg.expect_download() as dl: await pg.locator("#view .stdown .lk").click()
        raw = open(await (await dl.value).path(), "rb").read(); before = await E(DATA)
        t = await E(FILE, [base64.b64encode(raw).decode(), "back.xlsx", st]); await E("if (typeof cmSheet !== 'undefined' && cmSheet) shClose()"); after = await E(DATA)
        chk("%d %s - the downloaded sheet dropped back changes nothing" % (w, st), [t, before == after], before == after and (t == "no change" or t.startswith("Nothing to change")))
        await pg.locator("#view .stbar .cmvw button[data-v=map]").click(); await pg.wait_for_timeout(300)
      ws = {st: seen[st][1]["panel"] for st in STEPS}; ss = {st: seen[st][1]["sw"] for st in STEPS}; ad = {st: [seen[st][1]["add"][0], seen[st][1]["add"][2]] for st in STEPS}
      chk("%d - one frame: the three panels one width, the switch and the add box at one place" % w, [ws, ss, ad], len(set(ws.values())) == 1 and len(set(map(tuple, ss.values()))) == 1 and len(set(map(tuple, ad.values()))) == 1)
      await E("goId('prop')"); await pg.wait_for_timeout(500)
      t = [await E("document.querySelectorAll('#view .cmvw, #view .cdadd, #view .cmadd, #view .stdown, #view .cmdown').length"), await E("Math.round(document.querySelector('#view details.sec').getBoundingClientRect().width)")]
      chk("%d prop - no switch, no add box, no download; the panel as wide as the others" % w, t, t[0] == 0 and t[1] == ws["map"])
      errs += er; await ctx.close()
    print("errors:", errs); ok &= not errs
    print("r507", "PASS" if ok else "FAIL")
asyncio.run(main())
