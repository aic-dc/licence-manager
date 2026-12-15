import asyncio, re, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R356'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; S.partyMx={'https://anthropic.example/l':{matrix:mxNorm([{profile:'G',core:true}]),hand:true},'https://capgemini.example/l':{matrix:mxNorm([{profile:'R',core:true},{profile:'O',core:true,downstream:true}]),hand:true}}; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": True, "its_licence_page": "https://anthropic.example/l"}; A2 = {"name": "Anthropic", "has_own_licence": False, "its_licence_page": "https://anthropic.example/l"}
C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; C2 = {"name": "Capgemini", "related_party": True, "has_own_licence": True, "its_licence_page": "https://capgemini.example/l"}; O = {"name": "OpenAI", "has_own_licence": False}
def caps(moon_part=None):
  m = {"name": "Moon Box", "supplied": True, "supplier": dict(A)}
  if moon_part is not None: m["part"] = moon_part
  return [m, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A2)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
          {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C2)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
CARD = "(n=>[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard)')].find(x=>x.querySelector('.cmtx>.nm').textContent===n))"
PIECE = r"""(n=>{const c=%s(n), r=c.getBoundingClientRect(), tx=c.querySelector('.cmtx'), sp=c.querySelector('.cmspine'), T=tx.getBoundingClientRect(), cs=getComputedStyle(tx), b=getComputedStyle(c,'::before');
  return {align: [cs.alignItems, cs.textAlign], textLeft: Math.round(T.left-r.left)<=6, mx: !!sp, line: sp ? getComputedStyle(sp).borderLeftWidth+' '+getComputedStyle(sp).borderLeftColor : null, mxRightOfText: sp ? sp.getBoundingClientRect().left>=T.right-1 : null, mxByEdge: sp ? r.right-sp.getBoundingClientRect().right<=4 : null, edge: getComputedStyle(c).borderLeftWidth+' '+getComputedStyle(c).borderLeftColor, w: r.width};})""" % CARD
