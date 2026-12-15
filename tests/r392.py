import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R392'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
import os, zlib, struct
SHOT = os.environ.get("SHOT392")
def png(b):
  assert b[:8] == b"\x89PNG\r\n\x1a\n"; i = 8; dat = b""; W = H = 0
  while i < len(b):
    n, t = struct.unpack(">I4s", b[i:i+8]); c = b[i+8:i+8+n]; i += 12 + n
    if t == b"IHDR": W, H, bd, ct = struct.unpack(">IIBB", c[:10]); bpp = {2: 3, 6: 4}[ct]
    elif t == b"IDAT": dat += c
  raw = zlib.decompress(dat); st = W * bpp; rows = []; prev = bytearray(st); p = 0
  for y in range(H):
    f = raw[p]; line = bytearray(raw[p+1:p+1+st]); p += 1 + st
    for x in range(st):
      a = line[x-bpp] if x >= bpp else 0; up = prev[x]; c = prev[x-bpp] if x >= bpp else 0
      if f == 1: line[x] = (line[x] + a) & 255
      elif f == 2: line[x] = (line[x] + up) & 255
      elif f == 3: line[x] = (line[x] + (a + up) // 2) & 255
      elif f == 4:
        pp = a + up - c; pa, pb, pc = abs(pp - a), abs(pp - up), abs(pp - c)
        line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
    rows.append([tuple(line[x*bpp:x*bpp+3]) for x in range(W)]); prev = line
  return rows
def close(c, hx, tol=14): t = tuple(int(hx[i:i+2], 16) for i in (1, 3, 5)); return all(abs(a - b) <= tol for a, b in zip(c, t))
BLUE, YEL = "#1F5FA8", "#D4A72C"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      await E("document.querySelector('#view .cmcap.dsup').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
      g = await E("(()=>{const c=document.querySelector('#view .cmcap.dsup'), hf=c.querySelector('.cmhalf').getBoundingClientRect(), dh=c.querySelector('.cmdhalf'), r=dh.getBoundingClientRect(), cs=getComputedStyle(dh), bs=getComputedStyle(dh,'::before'); return {hf:[hf.left,hf.top,hf.right,hf.bottom], dh:[r.left,r.top,r.right,r.bottom], bl:cs.borderLeftWidth, bt:cs.borderTopWidth, bw:bs.width, bh:bs.height, bg:bs.backgroundImage, bc:bs.content, btc:cs.borderTopColor}})()")
      img = png(await pg.screenshot())
      if w == 1440:
        x0, y0, y1 = round(g["dh"][0]), round(g["hf"][1]), round(g["hf"][3]) - 1
        cols = [img[(y0 + y1) // 2][x] for x in range(x0 - 2, x0 + 6)]
        wide = sum(1 for x in range(x0 - 2, x0 + 6) if not close(img[(y0 + y1) // 2][x], "#FFFFFF", 30) and not close(img[(y0 + y1) // 2][x], "#F3F6F9", 12))
        top, bot = img[y0][x0 + 1], img[y1][x0 + 1]
        chk("1440 - no edge between the halves (485): the Deliverable half has no side edge, its gold band on top", [g["bc"], g["bl"], g["bt"], g["btc"]], g["bc"] == "none" and g["bl"] == "0px" and g["bt"] == "5px" and g["btc"] == "rgb(201, 162, 39)")
        nxt = [img[(y0 + y1) // 2][x] for x in range(x0 + 3, x0 + 12)]
        chk("1440 - the yellow half shows no other line on that side", nxt, all(close(c, "#FFFFFF", 6) for c in nxt))
      else:
        y, x0, x1 = round(g["dh"][1]), round(g["dh"][0]) - 1, round(g["dh"][2])
        left, right = img[y + 1][x0 + 1], img[y + 1][x1 - 9]
        hi = sum(1 for yy in range(y - 2, y + 6) if not close(img[yy][(x0 + x1) // 2], "#FFFFFF", 30))
        chk("420 - stacked: no edge between the halves, the Deliverable half's gold band on top (485)", [g["bc"], g["bt"], g["btc"]], g["bc"] == "none" and g["bt"] == "5px" and g["btc"] == "rgb(201, 162, 39)")
      ends = await E("[...document.querySelectorAll('#view .cmcap:not(.dsup):not(.dyel):not(.cmopencard)')].map(c=>{const b=getComputedStyle(c); return [c.classList.contains('k-native')?'native':'upstream', b.borderLeftWidth, b.borderLeftColor]})")
      chk("%d - Native and other upstream pieces: the 4 px blue edge on their outer, left side (485)" % w, ends, ends and {e[0] for e in ends} == {"native", "upstream"} and all(e[1] == "4px" and e[2] == "rgb(31, 95, 168)" for e in ends))
      if SHOT: await pg.locator("#view .cmcap.dsup").screenshot(path=SHOT + "/392 - built, %d.png" % w)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r392", "PASS" if ok else "FAIL")
asyncio.run(main())
