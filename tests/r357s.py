import asyncio, json, base64, re, time, sys
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
FIX = _os.path.join(_T, "fixtures", "357")
CHECK = re.search(r'CHECK = r"""(.*?)"""', open(_os.path.join(_T, "r352.py")).read(), re.S).group(1)
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R357S'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
AN = "https://anthropic.example/aic-dc/moon-box"; CG = "https://capgemini.example/aic-dc/astral-plane"
def sample():
  A = lambda **k: dict({"name": "Anthropic", "related_party": False}, **k); C = lambda **k: dict({"name": "Capgemini", "related_party": True}, **k)
  return [{"name": "Moon Box", "supplied": True, "supplier": A(has_own_licence=True, its_licence_page=AN)}, {"name": "Sun Box", "supplied": True, "supplier": A(has_own_licence=False)},
          {"name": "Control Plane", "supplied": True, "supplier": C(has_own_licence=False)}, {"name": "Astral Plane", "supplied": True, "supplier": C(has_own_licence=True, its_licence_page=CG)},
          {"name": "Chat GPT", "supplied": True, "supplier": {"name": "OpenAI", "related_party": False, "has_own_licence": False}}, {"name": "Trash Sorter", "supplied": False}]
NAMES = [c["name"] for c in sample()]
PREVIEW = """(()=>{const p=document.querySelector('#view .cmsheet'); if(!p) return null; const sw=p.querySelector('.cmshread label'); return {head: p.querySelector('.cmshh').textContent, notes: [...p.querySelectorAll('.cmshu')].map(e=>e.textContent), rows: [...p.querySelectorAll('tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.trim())), red: [...p.querySelectorAll('td.st .bad')].map(e=>getComputedStyle(e).color), sw: sw ? sw.innerText.trim() : null, buttons: [...p.querySelectorAll('.cmshbar button')].map(b=>b.textContent), made: p.querySelectorAll('tbody img, tbody script, tbody a, tbody iframe').length, spill: [...p.querySelectorAll('td .cmcl')].filter(e=>e.getBoundingClientRect().right>e.closest('td').getBoundingClientRect().right+1||e.scrollWidth>e.clientWidth+1).length};})()"""
STORED = "(async()=>{for(let i=0;i<40&&savePending;i++) await new Promise(r=>setTimeout(r,100)); return await (await store.read(S.id, WORK)).text();})()"
DT = """async (b64s) => { const dt = new DataTransfer(); for (const [b, name] of b64s) { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); dt.items.add(new File([u], name)); } return dt; }"""
def row(pv, name):
  for r in pv["rows"]:
    if r[0] == name: return r
  return None
