import asyncio, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOTS = _os.path.join(_T, "shots")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R352'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=[]; remember(); gateMoved(); goId('map');}"""

# Every connector on the map, read against the boxes it joins; a list of what is wrong.
CHECK = r"""(()=>{const d=document.querySelector('#view .cmd'), bad=[]; if(!d) return ['no map'];
const svg=d.querySelector('svg.cmlinks:not(.cmtop)'), S0=svg.getBoundingClientRect(), narrow=getComputedStyle(d).display!=='grid';
const R=e=>e.getBoundingClientRect(), vis=e=>{const r=R(e); return r.width>0&&r.height>0&&!e.closest('.cmghost')};
const pts=dd=>{const t=dd.match(/[MLHVZz]|-?\d+(\.\d+)?/g)||[], o=[]; let c='M', x=0, y=0, i=0; while(i<t.length){ if(/[MLHVZz]/.test(t[i])){ c=t[i++]; continue; } if(c==='H'){ x=+t[i++]; } else if(c==='V'){ y=+t[i++]; } else { x=+t[i++]; y=+t[i++]; } o.push([x,y]); } return o;};
const head=R(d.querySelector('.cmhead')), headB=head.bottom-S0.top;
if(document.querySelector('#view .cmghost')) bad.push('a ghost remains');
const open=d.querySelector('.cmopencard:not(.cmghost)'), openI=open?open.dataset.open:null;
const boxes=[...d.querySelectorAll('.cmsup[data-sup]')].filter(vis);
const keys=boxes.map(b=>b.dataset.sup); if(new Set(keys).size!==keys.length) bad.push('two boxes for one Supplier: '+keys.join(','));
const tops=[...d.querySelectorAll('svg.cmtop')], lines=[...svg.querySelectorAll('path.ln')].concat(...tops.map(t=>[...t.querySelectorAll('path.ln')]).flat()).filter(l=>!(open&&l.parentNode.classList.contains('cmtop')&&l.dataset.to===openI)), ends=[...svg.querySelectorAll('path.hd, path.dm')].concat(...tops.map(t=>[...t.querySelectorAll('path.hd, path.dm')]));
boxes.forEach(b=>{const k=b.dataset.sup, r=R(b), rp=b.dataset.rp==='1', mine=[...d.querySelectorAll('.cmcap[data-sup]:not(.cmopencard)')].filter(c=>c.dataset.sup===k&&vis(c));
  const ls=lines.filter(l=>l.dataset.sup===k);
  if(narrow) mine.sort((a,b)=>R(a).top-R(b).top); const tr=narrow&&mine.length&&!!mine[0].closest('.cmtrunk'), tu=tr&&!mine.some(c=>R(c).top+R(c).height/2>r.bottom);
  if(!mine.length){ if(ls.length) bad.push(k+': a line with no card'); return; }
  if(ls.length!==1){ bad.push(k+': '+ls.length+' lines'); return; }
  const p0=pts(ls[0].getAttribute('d'))[0], ex=tr?r.left+12-S0.left:narrow?r.left+r.width/2-S0.left:r.right-S0.left+(rp?8:0), ey=tu?r.top-S0.top-(rp?8:0):narrow?r.bottom-S0.top+(rp?8:0):r.top+r.height/2-S0.top;
  if(Math.abs(p0[0]-ex)>1||Math.abs(p0[1]-ey)>1) bad.push(k+': starts at '+p0+' not '+[Math.round(ex),Math.round(ey)]);
  const to=ls[0].dataset.to.split(' ');
  to.forEach(t=>{const c=d.querySelector('.cmcap[data-cap="'+t+'"]:not(.cmopencard):not(.cmghost)'); if(!c||c.dataset.sup!==k) bad.push(k+': ends at card '+t+' of '+(c?c.dataset.sup:'none'));});
  (narrow&&!tr?mine.slice(0,1):mine).forEach(c=>{const t=c.dataset.cap, q=R(c), es=ends.filter(e=>e.dataset.to===t); if(es.length!==1){ bad.push(k+': card '+t+' gets '+es.length+' ends'); return; }
    const e=es[0], ps=pts(e.getAttribute('d')), tip=e.classList.contains('dm')?[ps[0][0]+5,ps[0][1]]:ps[1];
    const tx=narrow&&!tr?null:q.left-S0.left, ty=narrow&&!tr?q.top-S0.top:q.top+q.height/2-S0.top;
    if((tx!==null&&Math.abs(tip[0]-tx)>1)||Math.abs(tip[1]-ty)>1) bad.push(k+': card '+t+' end at '+tip+' not '+[tx===null?'-':Math.round(tx),Math.round(ty)]);});});
const dv=d.querySelector('.cmmid.isdeliv:not(.cmopen)'); if(dv&&lines.filter(l=>l.dataset.to==='out').length!==0) bad.push("the Deliverable's arrow: "+lines.filter(l=>l.dataset.to==='out').length+' drawn');
lines.forEach(l=>{ if(l.dataset.to==='out') return; pts(l.getAttribute('d')).forEach(p=>{ if(p[1]<headB-0.5||p[0]<-0.5||p[0]>S0.width+0.5||p[1]>S0.height+0.5) bad.push((l.dataset.sup||'?')+': a point at '+p+' outside the drawing or above its head'); }); });
return bad;})()"""

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def run(width, motion, tag):
      nonlocal ok
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      pg.on("dialog", lambda dl: asyncio.ensure_future(dl.accept()))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://*.example/**", lambda r: r.fulfill(status=404, body="no"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP); await pg.wait_for_timeout(500)
      E = pg.evaluate; problems = []
      async def settle():
        for _ in range(100):
          if not await E("document.getAnimations().some(a=>a.playState==='running' && a.effect && a.effect.getTiming().iterations!==Infinity)"): break
          await pg.wait_for_timeout(50)
        await pg.wait_for_timeout(120)
      async def look(step):
        await settle(); bad = await E(CHECK)
        if bad: problems.append((step, bad[:4]))
      async def add():
        await pg.get_by_role("button", name="+ Add an AI Capability").click(); await settle()
      async def name(n, role):
        await pg.locator("#view .cmopen .cmohead .cmhf.nm").fill(n); await pg.locator("#view .cmopen .cmohead .cmhf.pt").fill(role)
      async def upstream():
        await pg.locator("#view .cmopen").get_by_text("Upstream Supplier's: supplied by a party external to the Deployer").click(); await pg.wait_for_timeout(150)
      async def new_sup(n, rp):
        await pg.locator("#view .cmopen select.cmwho").select_option("__new"); await pg.wait_for_timeout(250)
        await pg.locator("#view .cmnewbox .cmnewname").fill(n); await pg.locator("#view .cmnewbox .cmnewname").press("Tab"); await pg.wait_for_timeout(150)
        await pg.locator("#view .cmnewbox").get_by_role("button", name="yes" if rp else "no").click(); await pg.wait_for_timeout(200)
      async def pick_sup(n):
        await pg.locator("#view .cmopen select.cmwho").select_option(label=n); await pg.wait_for_timeout(250)
      async def licence(url, marks):
        await pg.locator("#view .cmopen .cmlicq").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(200)
        f = pg.locator("#view .cmopen .cmurl").locator("input, textarea").first; await f.fill(url); await f.press("Tab"); await pg.wait_for_timeout(300)
        for m in marks:
          await pg.locator("#view .cmopen .matrix.hand button").nth(m).click(); await pg.wait_for_timeout(120)
      async def close(how):
        if how == "click": await pg.locator("#view .cmopen .cmclose").click()
        elif how == "Escape": await pg.keyboard.press("Escape")
        else:
          await pg.locator("#view .cmveil").click(position={"x": 6, "y": 6})
        await settle()
      # The sample map, built by the page's own controls
      await E("capPick(0)"); await settle(); await upstream(); await new_sup("Anthropic", False); await licence("https://anthropic.example/licence", [1, 7]); await close("click")
      await add(); await name("Sun Box", "Lights the yard"); await upstream(); await pick_sup("Anthropic"); await close("click")
      await add(); await name("Control Plane", "Runs the fleet"); await upstream(); await new_sup("Capgemini", True); await close("click")
      await add(); await name("Astral Plane", "Plans the routes"); await upstream(); await pick_sup("Capgemini"); await licence("https://capgemini.example/licence", [1]); await close("click")
      await add(); await name("Chat GPT", "Answers the public"); await upstream(); await new_sup("OpenAI", False); await close("click")
      await add(); await name("Trash Sorter", "Sorts the waste"); await pg.locator("#view .cmopen").get_by_text("Native Capability: developed by the Deployer").click(); await close("click")
      t = await E("[capsOf().map(c=>c.name+'|'+(c.supplied===true?c.supplier.name+(c.supplier.related_party?'*':''):c.supplied===false?'native':'?')), !!S.delivCap]")
      chk(tag + " - the sample map built: six Capabilities, three Suppliers, Capgemini a Related Party, Moon Box the Deliverable", t, t == [["Moon Box|Anthropic", "Sun Box|Anthropic", "Control Plane|Capgemini*", "Astral Plane|Capgemini*", "Chat GPT|OpenAI", "Trash Sorter|native"], True])
      await look("built")
      hows = ["click", "Escape", "veil"]
      for i in range(6):
        await pg.locator('#view .cmcap[data-cap="%d"]' % i).click(); await look("card %d open" % i)
        await close(hows[i % 3]); await look("card %d closed by %s" % (i, hows[i % 3]))
        if tag == "1440" and i == 3: await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r352-capgemini-closed.png"))
      await pg.locator('#view .cmcap[data-cap="2"]').click(); await settle()
      await pick_sup("Anthropic"); await look("Control Plane given to Anthropic")
      await pick_sup("Capgemini"); await look("Control Plane given back to Capgemini")
      await close("Escape"); await look("Control Plane closed")
      await add(); await name("Nova Grid", "Balances the load"); await upstream(); await new_sup("Nova Labs", True); await look("a new Supplier, open"); await close("click"); await look("a new Supplier, closed")
      await add(); await close("Escape"); await look("an unnamed Capability closed")
      n = await E("capsOf().length"); nv = await E("capsOf().findIndex(c=>c.name==='Nova Grid')")
      await pg.locator('#view .cmcap[data-cap="%d"]' % nv).click(); await settle()
      await pg.locator("#view .cmopen .cmrm button").click(); await pg.wait_for_timeout(200)
      if await E("!!document.querySelector('#view .cmopen .cmrm button')"): await pg.locator("#view .cmopen .cmrm button").click()
      await look("Nova Grid removed")
      t = await E("[capsOf().length, capsOf().some(c=>c.name==='Nova Grid')]"); chk(tag + " - removed", t, t == [n - 1, False])
      await pg.locator('#view .cmd .cmsup[data-sup="capgemini"]').click(); await settle()
      ed = pg.locator("#view .cmsupopen .cmsoq", has_text="Related Party")
      await ed.get_by_role("button", name="no").click(); await look("Capgemini no longer a Related Party")
      t = await E("document.querySelector('#view .cmd .cmsup[data-sup=\"capgemini\"]').dataset.rp||''"); chk(tag + " - Related Party off", t, t != "1")
      await pg.locator("#view .cmsupopen .cmsoq", has_text="Related Party").get_by_role("button", name="yes").click(); await look("Capgemini a Related Party again")
      await pg.keyboard.press("Escape"); await look("Capgemini closed")
      if tag == "1440": await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r352-after-the-sequence.png"))
      chk(tag + " - after every step: one line from each Supplier's edge and centre, one end at each of its cards, none to another Supplier's card, nothing above the head or outside, no ghost left", problems, not problems)
      await pg.close()
    await run(1440, "no-preference", "1440")
    await run(420, "no-preference", "420")
    await run(1440, "reduce", "1440, reduced motion")
    print("errors:", errs); ok &= not errs
    print("r352", "PASS" if ok else "FAIL")
asyncio.run(main())