CONNECT = r"""(()=>{const svg=document.querySelector('#view svg.cmlinks:not(.cmtop)'), o=svg.getBoundingClientRect(), bad=[]; svg.querySelectorAll('path.hd, path.dm').forEach(e=>{const t=e.dataset.to; if(t==='from'||t==='out') return; const c=document.querySelector('#view .cmcap[data-cap="'+t+'"]'); if(!c) return; const n=(e.getAttribute('d').match(/-?\d+(\.\d+)?/g)||[]).map(Number), tip=e.classList.contains('dm')?n[0]+5:n[2]; const narrow=getComputedStyle(document.querySelector('#view .cmd')).display!=='grid'; if(narrow&&!c.closest('.cmtrunk')){ if(e.classList.contains('hd')&&Math.abs(n[3]-(c.getBoundingClientRect().top-o.top))>1) bad.push(t); return; } if(Math.abs(tip-(c.getBoundingClientRect().left-o.left))>1) bad.push(t);}); return bad;})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, cs):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://*.example/**", lambda r: r.fulfill(status=404, body="no"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, cs); await pg.wait_for_timeout(600); return pg
    pg = await page(1440, caps()); E = pg.evaluate
    ap = await E(PIECE + "('Astral Plane')"); sun = await E(PIECE + "('Sun Box')")
    chk("Astral Plane - its text left-aligned on the left, its Matrix right of a 1 px line, the blue edge on its outer side (485)", ap, ap["align"] == ["flex-start", "left"] and ap["textLeft"] and ap["mx"] and ap["line"] == "1px rgb(203, 211, 220)" and ap["mxRightOfText"] and ap["mxByEdge"] and ap["edge"] == "4px rgb(31, 95, 168)")
    chk("Sun Box - no Matrix end, its text left-aligned", sun, not sun["mx"] and sun["align"] == ["flex-start", "left"] and sun["textLeft"])
    mb = await E(r"""(()=>{const c=%s('Moon Box'), r=c.getBoundingClientRect(), hf=c.querySelector('.cmhalf'), dh=c.querySelector('.cmdhalf'), tx=hf.querySelector('.cmtx'), sp=hf.querySelector('.cmspine'), H=hf.getBoundingClientRect(), D=dh.getBoundingClientRect(), S=sp.getBoundingClientRect(), T=tx.getBoundingClientRect(), b=getComputedStyle(c.querySelector('.cmdhalf'),'::after'), sunPt=getComputedStyle(%s('Sun Box').querySelector('.pt')), dpt=getComputedStyle(dh.querySelector('.pt')), dl=c.parentElement.querySelector('.cmdlv');
      return {halves: !!hf && !!dh, mxBetween: S.left>=T.right-1 && S.right<=D.left+1, half: H.width, role: !!tx.querySelector('.pt'), dtext: dh.innerText.trim(), dstyle: [dpt.fontSize, dpt.color, dpt.fontFamily]+''==[sunPt.fontSize, sunPt.color, sunPt.fontFamily]+'', bg: getComputedStyle(dh).backgroundColor, spine: b.width+' '+b.backgroundColor, spineRight: Math.abs(parseFloat(b.right))<=1.5, label: dl ? dl.innerText.trim() : null};})()""" % (CARD, CARD))
    chk("Moon Box - two halves, the supplied half's Matrix right of its text and left of the Deliverable half, no role", [mb["halves"], mb["mxBetween"], mb["role"]], mb["halves"] and mb["mxBetween"] and not mb["role"])
    chk("the supplied half as wide as Astral Plane's card and Sun Box's, within 1 px", [mb["half"], ap["w"], sun["w"]], abs(mb["half"] - ap["w"]) <= 1 and abs(mb["half"] - sun["w"]) <= 1)
    chk("the Deliverable half - only The Deliverable of this Deployment, in the role's style, white, a 7 px spine rgb(212, 167, 44) at the right edge, no arrow or label out of it", mb, mb["dtext"] == "The Deliverable of this Deployment" and mb["dstyle"] and mb["bg"] == "rgb(255, 255, 255)" and mb["spine"] == "7px rgb(212, 167, 44)" and mb["spineRight"] and mb["label"] is None)
    snap = await pg.locator("#view .cmcap.dsup").aria_snapshot(); l0 = snap.strip().splitlines()[0]
    nm0 = l0.split('"')[1] if '"' in l0 else l0
    chk("its accessible name: kind and name first, ending with the Deliverable of this Deployment", nm0, re.sub(r"^\W*(Done|To do)\s+", "", nm0.replace("''", "'")).startswith("Upstream Supplier's Moon Box") and nm0.rstrip().endswith(", the Deliverable of this Deployment"))
    t = await E(CONNECT); chk("every card reached by a connector receives it at its left edge", t, t == [])
    await E("capPick(0)"); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen").get_by_text("Native Capability: developed by the Deployer").click(); await pg.wait_for_timeout(200); await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E(r"""(()=>{const c=%s('Moon Box'), tx=c.querySelector('.cmtx'), b=getComputedStyle(c,'::before'), l=c.parentElement.querySelector('.cmdlv .lb'); return [c.classList.contains('dyel'), !c.querySelector('.cmdhalf'), getComputedStyle(c).backgroundColor, b.width+' '+b.backgroundColor, [...tx.children].filter(x=>!x.classList.contains('cmst')).map(x=>x.textContent), l ? l.innerText : null]})()""" % CARD)
    chk("Moon Box made Native - one piece in the yellow frame, The Deliverable of this Deployment under its name, no DELIVERABLE label", t, t == [True, True, "rgb(255, 255, 255)", "7px rgb(212, 167, 44)", ["Native Capability", "Moon Box", "The Deliverable of this Deployment"], None])
    await pg.close()
    pg = await page(1440, caps()); E = pg.evaluate; await pg.wait_for_timeout(700)
    lid = await E("(async()=>{S.deployment.ai_capabilities[0].part='Supplied as the Deliverable'; delete S.delivRoleSet; await store.save(S); return S.id})()")
    await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence('%s')" % lid); await pg.wait_for_timeout(900); await E("goId('map')"); await pg.wait_for_timeout(900)
    t = await E("[%s('Moon Box').querySelectorAll('.pt:not(.cmdhalf .pt)').length, S.deployment.ai_capabilities[0].part]" % CARD)
    chk("a licence stored with the role Supplied as the Deliverable - opens with the default role, on the yellow half only", t, t == [0, "The Deliverable of this Deployment"])
    await E("capPick(0)"); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmopen .cmohead .cmhf.pt').value"); chk("the open card's role field holds the default", t, t == "The Deliverable of this Deployment")
    await pg.locator("#view .cmopen .cmohead .cmhf.pt").fill("Ships the boxes"); await pg.locator("#view .cmopen .cmohead .cmhf.pt").fill(""); await pg.wait_for_timeout(100); await E("saveNow()"); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities[0].part === undefined || S.deployment.ai_capabilities[0].part === ''"); chk("after an edit it is saved empty", t, t is True)
    await pg.close()
    pg = await page(1440, caps()[1:]); E = pg.evaluate
    t = await E("[S.deployment.ai_capabilities[0].name, S.deployment.ai_capabilities[0].part]"); chk("a new Deliverable Capability starts with the default role", t, t == ["Moon Box", "The Deliverable of this Deployment"])
    await pg.close()
    pg = await page(420, caps()); E = pg.evaluate
    t = await E("(()=>{const c=%s('Moon Box'), H=c.querySelector('.cmhalf').getBoundingClientRect(), D=c.querySelector('.cmdhalf').getBoundingClientRect(), dh=getComputedStyle(c.querySelector('.cmdhalf')); return [D.top>=H.bottom-1, Math.abs(D.width-H.width)<=1, dh.borderTopWidth+' '+dh.borderTopColor, !!(%s('Astral Plane').querySelector('.cmspine'))]})()" % (CARD, CARD))
    chk("at 420 - the halves stack, the Deliverable half underneath at full width the Deliverable's gold band on its top (485); a piece keeps its Matrix end", t, t[:2] == [True, True] and t[2] == "5px rgb(201, 162, 39)" and t[3] is True)
    t = await E(CONNECT); chk("at 420 - connectors still arrive", t, t == [])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r356", "PASS" if ok else "FAIL")
asyncio.run(main())
