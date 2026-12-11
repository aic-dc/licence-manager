import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); S.decl.entries.deliverable='Flowers'; S.decl.entries.published_at={domain:'flowers.example', page:'https://flowers.example/aic-dc/8owers'}; draw();}""")
    await pg.wait_for_timeout(300); ok = True
    L = await pg.evaluate("[...document.querySelectorAll('#view p.publine')].map(p=>p.textContent)"); print("the publishing lines:", L)
    ok &= L == ["This licence name will be published on the licence page."]
    t = await pg.evaluate("document.getElementById('view').textContent")
    await pg.evaluate("goId('deployer')"); await pg.wait_for_timeout(300)
    L2 = await pg.evaluate("[...document.querySelectorAll('#view p.publine')].map(p=>p.textContent)"); print("the Deployer's publishing line:", L2); ok &= L2 == ["Both will be published on the licence page."]
    t = t + await pg.evaluate("document.getElementById('view').textContent"); await pg.evaluate("goId('caps'); document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(300)
    t = t + await pg.evaluate("document.getElementById('view').textContent"); await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(300)
    c = ["Legal form of the Deployer, and registration number where it has one" in t, "One offering, or one family of offerings. The name of the Deliverable becomes the name of the licence." in t, t.count("any automated computation") == 1 and "It may be a model you run, a service you buy, or a feature inside a product." in t, await pg.evaluate("!document.querySelector('#view .f.wide details.more')")]
    print("legal form label, Deliverable help, AI Capability once in three sentences, no More:", c); ok &= all(c)
    await pg.evaluate("S.aiAtWork=false; draw(); goId('agree'); goId('caps')"); await pg.wait_for_timeout(400)
    s = await pg.evaluate("""(()=>{const b=document.querySelector('#view details.sec[data-mk$="/ai"]'), st=b.querySelector('summary .st'), seg=document.querySelector('#steps li.blocked button[aria-current=step] .n'), foot=document.querySelector('#view .nav .dst');
      return [b.open, st.textContent, getComputedStyle(st).color, getComputedStyle(b).borderLeftColor, seg?getComputedStyle(seg).backgroundColor:null, foot.textContent.trim(), b.querySelectorAll('.stopbox button').length, getComputedStyle(document.querySelector('#steps li.blocked button[aria-current=step] .t'),'::before').content, getComputedStyle(foot.querySelector('p')).color]})()""")
    print("No: box open, status, its colour, spine, the bar's segment, the foot, buttons:", s)
    ok &= s[:7] == [False, "No licence", "rgb(138, 83, 0)", "rgb(183, 204, 226)", "rgb(227, 227, 222)", "As answered under AI Capability, this step cannot lead to a licence.", 0] and s[7] == "none" and s[8] == "rgb(154, 91, 19)"
    w = await pg.evaluate("(()=>{const m=document.querySelectorAll('#steps li.grp .gwarn'); return [m.length, m[0] && m[0].closest('li').firstChild.textContent.trim(), m[0] && m[0].querySelector('.lockcard').textContent]})()")
    print("the warning after the group's name, its card:", w); ok &= w[0] == 1 and w[1] == "Deployment" and "no licence can be issued" in (w[2] or "")
    await pg.evaluate("goId('agree')"); await pg.wait_for_timeout(200); await pg.evaluate("document.querySelector('#steps .gwarn .lk').click()"); await pg.wait_for_timeout(400)
    g = await pg.evaluate("[S.at, document.querySelector('#view details.sec[data-mk$=\"/ai\"]').open]"); print("the card's link goes to:", g); ok &= g == ["caps", True]
    print("errors:", errs); print("r235", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
