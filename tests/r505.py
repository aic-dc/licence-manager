# grey for green: no green left in the Manager; Done, Notified and Match in one grey pair; the drive's dot blue
import asyncio, colorsys, os, re, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421, r451, r479
PAGE = os.environ.get("ALT_PAGE") or r421.PAGE
SHOT = os.environ.get("SHOT505")
GROUND, TEXT, OK = "rgb(236, 238, 241)", "rgb(75, 85, 99)", "rgb(91, 100, 114)"
def green(r, g, b):
  h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); return 90 <= h * 360 <= 170 and s > .10
def scan(text):
  out = []
  for m in re.finditer(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b|rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', text):
    if m.group(1):
      x = m.group(1); x = "".join(c * 2 for c in x) if len(x) == 3 else x; c = (int(x[:2], 16), int(x[2:4], 16), int(x[4:], 16))
    else: c = tuple(map(int, m.group(2, 3, 4)))
    if green(*c): out.append(text[max(0, m.start() - 60):m.end()].replace("\n", " "))
  return out
COMPUTED = """(() => { const out = [], P = ['color', 'backgroundColor', 'borderTopColor', 'borderRightColor', 'borderBottomColor', 'borderLeftColor', 'fill', 'stroke', 'outlineColor'];
  const g = c => { const m = /rgba?\\((\\d+), (\\d+), (\\d+)(, ([\\d.]+))?\\)/.exec(c); if (!m || (m[5] !== undefined && +m[5] === 0)) return false; const [r, gg, b] = [+m[1] / 255, +m[2] / 255, +m[3] / 255], mx = Math.max(r, gg, b), mn = Math.min(r, gg, b), l = (mx + mn) / 2, d = mx - mn; if (!d) return false; const s = d / (1 - Math.abs(2 * l - 1)); let h = mx === r ? ((gg - b) / d) % 6 : mx === gg ? (b - r) / d + 2 : (r - gg) / d + 4; h = (h * 60 + 360) % 360; return h >= 90 && h <= 170 && s > .10; };
  const els = [...document.querySelectorAll('body *')].filter(e => !e.closest('.cover .discwrap, .appbar .dots, svg.hdrdots, .ripples, .lpview, .pfview'));
  for (const e of els) { for (const ps of [null, '::before', '::after']) { const cs = getComputedStyle(e, ps); if (ps && cs.content === 'none') continue; for (const p of P) if (g(cs[p])) out.push([e.tagName + '.' + (e.getAttribute('class') || '') + (ps || ''), p, cs[p]]); } }
  return out.slice(0, 8); })()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = [True]; errs = []
    def chk(n, got, cond): print(("" if cond else "XX ") + n + ":", got); ok[0] &= bool(cond)
    t = scan(open(PAGE, encoding="utf-8", errors="replace").read())
    chk("no green in any rule, inline style or colour of the built page", t[:6], not t)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
    seen = 0; bad = []
    for nm, js in r421.LC_STATES:
      await E(js); await pg.wait_for_timeout(300)
      ids = await E("steps().map(x => x.id).filter(id => { const b = document.querySelector('#steps button[data-step=\"' + id + '\"]'); return b && !/later|blocked/.test(b.closest('li').className); })")
      for id in ids:
        await E("S.at = %r; draw()" % id); await pg.wait_for_timeout(120); seen += 1
        t = await E(COMPUTED)
        if t: bad.append([nm, id, t[:3]])
    chk("on the stress licence's steps, in all its states (%d steps drawn), no element computes to a green" % seen, bad[:4], not bad and seen > 50)
    t = await E("(() => { const e = document.querySelector('.appbar .apphere, .coverhere'); return e ? getComputedStyle(e, '::before').backgroundColor : null; })()")
    az = await E("getComputedStyle(document.documentElement).getPropertyValue('--az').trim()")
    chk("the dot by Works on your drive blue (--az %s)" % az, t, t is not None and t != "rgba(0, 0, 0, 0)" and not green(*map(int, re.findall(r"\d+", t)[:3])) and int(re.findall(r"\d+", t)[2]) > int(re.findall(r"\d+", t)[0]))
    t = await E("getComputedStyle(document.documentElement).getPropertyValue('--ok').trim()")
    chk("--ok itself #5B6472", t, t.upper() == "#5B6472")
    await pg.close()
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
    await E("cdAgs()[1].carriage='notified'; cdAgs()[1].notified_on='2026-12-20'; remember(); goId('agree')"); await pg.wait_for_timeout(600)
    t = await E("(() => { const c = document.querySelector('#view .cdchip.nt'); if (!c) return null; const s = getComputedStyle(c); return [c.textContent, s.backgroundColor, s.color]; })()")
    chk("the Notified chip in the grey pair", t, t and t[1] == GROUND and t[2] == TEXT)
    t = await E(COMPUTED); chk("Carrying the Licence: no element computes to a green", t, not t)
    t = await E("[...document.querySelectorAll('#view .st.filled, #view .cmst.filled, #view .cdst.done, #view .cdst.filled')].filter(e => e.getClientRects().length).map(e => { const c = getComputedStyle(e); return [e.textContent.trim(), c.backgroundColor, c.color]; })")
    chk("%s: Done and Filled marks in the grey pair" % "Carrying the Licence", t[:4], t and all(x[1] == GROUND and x[2] == TEXT for x in t))
    if SHOT: await pg.screenshot(path=SHOT + "/505 - built, Carrying the Licence.png", full_page=True)
    await E("goId('map')"); await pg.wait_for_timeout(600); t = await E(COMPUTED); chk("the Component Map: no element computes to a green", t, not t)
    t = await E("[...document.querySelectorAll('#view .st.filled, #view .cmst.filled, #view .cdst.done, #view .cdst.filled')].filter(e => e.getClientRects().length).map(e => { const c = getComputedStyle(e); return [e.textContent.trim(), c.backgroundColor, c.color]; })")
    chk("%s: Done and Filled marks in the grey pair" % "the Component Map", t[:4], t and all(x[1] == GROUND and x[2] == TEXT for x in t))
    if SHOT: await pg.screenshot(path=SHOT + "/505 - built, Component Map.png", full_page=True)
    await pg.close()
    pg, E, er = await r479.page(b, 1440)
    await E("""(() => { const s = S.deployment.ai_capabilities[1].supplier; s.hand_matrix = mxNorm(LETTERS.map(l => ({profile: l, upstream: true, core: true, downstream: true}))); const P = prParties().find(q => q.nm === 'Sun Box'); S.deployment.propagation = S.deployment.propagation || {}; const a = S.deployment.propagation[P.key] = {}; prReqs(P).forEach(r => { a[r.l + ':' + r.dir] = true; }); remember(); draw(); })()"""); await pg.wait_for_timeout(700)
    t = await E("""(() => { const P = prParties().find(q => q.nm === 'Sun Box'), m = document.querySelector('#view .prmarks>.prmk[data-pr="' + P.id + '"]'), l = document.querySelector('#view .prd svg path.prln[data-pr="' + P.id + '"]'), u = document.querySelector('#view .prd svg path.prln.pr-unk'), ms = m && getComputedStyle(m), ls = l && getComputedStyle(l), us = u && getComputedStyle(u);
      return {st: prSt(P), mark: m && [m.textContent, ms.backgroundColor, ms.color], line: ls && [ls.stroke, ls.strokeDasharray], unk: us && [us.stroke, us.strokeDasharray]}; })()""")
    chk("Match in the grey pair, its line #6B7280 solid; a Matrix not known dashed and paler", t, t["st"] == "ok" and t["mark"] and t["mark"][0] == "Match" and t["mark"][1:] == [GROUND, TEXT] and t["line"] == ["rgb(107, 114, 128)", "none"] and t["unk"] and t["unk"][1] != "none" and t["unk"][0] != t["line"][0])
    t = await E(COMPUTED); chk("Propagation: no element computes to a green", t, not t)
    if SHOT: await E("window.scrollTo(0, 0)"); await pg.screenshot(path=SHOT + "/505 - built, Propagation.png", full_page=True)
    await E("dnPick(0)"); await pg.wait_for_timeout(600); await E("goId('dnop')"); await pg.wait_for_timeout(600); t = await E(COMPUTED); chk("Downstream Operators, an Operator open: no element computes to a green", t, not t)
    if SHOT: await E("dnClose()"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/505 - built, Downstream Operators.png", full_page=True)
    errs += er; print("errors:", errs); ok[0] &= not errs
    print("r505", "PASS" if ok[0] else "FAIL"); await b.close()
asyncio.run(main())
