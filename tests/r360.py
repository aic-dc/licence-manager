import asyncio, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
CHECK = re.search(r'CHECK = r"""(.*?)"""', open(_os.path.join(_T, "r352.py")).read(), re.S).group(1)
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R360'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
TRUNK = r"""(()=>{const d=document.querySelector('#view .cmd'), S0=d.querySelector('svg.cmlinks:not(.cmtop)').getBoundingClientRect(), R=e=>e.getBoundingClientRect();
const pts=dd=>{const t=dd.match(/[MLHVZz]|-?\d+(\.\d+)?/g)||[], o=[]; let c='M', x=0, y=0, i=0; while(i<t.length){ if(/[MLHVZz]/.test(t[i])){ c=t[i++]; continue; } if(c==='H'){ x=+t[i++]; } else if(c==='V'){ y=+t[i++]; } else { x=+t[i++]; y=+t[i++]; } o.push([x,y]); } return o;};
const o={}; d.querySelectorAll('.cmd>.cmsup[data-sup]').forEach(b=>{const k=b.dataset.sup, r=R(b), cs=[...d.querySelectorAll('.cmcap[data-sup="'+k+'"]:not(.cmopencard)')], ln=d.querySelector('svg.cmlinks:not(.cmtop) path.ln[data-sup="'+k+'"]'); if(!ln) { o[k]=null; return; } const P=pts(ln.getAttribute('d')), rp=b.dataset.rp==='1';
  o[k]={indent: cs.map(c=>Math.round(R(c.closest('.cmmid')).left-r.left)), start: [Math.round((P[0][0]-(r.left-S0.left))*2)/2, Math.round((P[0][1]-(r.bottom-S0.top))*2)/2],
    ends: cs.map(c=>{const q=R(c), es=[...d.querySelectorAll('svg.cmlinks:not(.cmtop) path[data-to="'+c.dataset.cap+'"]')].filter(e=>e.classList.contains('hd')||e.classList.contains('dm')); return es.map(e=>{const p=pts(e.getAttribute('d')), tip=e.classList.contains('dm')?[p[0][0]+5,p[0][1]]:p[1]; return [e.classList.contains('dm')?'diamond':'arrow', Math.abs(tip[0]-(q.left-S0.left))<=1&&Math.abs(tip[1]-(q.top+q.height/2-S0.top))<=1];});}),
    from: [...d.querySelectorAll('svg.cmlinks:not(.cmtop) path.dm[data-to="from"]')].some(e=>{const p=pts(e.getAttribute('d')); return Math.abs(p[0][0]+5-P[0][0])<=1&&Math.abs(p[0][1]-(r.bottom-S0.top))<=1;}),
    vertical: P.every(p=>Math.abs(p[0]-P[0][0])<0.6), centred: Math.abs(P[0][0]-(r.left+r.width/2-S0.left))<=1};});
return o;})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, motion="reduce"):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); return pg
    async def frames(pg):
      await pg.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1)))))")
    def good(t):
      a, c, o = t.get("anthropic"), t.get("capgemini"), t.get("openai")
      return (a and c and o and a["indent"] == [26, 26] and c["indent"] == [26, 26] and a["start"] == [12, 0] and c["start"] == [12, 5]
        and [e[0][0] for e in a["ends"]] == ["arrow", "arrow"] and all(len(e) == 1 and e[0][1] for e in a["ends"]) and [e[0][0] for e in c["ends"]] == ["diamond", "diamond"] and all(len(e) == 1 and e[0][1] for e in c["ends"]) and c["from"]
        and o["indent"] == [0] and o["vertical"] and o["centred"])
    pg = await page(420); E = pg.evaluate
    t = await E(TRUNK)
    chk("420 - Anthropic's and Capgemini's cards indented 26 px", [t["anthropic"]["indent"], t["capgemini"]["indent"], t["openai"]["indent"]], t["anthropic"]["indent"] == [26, 26] and t["capgemini"]["indent"] == [26, 26] and t["openai"]["indent"] == [0])
    chk("420 - the trunk starts at the Supplier box's bottom, 12 px in (a diamond's length lower for a Related Party)", [t["anthropic"]["start"], t["capgemini"]["start"], t["capgemini"]["from"]], t["anthropic"]["start"] == [12, 0] and t["capgemini"]["start"] == [12, 5] and t["capgemini"]["from"])
    chk("420 - one branch to each card's left edge and middle: arrows for Anthropic, diamonds for Capgemini", [t["anthropic"]["ends"], t["capgemini"]["ends"]], good(t))
    chk("420 - OpenAI keeps its short vertical arrow from the box's middle", t["openai"], t["openai"]["vertical"] and t["openai"]["centred"] and t["openai"]["ends"] == [[["arrow", False]]])
    t = await E("document.querySelectorAll('#view svg.cmlinks path.ln[data-to=\"out\"]').length"); chk("420 - the Deliverable's arrow unchanged", t, t == 1)
    bad = await E(CHECK); chk("420 - every connector ends at its box", bad, bad == [])
    for i in (0, 1, 3, 4):
      await E("capPick(%d)" % i); await pg.wait_for_timeout(300); bad = await E(CHECK)
      await E("capClose()"); await pg.wait_for_timeout(300); t = await E(TRUNK); bad2 = await E(CHECK)
      chk("420 - card %d opened then closed: the connectors pass open and closed, and the trunks are back" % i, [bad, bad2], bad == [] and bad2 == [] and good(t))
    await pg.close()
    pg = await page(1440); E = pg.evaluate
    t = await E("[...document.querySelectorAll('#view .cmd>.cmmid.cmtrunk')].map(e=>getComputedStyle(e).marginLeft)"); bad = await E(CHECK)
    chk("1440 - nothing indented, the connectors as before", [t, bad], t and all(x == "0px" for x in t) and bad == [])
    await pg.close()
    out = []
    for i in (1, 4):
      for opening in (True, False):
        for ms in (0, 180, 360):
          pg = await page(420, "no-preference"); E = pg.evaluate
          if not opening: await E("capPick(%d)" % i); await pg.wait_for_timeout(700)
          await E("(()=>{%s; document.getAnimations().forEach(a=>{a.pause(); a.currentTime=%d;});})()" % ("capPick(%d)" % i if opening else "capClose()", ms)); await frames(pg)
          bad = [x for x in await E(CHECK) if x != "a ghost remains"]; out.append((i, "opening" if opening else "closing", ms, bad))
          await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(400)
          if not opening: t = await E(TRUNK); out[-1] = out[-1] + (good(t),)
          await pg.close()
    chk("420, with motion - the trunks redrawn at 0, 0.18 and 0.36 s of each glide, opening and closing", [x for x in out if x[3] or (len(x) > 4 and not x[4])], all(not x[3] and (len(x) < 5 or x[4]) for x in out))
    print("errors:", errs); ok &= not errs
    print("r360", "PASS" if ok else "FAIL")
asyncio.run(main())
