import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT424")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R424'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm([{profile:'O',core:true}])}}, {name:'Claude', part:'Writes the replies', supplied:true, supplier:{name:'Anthropic', has_own_licence:false}}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='map'; draw();}"""
DOTS = "[...document.querySelectorAll('#view .rqdot')].map(d=>{const c=d.previousElementSibling, r=d.getBoundingClientRect(), q=c.getBoundingClientRect(); return [c.tagName.toLowerCase()+'.'+[...c.classList].join('.'), Math.round(r.left-q.left), Math.round(q.right-r.right), Math.round((r.top+r.height/2)-(q.top+q.height/2))]})"
LOOK = "(()=>{const d=document.querySelector('#view .rqdot'), m=document.querySelector('#view .cmst.missing'); const a=getComputedStyle(d,'::before'), b=getComputedStyle(m,'::before'); return [[a.content, a.color, a.fontSize], [b.content, b.color, b.fontSize]]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
      await E("capSel=1; draw()"); await pg.wait_for_timeout(1200)
      t = await E(DOTS); u = await E("(()=>{const i=[...document.querySelectorAll('#view .cmopen input')].find(x=>/Licence Page/.test(x.getAttribute('aria-label')||'')); return i ? [i.value, !!(i.nextElementSibling && i.nextElementSibling.matches('.rqdot'))] : null})()")
      chk("%d - the open Chat GPT card, its role empty: one dot, inside the role field's right edge, level; none at the empty URL" % w, [t, u], len(t) == 1 and t[0][0] == "textarea.cmhf.pt" and 8 <= t[0][2] <= 16 and abs(t[0][3]) <= 1 and u and u[0] == "" and u[1] is False)
      t = await E(LOOK); chk("%d - the dot is the To do mark's: glyph, colour, size" % w, t, t[0] == t[1])
      t = await E("document.querySelector('#view .cmopen .cmst').textContent"); chk("%d - the card To do" % w, t, t == "To do")
      if SHOT: await pg.screenshot(path=SHOT + "/424 - built, the role empty, %d.png" % w, clip=await E("(()=>{const r=document.querySelector('#view .cmopen').getBoundingClientRect(); return {x:Math.max(0,r.left-10), y:Math.max(0,r.top-10), width:Math.min(r.width+20, innerWidth), height:Math.min(r.height+20, 900)}})()"))
      await pg.locator("#view .cmopen .cmhf.pt").type("Answers the public"); await pg.wait_for_timeout(500)
      t = await E("[document.querySelectorAll('#view .rqdot').length, document.querySelector('#view .cmopen .cmst').textContent]"); chk("%d - a role typed: the dot goes, the card Done" % w, t, t == [0, "Done"])
      # an open Supplier box without its Related Party answer
      await E("capSel=null; supSel=supKey(S.deployment.ai_capabilities[2].supplier); draw()"); await pg.wait_for_timeout(1200)
      t = await E(DOTS); chk("%d - the open Supplier box without its Related Party answer: the dot after its yes/no" % w, t, len(t) == 1 and t[0][0] == "div.seg" and t[0][1] > 0 and abs(t[0][3]) <= 1)
      if SHOT: await pg.screenshot(path=SHOT + "/424 - built, the Related Party unanswered, %d.png" % w, clip=await E("(()=>{const r=document.querySelector('#view .cmsupopen').getBoundingClientRect(); return {x:Math.max(0,r.left-10), y:Math.max(0,r.top-10), width:Math.min(r.width+20, innerWidth), height:Math.min(r.height+20, 900)}})()"))
      t = await E(LOOK.replace("document.querySelector('#view .cmst.missing')", "document.querySelector('#view .cmst.missing')")); chk("%d - the same mark" % w, t, t[0] == t[1])
      await pg.locator("#view .cmsupopen .cmsoq .seg button", has_text="no").click(); await pg.wait_for_timeout(600)
      t = await E("document.querySelectorAll('#view .rqdot').length"); chk("%d - answered: no dot" % w, t, t == 0)
      # an agreement's box: its name, its dealing and the reference
      await E("supSel=null; S.at='agree'; S.deployment.supply_agreements=[{}]; cdSel=0; draw()"); await pg.wait_for_timeout(900)
      t = await E(DOTS); chk("%d - a new agreement: the name, the dealing, the reference (the kind optional)" % w, [x[0] for x in t], [x[0] for x in t] == ["textarea.cdin.cd-form", "textarea.cdin.cd-dealing", "div.seg"])
      # a schema step: the Deployer, its legal name emptied
      await E("cdSel=null; S.decl.entries.deployer.legal_name=''; delete S.decl.entries.deployer.legal_name; S.at='deployer'; draw(); document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(700)
      t = await E(DOTS); chk("%d - the Deployer's step: a dot at the empty legal name" % w, t, len(t) >= 1 and all(8 <= x[2] <= 16 for x in t if x[0].startswith(("input", "textarea"))))
      t = await E("document.querySelectorAll('#view .need.dot').length"); chk("%d - no dot by the label" % w, t, t == 0)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r424", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
