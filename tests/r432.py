import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421
SHOT = os.environ.get("SHOT432")
MARK = "(()=>{const s=S.deployment.ai_capabilities[2].supplier, k=partyKey(s); S.partyMx=S.partyMx||{}; S.partyMx[k]=S.partyMx[k]||{matrix:mxNorm([])}; S.partyMx[k].matrix.O.downstream=true; syncUpRR(); remember(); S.at='map'; draw()})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r421.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
    await E(MARK); await pg.wait_for_timeout(600)
    t = await E("JSON.stringify(S.deployment.requirements_received)"); chk("Anthropic's Matrix marks Openness downstream: the entry is made and kept", t, t == '[{"profile":"O","set_by":"Anthropic","position":"upstream supplier"}]')
    t = await E("document.querySelector('#steps button[data-step=map]').closest('li').className.split(' ').filter(c=>['done','inq'].includes(c))"); chk("the Component Map's segment plain done", t, t == ["done"])
    t = await E("[...document.querySelectorAll('#view p')].map(p=>p.textContent.trim()).filter(t=>/needed here|looks complete/.test(t))"); chk("the foot: This step looks complete.", t, t == ["This step looks complete."])
    t = await E("[allMissing().filter(x=>x[0]==='map'), todoItems().filter(x=>x[0]==='map'), allMissing().some(x=>/the date it runs from/.test(x[1]))]"); chk("no item for the map in To do, none asking the date anywhere", t, t == [[], [], False])
    await E("openTodo()"); await pg.wait_for_timeout(400)
    t = await E("(document.querySelector('#todo')||{}).innerText||''"); chk("the To do list does not name it", "date it runs from" in t, "date it runs from" not in t)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400)
    if SHOT: await E("window.scrollTo(0,0)"); await pg.screenshot(path=SHOT + "/432 - built, the map complete, 1440.png")
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r432", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
