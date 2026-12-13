import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R379'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .cmaddrow .cmadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
ROLE = "Sorts trash according to colour and shape for no good reason at all except that it can, and then it sorts it again"
NAME = "Trash Sorter of the Northern Yard, which sorts and sorts again whatever lands in its bins, by colour, shape and weight."
SUPN = "Anthropic, the supplier of the two boxes that light the yard and the moon above it, named at length here on purpose"
M = "(sel => { const t = document.querySelector(sel), cs = getComputedStyle(t), o = t.closest('.cmopencard, .cmsupopen'); return {sh: t.scrollHeight, ch: t.clientHeight, h: t.getBoundingClientRect().height, lh: parseFloat(cs.lineHeight), tag: t.tagName, bottom: o ? o.getBoundingClientRect().bottom : null}; })"
async def main():
  assert len(ROLE) == 114 and len(NAME) >= 120 - 1, (len(ROLE), len(NAME))
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def grow(pg, sel, text, what):
      await pg.locator(sel).click(); await pg.keyboard.press("ControlOrMeta+a"); await pg.keyboard.press("Backspace"); await pg.wait_for_timeout(100)
      one = await pg.evaluate(M, sel); bad = []; hs = []
      for k in range(0, len(text), 10):
        await pg.keyboard.type(text[k:k + 10]); await pg.wait_for_timeout(30)
        m = await pg.evaluate(M, sel); hs.append(round(m["h"]))
        lines = (m["h"] - one["h"]) / m["lh"]
        if abs(m["sh"] - m["ch"]) > 1 or abs(lines - round(lines)) > .15: bad.append((k + 10, m["sh"], m["ch"], round(m["h"], 1)))
      full = await pg.evaluate(M, sel)
      chk(what + " - every line in view after every 10 characters, growing by whole lines", [hs, bad], not bad and hs[-1] > hs[0] and full["tag"] == "TEXTAREA")
      chk(what + " - the open box's bottom moved down with it", [one["bottom"], full["bottom"]], full["bottom"] > one["bottom"] + 10)
      await pg.keyboard.press("ControlOrMeta+a"); await pg.keyboard.type(text.split()[0]); await pg.wait_for_timeout(60)
      back = await pg.evaluate(M, sel)
      chk(what + " - back to one word, one line again", [round(one["h"], 1), round(back["h"], 1)], abs(back["h"] - one["h"]) <= 1 and abs(back["sh"] - back["ch"]) <= 1)
    for width in (1440, 420):
      pg = await b.new_page(viewport={"width": width, "height": 1400}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(500); E = pg.evaluate
      T = await E("capsOf().findIndex(c=>c.name==='Trash Sorter')"); await E("i=>capPick(i)", T); await pg.wait_for_timeout(500)
      await grow(pg, "#view .cmopen .cmohead .cmhf.pt", ROLE, "%d - Trash Sorter's role" % width)
      await grow(pg, "#view .cmopen .cmohead .cmhf.nm", NAME[:120], "%d - Trash Sorter's name" % width)
      t = await E("[capsOf()[%d].part]" % T); chk("%d - the role kept" % width, t, t == ["Sorts"])
      await E("capClose()"); await pg.wait_for_timeout(300); await E("supPick('anthropic')"); await pg.wait_for_timeout(600)
      await grow(pg, "#view .cmsupopen .cmhf.nm", SUPN, "%d - an open Supplier's name" % width)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r379", "PASS" if ok else "FAIL")
asyncio.run(main())
