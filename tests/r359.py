import asyncio, json, re, base64
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
CHECK = re.search(r'CHECK = r"""(.*?)"""', open(_os.path.join(_T, "r352.py")).read(), re.S).group(1)
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R359'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)},
        {"name": "Orphan", "part": "Waits for a Supplier", "supplied": True, "supplier": {}}, {"name": "Stray", "part": "Also waits", "supplied": True, "supplier": {"name": "  "}}]
DASH = r"""(()=>{const d=document.querySelector('#view .cmd'), S0=d.querySelector('svg.cmlinks:not(.cmtop)').getBoundingClientRect(), narrow=getComputedStyle(d).display!=='grid';
const pts=dd=>{const t=dd.match(/[MLHVZz]|-?\d+(\.\d+)?/g)||[], o=[]; let c='M', x=0, y=0, i=0; while(i<t.length){ if(/[MLHVZz]/.test(t[i])){ c=t[i++]; continue; } if(c==='H'){ x=+t[i++]; } else if(c==='V'){ y=+t[i++]; } else { x=+t[i++]; y=+t[i++]; } o.push([x,y]); } return o;};
return [...d.querySelectorAll('.cmsup.cmnone')].map(b=>{const i=b.dataset.none, c=d.querySelector('.cmcap[data-cap="'+i+'"]'), r=b.getBoundingClientRect(), q=c.getBoundingClientRect(), s=getComputedStyle(b), nm=b.querySelector('.nm'), ns=getComputedStyle(nm);
  const ln=d.querySelector('svg.cmlinks path.ln[data-none="'+i+'"]'), hd=d.querySelector('svg.cmlinks path.hd[data-none="'+i+'"]'), ls=ln?getComputedStyle(ln):null, P=ln?pts(ln.getAttribute('d')):[], H=hd?pts(hd.getAttribute('d')):[], tip=H[1]||[0,0], st=P[0]||[0,0];
  const okStart=narrow?Math.abs(st[0]-(r.left+r.width/2-S0.left))<=1&&Math.abs(st[1]-(r.bottom-S0.top))<=1:Math.abs(st[0]-(r.right-S0.left))<=1&&Math.abs(st[1]-(r.top+r.height/2-S0.top))<=1;
  const okEnd=narrow?Math.abs(tip[0]-(r.left+r.width/2-S0.left))<=1&&Math.abs(tip[1]-(q.top-S0.top))<=1:Math.abs(tip[0]-(q.left-S0.left))<=1&&Math.abs(tip[1]-(q.top+q.height/2-S0.top))<=1;
  return {cap: c.querySelector('.nm').textContent, kind: b.querySelector('.k').textContent, name: nm.textContent, italic: ns.fontStyle, color: ns.color, border: [[...document.styleSheets].flatMap(x=>[...x.cssRules]).filter(x=>x.selectorText&&b.matches(x.selectorText)&&x.style.borderTopWidth).pop().style.borderTopWidth, s.borderTopStyle, s.borderTopColor], bg: s.backgroundColor, shadow: s.boxShadow,
    row: narrow ? (q.top - r.bottom > 0 && q.top - r.bottom < 40 && Math.abs(r.width - q.width) < 2) : Math.abs((r.top+r.height/2)-(q.top+q.height/2)) < 2, line: ls ? [ls.stroke, ls.strokeDasharray] : null, head: hd ? getComputedStyle(hd).fill : null, okStart, okEnd, vertical: narrow ? P.every(p=>Math.abs(p[0]-st[0])<0.6) : null};});})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, caps=CAPS):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce", accept_downloads=True); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(700); return pg
    G = "rgb(154, 167, 180)"
    for w in (1440, 420):
      pg = await page(w); E = pg.evaluate
      t = await E(DASH)
      chk(str(w) + " - one dashed box per card with no Supplier named, never shared", [x["cap"] for x in t], [x["cap"] for x in t] == ["Orphan", "Stray"])
      chk(str(w) + " - kind Upstream Supplier, Not yet named in italic grey, a dashed grey border, no fill, no shadow", [[x["kind"], x["name"], x["italic"], x["color"], x["border"], x["bg"], x["shadow"]] for x in t], all(x["kind"] == "Upstream Supplier" and x["name"] == "Not yet named" and x["italic"] == "italic" and x["color"] == G and x["border"] == ["1.5px", "dashed", G] and x["bg"] == "rgba(0, 0, 0, 0)" and x["shadow"] == "none" for x in t))
      chk(str(w) + " - at the card's row" + (" (above it, full width)" if w < 900 else ""), [x["row"] for x in t], all(x["row"] for x in t))
      chk(str(w) + " - a dashed grey line with a filled grey head, from the box to the card's " + ("top" if w < 900 else "left edge"), [[x["line"], x["head"], x["okStart"], x["okEnd"], x["vertical"]] for x in t], all(x["line"] == [G, "4px, 4px"] and x["head"] == G and x["okStart"] and x["okEnd"] and (w > 900 or x["vertical"]) for x in t))
      bad = await E(CHECK); chk(str(w) + " - the connectors still pass", bad, bad == [])
      n = await E("[...document.querySelectorAll('#view .cmd .cmsup[data-sup]')].length"); chk(str(w) + " - the Supplier boxes are still Anthropic, Capgemini and OpenAI", n, n == 3)
      await pg.close()
    pg = await page(1440); E = pg.evaluate
    await pg.locator('#view .cmsup.cmnone[data-none="6"]').click(); await pg.wait_for_timeout(300)
    t = await E("[document.querySelector('#view .cmopencard')?.dataset.open, document.activeElement && document.activeElement.matches('#view .cmopen select.cmwho')]")
    chk("a click opens the card with Who supplies it? focused", t, t == ["6", True])
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    for key in ("Enter", " "):
      await E("document.querySelector('#view .cmsup.cmnone[data-none=\"7\"]').focus()"); await pg.keyboard.press(key if key != " " else "Space"); await pg.wait_for_timeout(300)
      t = await E("[document.querySelector('#view .cmopencard')?.dataset.open, document.activeElement && document.activeElement.matches('#view .cmopen select.cmwho')]")
      chk(repr(key) + " on the box opens it the same way", t, t == ["7", True])
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    t = await E("[...document.querySelectorAll('#view .cmsup.cmnone')].length"); chk("while a card is open its dashed box is not drawn; closed, both are back", t, t == 2)
    await E("capPick(6)"); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmsup.cmnone[data-none=\"6\"]')"); chk("the open card's dashed box is gone while it is open", t, t is None)
    await pg.locator("#view .cmopen select.cmwho").select_option("anthropic"); await pg.wait_for_timeout(300)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400)
    t = await E("[[...document.querySelectorAll('#view .cmsup.cmnone')].map(b=>b.dataset.none), [...document.querySelectorAll('#view svg.cmlinks path.ln')].filter(l=>l.dataset.sup==='anthropic').map(l=>l.dataset.to), document.querySelector('#view .cmcap[data-cap=\"6\"]').dataset.sup]")
    chk("choosing Anthropic - the dashed box goes and the card joins Anthropic's line", t, t[0] == ["7"] and "6" in t[1][0].split(" ") and t[2] == "anthropic")
    bad = await E(CHECK); chk("the connectors still pass", bad, bad == [])
    t = await E("[...document.querySelectorAll('#view svg.cmlinks path[data-none=\"6\"]')].length"); chk("no dashed line is left for it", t, t == 0)
    async with pg.expect_download() as dl: await pg.get_by_role("button", name="Download the map as a spreadsheet (.xlsx)").click()
    d = await dl.value; path = await d.path(); data = base64.b64encode(open(path, "rb").read()).decode()
    rows = await E("async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0)), s=await xlsxSheets(u); const r=s[0].rows(); return r.map(x=>[...x]);}", data)
    chk("the export - one row per AI Capability, Stray's Supplier empty, nothing Not yet named", [r[:4] for r in rows], len(rows) == 9 and rows[8][0] == "Stray" and rows[8][3].strip() == "" and not any("Not yet named" in c for r in rows for c in r))
    t = await E("[JSON.stringify(S).includes('Not yet named'), supGroups().size, [...supGroups().keys()]]")
    chk("no record holds it and it is not counted as a Supplier", t, t[0] is False and t[1] == 3)
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r359", "PASS" if ok else "FAIL")
asyncio.run(main())
