import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R365'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; S.partyMx={'https://anthropic.example/l':{matrix:mxNorm([{profile:'G',core:true}]),hand:true},'https://capgemini.example/l':{matrix:mxNorm([{profile:'R',core:true},{profile:'O',core:true,downstream:true}]),hand:true}}; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": True, "its_licence_page": "https://anthropic.example/l"}; A2 = {"name": "Anthropic", "has_own_licence": False, "its_licence_page": "https://anthropic.example/l"}
C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; C2 = {"name": "Capgemini", "related_party": True, "has_own_licence": True, "its_licence_page": "https://capgemini.example/l"}; O = {"name": "OpenAI", "has_own_licence": False}
def caps(moon_part=None):
  m = {"name": "Moon Box", "supplied": True, "supplier": dict(A)}
  if moon_part is not None: m["part"] = moon_part
  return [m, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A2)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
          {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C2)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
CARD = "(n=>[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard)')].find(x=>(x.querySelector('.cmtx>.nm')||x.querySelector('.nm')||{}).textContent===n))"
PIECE = r"""(n=>{const c=%s(n), r=c.getBoundingClientRect(), tx=c.querySelector('.cmtx'), sp=c.querySelector('.cmspine'), T=tx.getBoundingClientRect(), cs=getComputedStyle(tx), b=getComputedStyle(c,'::before');
  return {align: [cs.alignItems, cs.textAlign], textLeft: Math.round(T.left-r.left)<=2, mx: !!sp, line: sp ? getComputedStyle(sp).borderLeftWidth+' '+getComputedStyle(sp).borderLeftColor : null, mxRightOfText: sp ? sp.getBoundingClientRect().left>=T.right-1 : null, mxByEdge: sp ? r.right-sp.getBoundingClientRect().right<=4 : null, edge: b.width+' '+b.backgroundColor, w: r.width};})""" % CARD
CONNECT = r"""(()=>{const svg=document.querySelector('#view svg.cmlinks:not(.cmtop)'), o=svg.getBoundingClientRect(), bad=[]; svg.querySelectorAll('path.hd, path.dm').forEach(e=>{const t=e.dataset.to; if(t==='from'||t==='out') return; const c=document.querySelector('#view .cmcap[data-cap="'+t+'"]'); if(!c) return; const n=(e.getAttribute('d').match(/-?\d+(\.\d+)?/g)||[]).map(Number), tip=e.classList.contains('dm')?n[0]+5:n[2]; const narrow=getComputedStyle(document.querySelector('#view .cmd')).display!=='grid'; if(narrow){ if(e.classList.contains('hd')&&Math.abs(n[3]-(c.getBoundingClientRect().top-o.top))>1) bad.push(t); return; } if(Math.abs(tip-(c.getBoundingClientRect().left-o.left))>1) bad.push(t);}); return bad;})()"""
DL = "The Deliverable of this Deployment"
VIS = r"""(()=>{const c=%s('Moon Box'), dh=c.querySelector('.cmdhalf'), all=[...document.querySelectorAll('#view .cmd *')].filter(e=>e.children.length===0 && !e.closest('.cmvh') && e.offsetParent!==null && e.textContent.trim()==='%s'); return {half: dh ? dh.innerText.trim() : null, under: [...c.querySelectorAll('.cmtx>.pt')].map(x=>x.textContent), copies: all.length}})()""" % (CARD, "The Deliverable of this Deployment")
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
      await pg.evaluate(SETUP, cs); await pg.wait_for_timeout(700); return pg
    async def reload(pg):
      E = pg.evaluate; await E("saveNow()"); await pg.wait_for_timeout(300); lid = await E("S.id")
      await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence('%s')" % lid); await pg.wait_for_timeout(900); await E("goId('map')"); await pg.wait_for_timeout(700)
    pg = await page(1440, caps()[1:]); E = pg.evaluate
    t = await E("S.deployment.ai_capabilities[0].part"); chk("the Deliverable made an AI Capability - its role written as The Deliverable of this Deployment", t, t == DL)
    await E("capPick(0)"); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen").get_by_text("Upstream Supplier's: supplied").click(); await pg.wait_for_timeout(200)
    await E("capsOf()[0].supplier={name:'Anthropic',has_own_licence:false}; remember(); capClose()"); await pg.wait_for_timeout(400)
    t = await E(VIS); chk("supplied - the role on the yellow half, none under the name, no other copy visible", t, t == {"half": DL, "under": [], "copies": 1})
    await E("capPick(0)"); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen").get_by_text("Native Capability: developed by the Deployer").click(); await pg.wait_for_timeout(200); await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(VIS); chk("Native - the Deliverable's tile (512): no half, no role line", t, t == {"half": None, "under": [], "copies": 0})
    await E("capPick(0)"); await pg.wait_for_timeout(300); await pg.locator("#view .cmopen").get_by_text("Upstream Supplier's: supplied").click(); await pg.wait_for_timeout(200)
    await E("capsOf()[0].supplier={name:'Anthropic',has_own_licence:false}; remember(); draw()"); await pg.wait_for_timeout(300)
    f = pg.locator("#view .cmopen .cmohead .cmhf.pt"); await f.fill("Waters the plants"); await f.press("Tab"); await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(VIS); chk("the role changed to Waters the plants - on the yellow half", t, t["half"] == "Waters the plants" and t["copies"] == 0)
    await E("capPick(0)"); await pg.wait_for_timeout(300); f = pg.locator("#view .cmopen .cmohead .cmhf.pt"); await f.fill(""); await f.press("Tab"); await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(VIS); chk("cleared - the yellow half empty", t, t["half"] == "")
    await reload(pg); t = await E("[%s, (S.deployment.ai_capabilities[0].part||'')]" % VIS); chk("and after a reload", t, t[0]["half"] == "" and t[1] == "")
    await pg.close()
    for old, name in (("Supplied as the Deliverable", "Supplied as the Deliverable"), ("", "an empty role")):
      pg = await page(1440, caps()); E = pg.evaluate; await pg.wait_for_timeout(300)
      lid = await E("(async()=>{const c=S.deployment.ai_capabilities[0]; if (%s) c.part=%s; else delete c.part; delete S.delivRoleSet; await store.save(S); return S.id})()" % (json.dumps(bool(old)), json.dumps(old)))
      await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence('%s')" % lid); await pg.wait_for_timeout(900); await E("goId('map')"); await pg.wait_for_timeout(700)
      t = await E("[S.deployment.ai_capabilities[0].part, S.delivRoleSet]"); chk("a stored licence with %s and no flag - opens with the default, once" % name, t, t == [DL, True])
      await E("capPick(0)"); await pg.wait_for_timeout(300); f = pg.locator("#view .cmopen .cmohead .cmhf.pt"); await f.fill(""); await f.press("Tab"); await E("capClose()"); await pg.wait_for_timeout(300)
      await reload(pg); t = await E("S.deployment.ai_capabilities[0].part || ''"); chk("  then cleared - stays cleared after a reload", t, t == "")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r365", "PASS" if ok else "FAIL")
asyncio.run(main())
