import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R384'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
LIT = r"""(()=>{const at=n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), r=c.getBoundingClientRect(), e=document.elementFromPoint(r.left+r.width*.3, r.top+r.height/2); return e&&c.contains(e)?'lit':e&&e.classList.contains('cmveil')?'veiled':(e?e.className:'none')};
const top=[...document.querySelectorAll('#view svg.cmtop path.ln')].map(l=>l.dataset.sup), under=[...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup);
return {cards: {cp: at('Control Plane'), ap: at('Astral Plane'), sun: at('Sun Box'), gpt: at('Chat GPT')}, top, under};})()"""
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
P = "(()=>{const p=document.querySelector('#view .cmd>.cmsyncp'); if(!p) return null; const r=p.getBoundingClientRect(), cs=getComputedStyle(p), a=document.querySelector('#view .stladdrow .cdadd').getBoundingClientRect(), sb=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(); return {box:[Math.round(r.left-sb.left), Math.round(r.width-sb.width), Math.round(r.top-a.top), Math.round(r.bottom-a.top)], outline: cs.borderTopColor, bg: cs.backgroundColor, title: getComputedStyle(p.querySelector('.t')).color, sw: p.querySelector('input.sw').checked, swOff: p.querySelector('input.sw').disabled, help: p.querySelector('.help').textContent, now: p.querySelector('.lk.red').textContent}})()"
import os, base64
SHOT = os.environ.get("SHOT384")
DT = """([b, name, type]) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)), dt = new DataTransfer(); dt.items.add(new File([u], name, {type})); return dt; }"""
CSV = base64.b64encode("AI Capability;Its role\nStar Box;Counts the stars\n".encode()).decode()
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for width in (1440, 420):
      pg = await b.new_page(viewport={"width": width, "height": 1500}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      t = await E("""(()=>{const a=document.querySelector('#view .stladdrow .cdadd'), cs=getComputedStyle(a), t=getComputedStyle(a.querySelector('.cdat')), l=getComputedStyle(a.querySelector('.cdadl')), r=a.getBoundingClientRect(), d=document.querySelector('#view .cmsec>.body').getBoundingClientRect();
        return {border: [cs.borderTopWidth, cs.borderTopStyle, cs.borderTopColor], bg: cs.backgroundColor, radius: cs.borderTopLeftRadius, h: Math.round(r.height), first: [t.fontSize, t.fontWeight, t.color], line: [l.fontSize, l.color], fits: r.left >= d.left && r.right <= d.right}})()""")
      chk("%d - the add row (462): 1 px dashed #7F9CBF, fill #F4F7FB, radius 8px, 16 px semibold azure, the line in grey" % width, t, t["border"] == ["1px", "dashed", "rgb(127, 156, 191)"] and t["bg"] == "rgb(244, 247, 251)" and t["radius"] == "8px" and t["h"] >= 74 and t["first"] == ["16px", "600", "rgb(24, 95, 165)"] and t["line"] == ["12.5px", "rgb(75, 85, 99)"])
      chk("%d - it fits" % width, t["fits"], t["fits"])
      if SHOT: await pg.locator("#view .cmd").screenshot(path=SHOT + "/384 - built, %d.png" % width)
      n0 = await E("capsOf().length"); await pg.locator("#view .stladdrow .cdadd").click(); await pg.wait_for_timeout(400)
      t = await E("capsOf().length"); chk("%d - a click adds a Capability" % width, [n0, t], t == n0 + 1)
      await E("capClose && capClose()"); await pg.wait_for_timeout(300)
      dt = await pg.evaluate_handle(DT, [CSV, "AI Capabilities.csv", "text/csv"])
      await pg.dispatch_event("#view .stladdrow .cdadd", "dragover", {"dataTransfer": dt}); await pg.wait_for_timeout(100)
      t = await E("getComputedStyle(document.querySelector('#view .stladdrow .cdadd')).borderTopStyle"); chk("%d - drag over: the frame turns solid (462)" % width, t, t == "solid")
      await pg.dispatch_event("#view .stladdrow .cdadd", "drop", {"dataTransfer": dt}); await pg.wait_for_timeout(600)
      t = await E("!!document.querySelector('#view .cmsheet')"); chk("%d - a drop opens the preview" % width, t, t)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r384", "PASS" if ok else "FAIL")
asyncio.run(main())