def st(pv, name): r = row(pv, name); return r[5] if r else None
def caps_by(caps): return {c.get("name", ""): c for c in caps}
SAME = lambda pv: pv["head"] == "6 rows: nothing to change" and pv["buttons"] == ["Close"] and all(r[5] == "No change" for r in pv["rows"]) and [r[0] for r in pv["rows"]] == NAMES
RED = "rgb(180, 35, 24)"
EXPECT = {
  "01": (SAME, None), "02": (SAME, None), "03": (SAME, None), "12": (SAME, None), "20": (SAME, None), "23": (SAME, None), "29": (SAME, None),
  "04": (lambda pv: SAME(pv) and pv["notes"] == ["Owner, Monthly cost and Notes are not read."], None),
  "05": (lambda pv: pv["head"] == "3 rows: 2 to add" and st(pv, "Moon Box") == "No change" and st(pv, "Vector Store") == "New" and row(pv, "Vector Store")[2] == "Pinecone (new Supplier)" and st(pv, "Route Planner") == "New",
         lambda cs: cs["Vector Store"]["supplier"]["name"] == "Pinecone" and cs["Vector Store"]["part"] == "stores embeddings" and cs["Route Planner"]["supplied"] is False and cs["Moon Box"]["supplier"]["its_licence_page"] == AN),
  "06": (lambda pv: pv["head"] == "8 rows: 8 to add; 2 have a gap" and [row(pv, "YN %d" % i)[3:5] for i in range(8)] == [["yes", "yes"], ["yes", "yes"], ["yes", "yes"], ["ja", "oui"], ["no", "no"], ["no", "no"], ["n/a", "?"], ["yes", "no"]]
         and st(pv, "YN 3") == "Is the Supplier a Related Party? not understood: added as unanswered\nHas the Supplier issued an AIC-DC licence for it? not understood: added as unanswered" and st(pv, "YN 6").count("not understood") == 2,
         lambda cs: [(cs["YN %d" % i]["supplier"].get("related_party"), cs["YN %d" % i]["supplier"].get("has_own_licence")) for i in range(8)] == [(True, True), (True, True), (True, True), (None, None), (False, False), (False, False), (None, None), (True, False)]),
  "07": (lambda pv: pv["head"] == "10 rows: 10 to add; 2 have a gap" and [row(pv, "Where %d" % i)[1] for i in range(6)] == ["Native Capability"] * 2 + ["Upstream Supplier's"] * 4 and st(pv, "Where 6").startswith("Where does it come from? not understood") and st(pv, "Where 7").startswith("Where does it come from? not understood") and st(pv, "Where 8") == "New" and st(pv, "Where 9") == "New",
         lambda cs: [cs["Where %d" % i].get("supplied") for i in range(10)] == [False, False, True, True, True, True, None, None, None, None]),
  "08": (lambda pv: pv["head"] == "4 rows: 4 to add; 1 has a gap" and row(pv, "42") and row(pv, "3.14159") and st(pv, "") == "AI Capability is a formula without a value: added without a name",
         lambda cs: cs["Dated"]["part"] == "2026-12-13" and cs["42"]["part"] == "answer" and cs["3.14159"]["part"] == "pi" and cs[""]["part"] == "a formula with no stored value"),
  "09": (lambda pv: pv["head"] == "4 rows: 4 to add" and [row(pv, "Cap " + x)[1:4] for x in "ABC"] == [["Upstream Supplier's", "Merged Corp (new Supplier)", "no"], ["Upstream Supplier's", "Merged Corp", "no"], ["Upstream Supplier's", "Merged Corp", "no"]],
         lambda cs: all(cs["Cap " + x]["supplier"] == {"name": "Merged Corp", "related_party": False, "has_own_licence": False} for x in "A") and all(cs["Cap " + x]["supplier"]["name"] == "Merged Corp" and cs["Cap " + x]["supplier"].get("related_party") is False for x in "BC") and cs["Cap D"]["supplied"] is False),
  "10": (lambda pv: pv["head"] == "4 rows: 1 to add, 1 to update" and st(pv, "vector store") == "A repeat of vector store: not taken" and st(pv, "Chat GPT") == "No change" and row(pv, "Chat GPT")[2] == "OpenAI" and st(pv, "SUN BOX") == "Updates: its role",
         lambda cs: cs["Sun Box"].get("part") == "new role from a shouting row" and cs["Sun Box"]["supplier"] == {"name": "Anthropic", "related_party": False, "has_own_licence": False} and cs["Chat GPT"]["supplier"]["name"] == "OpenAI" and cs["Vector Store"]["part"] == "first"),
  "11": (lambda pv: pv["head"] == "2 rows: 1 to add" and "the map's answer stands" in st(pv, "Speech Gateway") and st(pv, "Speech Gateway").startswith("New") and "the map's answer stands" in st(pv, "Control Plane") and row(pv, "Speech Gateway")[3] == "no",
         lambda cs: cs["Speech Gateway"]["supplier"]["name"] == "Capgemini" and cs["Speech Gateway"]["supplier"]["related_party"] is True and cs["Control Plane"]["supplier"]["related_party"] is True and cs["Astral Plane"]["supplier"]["related_party"] is True),
  "13": (lambda pv: pv["head"] == "2000 rows: 2000 to add" and len(pv["rows"]) == 2000, lambda cs: len(cs) == 2006),
  "14": (lambda pv: pv["head"] == "2 rows: 2 to add" and pv["spill"] == 0, lambda cs: len(cs["N" * 500]["part"]) == 32767 and len(cs["Short"]["supplier"]["name"]) == 1000),
  "15": (lambda pv: pv["head"] == "6 rows: 6 to add; 1 has a gap" and pv["made"] == 0 and row(pv, "<img src=x onerror=alert(1)>") and row(pv, "+cmd|' /C calc'!A0") and row(pv, "@SUM(1+1)") and row(pv, "-2+3") and row(pv, "Fine")[2] == '"Quoted" & <Co> (new Supplier)' and "formula without a value" in st(pv, ""),
         lambda cs: cs["<img src=x onerror=alert(1)>"]["part"] == "<script>alert(2)</script>" and cs[""]["part"] == "formula as a name"),
  "21": (lambda pv: pv["head"] == "2 rows: 2 to add" and row(pv, 'Parser, the "good" one')[2] == "Acme, Inc. (new Supplier)",
         lambda cs: cs['Parser, the "good" one']["part"] == "reads files,\nsplits lines" and cs['Parser, the "good" one']["supplier"]["name"] == "Acme, Inc."),
  "22": (lambda pv: pv["head"] == "2 rows: 2 to add" and pv["notes"] == ["This file is not UTF-8: it was read as Windows-1252."] and row(pv, "Modèle de vision")[2] == "Société Générale (new Supplier)" and row(pv, "Größe"),
         lambda cs: cs["Modèle de vision"]["supplier"]["name"] == "Société Générale" and "Größe" in cs),
  "24": (lambda pv: pv["head"] == "3 rows: 3 to add" and row(pv, "نموذج الرؤية") and row(pv, "视觉模型 🛰️") and row(pv, "Z̴̧̛͓̖a̷̡̛l̵̢g̸̨o̶") and pv["spill"] == 0,
         lambda cs: cs["نموذج الرؤية"]["supplier"]["name"] == "شركة السحاب" and cs["视觉模型 🛰️"]["supplier"]["name"] == "云 🌩️"),
  "25": (lambda pv: pv["head"] == "7 rows: 7 to add; 4 have a gap" and pv["sw"] == "Read the Licence Pages now (2)" and row(pv, "U1")[4] == "yes\nhttps://licence.example.com" and all(st(pv, u).endswith("URL of the Licence Page is not an http or https address: not stored") for u in ("U2", "U3", "U4", "U7")) and st(pv, "U6") == "New\nThe Licence Page kept: an address where the licence answer is no",
         lambda cs: cs["U1"]["supplier"]["its_licence_page"] == "https://licence.example.com" and all("its_licence_page" not in cs[u]["supplier"] for u in ("U2", "U3", "U4", "U7")) and len(cs["U5"]["supplier"]["its_licence_page"]) > 2000 and cs["U6"]["supplier"]["its_licence_page"] == "https://nolicence.example/l"),
  "26": (lambda pv: pv["head"] == "2 rows: 1 to update" and st(pv, "moon box") == "Updates: its role" and st(pv, "Moon Box") == "A repeat of Moon Box: not taken",
         lambda cs: cs["Moon Box"]["part"] == "renamed in lower case?" and cs["Moon Box"]["supplied"] is True and "moon box" not in cs),
  "27": (lambda pv: pv["head"] == "1 row: 1 to add" and st(pv, "Native With Supplier") == "New\nThe Supplier's cells are not read: a Native Capability has no Supplier" and row(pv, "Native With Supplier")[2:5] == ["", "", ""],
         lambda cs: cs["Native With Supplier"] == {"name": "Native With Supplier", "supplied": False}),
  "28": (lambda pv: pv["head"] == "7 rows: 1 to add" and st(pv, "Hidden One") == "New\nhidden in the sheet" and st(pv, "Moon Box") == "No change", lambda cs: cs["Hidden One"]["supplied"] is False),
  "30": (lambda pv: pv["head"] == "2 rows: 2 to add" and st(pv, "Self-Ref") == "New" and st(pv, "Loop") == "New\nIs the Supplier a Related Party? yes, but the map says no for Anthropic: the map's answer stands",
         lambda cs: cs["Self-Ref"]["supplier"]["name"] == "Self-Ref" and cs["Loop"]["supplier"]["related_party"] is False and cs["Moon Box"]["supplier"]["related_party"] is False),
}
TOAST = {"16": "There are no rows to read in this file.", "17": "There are no rows to read in this file.", "18": "This file could not be read as a spreadsheet (.xlsx or .csv).", "19": "This file could not be read as a spreadsheet (.xlsx or .csv)."}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; dialogs = []; reqs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 600 else str(got)[:600] + "…"); ok &= bool(cond)
      if not cond: print("  -> not as expected")
    pg = await b.new_page(viewport={"width": 1440, "height": 1500}, reduced_motion="reduce", accept_downloads=True); E = pg.evaluate
    pg.on("pageerror", lambda e: errs.append(str(e)[:300])); pg.on("dialog", lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    async def ex(r): reqs.append(r.request.url); await r.fulfill(status=404, body="no")
    await pg.route("**/*", lambda r: asyncio.ensure_future(ex(r)) if "localhost:9" not in r.request.url else asyncio.ensure_future(r.fallback()))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
    await E(SETUP, sample()); await pg.wait_for_timeout(600)
    async def reset():
      await E("async(c)=>{cmSheet=null; S.deployment.ai_capabilities=c; draw(); await saveNow();}", sample()); await pg.wait_for_timeout(200)
    async def drop(fn):
      data = open(_os.path.join(FIX, fn), "rb").read(); dt = await pg.evaluate_handle(DT, [[base64.b64encode(data).decode(), fn]])
      await E("(()=>{const t=document.getElementById('toast'); t.textContent=''; t.classList.remove('on');})()")
      t0 = time.time(); await pg.dispatch_event("#view .cmaddrow", "drop", {"dataTransfer": dt})
      for _ in range(300):
        if await E("!!document.querySelector('#view .cmsheet') || document.getElementById('toast').classList.contains('on')"): break
        await pg.wait_for_timeout(20)
      return time.time() - t0
    files = sorted(f for f in _os.listdir(FIX) if re.match(r"\d\d ", f))
    chk("thirty files", len(files), len(files) == 30)
    for fn in files:
      n = fn[:2]; await reset(); before = await E(STORED); took = await drop(fn)
      if n in TOAST:
        t = await E("[document.getElementById('toast').textContent, !!document.querySelector('#view .cmsheet'), !!document.querySelector('#view .cmveil')]")
        chk(fn + " - one line, nothing else", t, t == [TOAST[n], False, False]); after = await E(STORED); chk(fn + " - the stored licence unchanged", before == after, before == after); continue
      pv = await E(PREVIEW); want, then = EXPECT[n]
      if n == "13": print("file 13 - preview in %.2f s" % took)
      try: good = pv is not None and want(pv) and all(c == RED for c in pv["red"]) and pv["made"] == 0
      except Exception as e: good = False; print("  check raised", repr(e))
      chk(fn + " - the preview", pv and {k: (v if k != "rows" else v[:12]) for k, v in pv.items()}, good)
      after = await E(STORED); chk(fn + " - nothing stored before the confirm", before == after, before == after)
      if then is None:
        await pg.locator("#view .cmsheet .cmshbar button").last.click(); await pg.wait_for_timeout(250); after = await E(STORED)
        t = await E("!!document.querySelector('#view .cmsheet')"); chk(fn + " - Close leaves the licence as it was", [t, before == after], not t and before == after); continue
      if n == "14": await pg.locator("#view .cmsheet .cmshbar").get_by_role("button", name="Cancel").click(); await pg.wait_for_timeout(250); chk(fn + " - Cancel changes nothing", before == await E(STORED), before == await E(STORED)); await drop(fn)
      t0 = time.time(); await pg.locator("#view .cmsheet .cmshok").click()
      for _ in range(600):
        if await E("!document.querySelector('#view .cmsheet') && !!document.querySelector('#view .cmd')"): break
        await pg.wait_for_timeout(20)
      drawn = time.time() - t0
      if n == "13":
        print("file 13 - map drawn after the confirm in %.2f s" % drawn)
        t1 = time.time(); await E("1"); print("file 13 - the page answers in %.3f s" % (time.time() - t1))
      for _ in range(100):
        if not await E("document.getAnimations().some(a=>a.playState==='running')"): break
        await pg.wait_for_timeout(50)
      await pg.wait_for_timeout(300)
      cs = await E("JSON.parse(JSON.stringify(S.deployment.ai_capabilities))"); by = caps_by(cs)
      try: good = then(by) and all(by.get(k) for k in NAMES)
      except Exception as e: good = False; print("  check raised", repr(e))
      chk(fn + " - the map after the confirm", len(cs), good)
      bad = await E(CHECK); chk(fn + " - every connector reaches its card", bad[:5], bad == [])
      sp = await E("""[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard), #view .cmd .cmsup')].filter(c=>{const r=c.getBoundingClientRect(); return [...c.querySelectorAll('.nm, .pt')].some(e=>{const q=e.getBoundingClientRect(); return q.right>r.right+1||q.bottom>r.bottom+1||q.left<r.left-1;});}).length""")
      chk(fn + " - no text spills out of its box", sp, sp == 0)
      if n in ("14", "24"):
        t = await E("""(()=>{const c=[...document.querySelectorAll('#view .cmd .cmcap .nm, #view .cmd .lbox .lbnm')]; const L=c.find(e=>e.textContent.startsWith('NNNN')), A=c.find(e=>e.textContent==='نموذج الرؤية'); return [L?[L.title.length, getComputedStyle(L).webkitLineClamp]:null, A?getComputedStyle(A).direction:null];})()""")
        chk(fn + " - long names on the cards whole, the full text on hover too; right-to-left names run right to left", t, (n != "14" or t[0] == [500, "none"]) and (n != "24" or t[1] == "rtl"))
    await reset(); await E("""(()=>{S.deployment.ai_capabilities.push({name:'=1+1',part:'+SUM(A1)',supplied:false},{name:'-2',supplied:false},{name:'@x',supplied:false},{name:'\\tTab',supplied:false},{name:'\\rCR',supplied:false}); draw();})()"""); await pg.wait_for_timeout(200)
    async with pg.expect_download() as dl: await pg.get_by_role("button", name="Download the map as a spreadsheet (.xlsx)").click()
    d = await dl.value; path = await d.path(); import zipfile; x = zipfile.ZipFile(path).read("xl/worksheets/sheet1.xml").decode()
    cells = re.findall(r'<c r="A(\d+)"( t="[^"]*")?[^>]*>(.*?)</c>', x)
    t = [(r, ty, v) for r, ty, v in cells if int(r) > 7]
    chk("on download, a value starting with = + - @ a tab or a carriage return is a text cell, never a formula", t, "<f>" not in x and len(t) == 5 and all(ty == ' t="inlineStr"' for r, ty, v in t) and "&#13;CR" in x and "\tTab" in x and ">+SUM(A1)<" in x)
    await reset(); n0 = len(reqs)
    print("dialogs:", dialogs, "requests elsewhere:", [u for u in reqs if "localhost:9" not in u][:5]); ok &= not dialogs and not [u for u in reqs if "localhost:9" not in u]
    print("errors:", errs); ok &= not errs
    print("r357s", "PASS" if ok else "FAIL")
asyncio.run(main())
