import asyncio, json, io, zipfile, base64, re, tempfile
import xml.etree.ElementTree as ET
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R357'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; S.partyMx={'https://anthropic.example/l':{matrix:mxNorm([{profile:'G',core:true}]),hand:true},'https://capgemini.example/l':{matrix:mxNorm([{profile:'R',core:true},{profile:'O',core:true,downstream:true}]),hand:true}}; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": True, "its_licence_page": "https://anthropic.example/l"}; A2 = {"name": "Anthropic", "has_own_licence": False, "its_licence_page": "https://anthropic.example/l"}
C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; C2 = {"name": "Capgemini", "related_party": True, "has_own_licence": True, "its_licence_page": "https://capgemini.example/l", "watch_page": True}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "supplied": True, "supplier": dict(A2)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C2)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
HEADERS = ["AI Capability", "Its role in the Deployment", "Where does it come from?", "Who supplies it?", "Is the Supplier a Related Party?", "Has the Supplier issued an AIC-DC licence for it?", "URL of the Licence Page"]
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
def read_xlsx(data):
  z = zipfile.ZipFile(io.BytesIO(data)); wb = ET.fromstring(z.read("xl/workbook.xml")); names = [s.get("name") for s in wb.iter(M + "sheet")]
  ws = ET.fromstring(z.read("xl/worksheets/sheet1.xml")); rows = []
  for r in ws.iter(M + "row"):
    row = [""] * 7
    for c in r.iter(M + "c"):
      col = ord(re.match(r"[A-Z]+", c.get("r")).group(0)) - 65; row[col] = "".join(t.text or "" for t in c.iter(M + "t"))
    rows.append(row)
  return names, rows, z.testzip()
def write_xlsx(rows):
  ss = []; idx = {}
  def si(v):
    if v not in idx: idx[v] = len(ss); ss.append(v)
    return idx[v]
  esc = lambda v: v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
  data = "".join('<row r="%d">%s</row>' % (i + 1, "".join('<c r="%s%d" t="s"><v>%d</v></c>' % (chr(65 + j), i + 1, si(v)) for j, v in enumerate(r) if v)) for i, r in enumerate(rows))
  NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'; R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
  b = io.BytesIO(); z = zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED)
  z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/></Types>')
  z.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="%s/officeDocument" Target="xl/workbook.xml"/></Relationships>' % R)
  z.writestr("xl/workbook.xml", '<?xml version="1.0"?><workbook %s xmlns:r="%s"><sheets><sheet name="Notes" sheetId="1" r:id="rId1"/><sheet name="AI Capabilities" sheetId="2" r:id="rId2"/></sheets></workbook>' % (NS, R))
  z.writestr("xl/_rels/workbook.xml.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="%s/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="%s/worksheet" Target="/xl/worksheets/sheet2.xml"/><Relationship Id="rId3" Type="%s/sharedStrings" Target="sharedStrings.xml"/></Relationships>' % (R, R, R))
  z.writestr("xl/worksheets/sheet1.xml", '<?xml version="1.0"?><worksheet %s><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>AI Capability</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Not this sheet</t></is></c></row></sheetData></worksheet>' % NS)
  z.writestr("xl/worksheets/sheet2.xml", '<?xml version="1.0"?><worksheet %s><sheetData>%s</sheetData></worksheet>' % (NS, data))
  z.writestr("xl/sharedStrings.xml", '<?xml version="1.0"?><sst %s count="%d" uniqueCount="%d">%s</sst>' % (NS, len(ss), len(ss), "".join("<si><t>%s</t></si>" % esc(v) for v in ss)))
  z.close(); return b.getvalue()
def write_csv(rows):
  q = lambda v: '"' + v.replace('"', '""') + '"' if any(ch in v for ch in ';"\n') else v
  return ("﻿" + "\r\n".join(";".join(q(v) for v in r) for r in rows) + "\r\n").encode("utf-8")
PREVIEW = """(()=>{const p=document.querySelector('#view .cmsheet'); if(!p) return null; const sw=p.querySelector('.cmshread label'); return {file: p.querySelector('.cmshf').textContent, head: p.querySelector('.cmshh').textContent, rows: [...p.querySelectorAll('tbody tr')].map(r=>[r.cells[0].textContent, r.querySelector('td.st').innerText.trim(), [...r.querySelectorAll('td.st .bad')].length>0 && getComputedStyle(r.querySelector('td.st .bad')).color]), sw: sw ? [sw.innerText.trim(), sw.querySelector('input.sw').checked] : null, go: p.querySelector('.cmshok').textContent, cancel: !!p.querySelector('.cmshbar button.lk'), veil: !!document.querySelector('#view .cmveil')};})()"""
DT = """([b, name, type]) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)), dt = new DataTransfer(); dt.items.add(new File([u], name, {type})); return dt; }"""
CONNECT = r"""(()=>{const svg=document.querySelector('#view svg.cmlinks:not(.cmtop)'), o=svg.getBoundingClientRect(), bad=[]; svg.querySelectorAll('path.hd, path.dm').forEach(e=>{const t=e.dataset.to; if(t==='from'||t==='out') return; const c=document.querySelector('#view .cmcap[data-cap="'+t+'"]'); if(!c) return; const n=(e.getAttribute('d').match(/-?\d+(\.\d+)?/g)||[]).map(Number), tip=e.classList.contains('dm')?n[0]+5:n[2]; if(Math.abs(tip-(c.getBoundingClientRect().left-o.left))>1) bad.push(t);}); return bad;})()"""
XT = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; reqs = []; tmp = tempfile.mkdtemp()
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    async def page(width, cs):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce", accept_downloads=True); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      async def ex(r): reqs.append(r.request.url); await r.fulfill(status=404, body="no")
      await pg.route("https://*.example/**", ex)
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, cs); await pg.wait_for_timeout(600); return pg
    async def fetch(pg):
      async with pg.expect_download() as dl: await pg.get_by_role("button", name="Download the map as a spreadsheet (.xlsx)").click()
      d = await dl.value; path = _os.path.join(tmp, d.suggested_filename); await d.save_as(path); return d.suggested_filename, open(path, "rb").read()
    async def drop(pg, data, name, type, sel="#view .stladdrow .cdadd", end=True):
      dt = await pg.evaluate_handle(DT, [base64.b64encode(data).decode(), name, type])
      await pg.dispatch_event(sel, "dragenter", {"dataTransfer": dt}); await pg.dispatch_event(sel, "dragover", {"dataTransfer": dt})
      over = await pg.evaluate("(()=>{const a=document.querySelector('#view .stladdrow .cdadd'), s=getComputedStyle(a); return [a.closest('.stladdrow').classList.contains('over'), s.borderTopStyle, s.borderTopColor, s.backgroundColor, a.innerText.trim().split('\\n')]})()")
      if end: await pg.dispatch_event(sel, "drop", {"dataTransfer": dt}); await pg.wait_for_timeout(500)
      return over
    stored = "(async()=>{await new Promise(r=>setTimeout(r,900)); return [savePending, await (await store.read(S.id, WORK)).text()];})()"
    pg = await page(1440, CAPS); E = pg.evaluate
    t = await E("(()=>{const a=document.querySelector('#view .stladdrow .cdadd'); return [a.innerText.trim().split('\\n'), getComputedStyle(a.querySelector('.cdadl')).color, [...document.querySelectorAll('#view .stladdrow .stdown > *')].map(e=>e.textContent)]})()")
    chk("the add row - + Add an AI Capability, then the drop line in the help style; the download under it", t, t[0] == ["+ Add an AI Capability", "or drop a spreadsheet of AI Capabilities here (.xlsx or .csv)"] and t[1] == "rgb(75, 85, 99)" and t[2] == ["Download the map as a spreadsheet (.xlsx)"])
    t = await pg.get_by_role("button", name="+ Add an AI Capability", exact=True).count(); chk("the add button keeps its accessible name", t, t == 1)
    fn, data = await fetch(pg); names, rows, bad = read_xlsx(data)
    chk("the download - Moon Box - AI Capabilities.xlsx, one sheet AI Capabilities, a sound zip", [fn, names, bad], fn == "Moon Box - AI Capabilities.xlsx" and names == ["AI Capabilities"] and bad is None)
    chk("its header row - the seven headers in order", rows[0], rows[0] == HEADERS)
    chk("its rows - the six Capabilities, Moon Box first", [r[0] for r in rows[1:]], [r[0] for r in rows[1:]] == ["Moon Box", "Sun Box", "Trash Sorter", "Control Plane", "Astral Plane", "Chat GPT"])
    chk("the answers as the map holds them", rows[4], rows[4] == ["Control Plane", "Runs the fleet", "Upstream Supplier's", "Capgemini", "yes", "no", ""] and rows[3][2:] == ["Native Capability", "", "", "", ""] and rows[1][6] == "https://anthropic.example/l")
    ed = [list(r) for r in rows]; by = {r[0]: r for r in ed}
    by["Sun Box"][1] = "Lights the yard"; by["Control Plane"][4] = "no"; by["Chat GPT"][1] = ""; by["Chat GPT"][3] = ""; by["Trash Sorter"][2] = ""
    ed += [["Vector Store", "Finds the documents", "Upstream Supplier's", "Pinecone", "no", "yes", "https://pinecone.example/l"], ["Route Planner", "", "native", "", "", "", ""], ["", "", "", "", "", "", ""], ["Scheduler", "Books the slots", "Upstream Supplier's", "", "", "", ""], ["Route Planner", "Plans twice", "Native Capability", "", "", "", ""]]
    before = await E(stored)
    over = await drop(pg, write_xlsx(ed), "AI Capabilities - edited.xlsx", XT)
    chk("dragged over - solid #1D4F91 frame, fill #E6EDF6 (462), Drop to see what it adds above the file's name", over, over == [True, "solid", "rgb(29, 79, 145)", "rgb(230, 237, 246)", ["Drop to see what it adds", "AI Capabilities - edited.xlsx"]])
    pv = await E(PREVIEW); RED = "rgb(180, 35, 24)"
    chk("the preview - the file's name, the heading", [pv["file"], pv["head"]], pv["file"] == "From AI Capabilities - edited.xlsx" and pv["head"] == "10 rows: 3 to add, 1 to update; 1 has a gap")
    st = {r[0] + ("#2" if i == 9 else ""): r[1] for i, r in enumerate(pv["rows"])}
    chk("its statuses", st, st["Sun Box"] == "Updates: its role" and st["Vector Store"] == "New" and st["Route Planner"] == "New" and st["Scheduler"] == "Who supplies it? is empty: added as unanswered" and st["Route Planner#2"] == "A repeat of Route Planner: not taken" and st["Control Plane"] == "Is the Supplier a Related Party? no, but the map says yes for Capgemini: the map's answer stands" and st["Moon Box"] == "No change" and st["Chat GPT"] == "No change" and st["Trash Sorter"] == "No change")
    chk("the gap, the repeat and the contradiction in red", [r[2] for r in pv["rows"] if r[0] in ("Scheduler", "Control Plane")] + [pv["rows"][9][2]], all(x == RED for x in [r[2] for r in pv["rows"] if r[0] in ("Scheduler", "Control Plane")] + [pv["rows"][9][2]]))
    chk("the switch counting one, off; Cancel; Add 3 and update 1; under the veil", [pv["sw"], pv["go"], pv["cancel"], pv["veil"]], pv["sw"] == ["Read the Licence Pages now (1)", False] and pv["go"] == "Add 3 and update 1" and pv["cancel"] and pv["veil"])
    t = await E("(()=>{const v=document.querySelector('#view .cmveil'), p=document.querySelector('#view .cmsheet'); return +getComputedStyle(p).zIndex > +getComputedStyle(v).zIndex})()"); chk("the preview above the veil", t, t)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cmsheet'), !!document.querySelector('#view .cmveil')]"); chk("Escape closes it", t, t == [False, False])
    await drop(pg, write_xlsx(ed), "AI Capabilities - edited.xlsx", XT); await pg.locator("#view .cmveil").click(position={"x": 30, "y": 30}); await pg.wait_for_timeout(300)
    t = await E("!!document.querySelector('#view .cmsheet')"); chk("the veil closes it", t, t is False)
    await drop(pg, write_xlsx(ed), "AI Capabilities - edited.xlsx", XT); await pg.locator("#view .cmsheet .cmshbar").get_by_role("button", name="Cancel").click(); await pg.wait_for_timeout(300)
    after = await E(stored); t = await E("!!document.querySelector('#view .cmsheet')")
    chk("Cancel closes it and the stored licence is byte-for-byte unchanged", [t, before == after, len(before[1])], not t and before == after and not before[0])
    csv = write_csv(ed); await drop(pg, csv, "AI Capabilities - edited.csv", "text/csv"); pv2 = await E(PREVIEW)
    chk("the same sheet as CSV with semicolons and a byte-order mark gives the same preview", pv2["head"], {k: v for k, v in pv2.items() if k != "file"} == {k: v for k, v in pv.items() if k != "file"})
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    await drop(pg, write_xlsx(ed), "AI Capabilities - edited.xlsx", XT); n0 = len(reqs)
    await pg.locator("#view .cmsheet .cmshok").click(); await pg.wait_for_timeout(800)
    caps = await E("JSON.parse(JSON.stringify(S.deployment.ai_capabilities))"); by2 = {c.get("name", ""): c for c in caps}
    chk("confirmed - three added after the six, in the sheet's order", [c.get("name") for c in caps], [c.get("name") for c in caps] == ["Moon Box", "Sun Box", "Trash Sorter", "Control Plane", "Astral Plane", "Chat GPT", "Vector Store", "Route Planner", "Scheduler"])
    chk("Sun Box's role filled", by2["Sun Box"].get("part"), by2["Sun Box"].get("part") == "Lights the yard")
    chk("Capgemini still a Related Party on both its Capabilities", [by2["Control Plane"]["supplier"].get("related_party"), by2["Astral Plane"]["supplier"].get("related_party")], [by2["Control Plane"]["supplier"].get("related_party"), by2["Astral Plane"]["supplier"].get("related_party")] == [True, True])
    chk("every empty cell left its field as it was", [by2["Chat GPT"].get("part"), by2["Chat GPT"]["supplier"].get("name"), by2["Trash Sorter"].get("supplied")], by2["Chat GPT"].get("part") == "Answers the public" and by2["Chat GPT"]["supplier"].get("name") == "OpenAI" and by2["Trash Sorter"].get("supplied") is False and by2["Moon Box"]["supplier"] == A)
    chk("the new rows as the sheet gives them", [by2["Vector Store"], by2["Route Planner"], by2["Scheduler"]], by2["Vector Store"].get("supplied") is True and by2["Vector Store"]["supplier"] == {"name": "Pinecone", "related_party": False, "has_own_licence": True, "its_licence_page": "https://pinecone.example/l"} and by2["Route Planner"].get("supplied") is False and "part" not in by2["Route Planner"] and by2["Scheduler"].get("supplied") is True and not (by2["Scheduler"].get("supplier") or {}).get("name") and by2["Scheduler"].get("part") == "Books the slots")
    chk("with the switch off no page is read", reqs[n0:], reqs[n0:] == [])
    t = await E("(()=>{const t=[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard) .cmtx>.nm')].map(e=>e.textContent), b=document.querySelector('#view .lbox[data-lb=map]'); if (b) { ['Vector Store', 'Route Planner', 'Scheduler'].forEach(n=>{ b.search(n); b.querySelectorAll('.lbl .lbnm').forEach(e=>{ if (e.textContent===n) t.push(n); }); }); b.search(''); } return t; })()"); chk("the map redrawn with the new Capabilities, as cards or, six or more, as lines (506)", t, all(x in t for x in ["Vector Store", "Route Planner", "Scheduler"]) and not await E("!!document.querySelector('#view .cmveil')"))
    await pg.wait_for_timeout(300); t = await E(CONNECT); chk("the connectors reach their cards", t, t == [])
    t = await E("(()=>{const b=document.querySelector('#view .lbox[data-lb=map]'); if (!b) return [...document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.ln')].map(l=>l.dataset.sup); b.search('pinecone'); const h=[...b.querySelectorAll('.lbh .lbht')].map(e=>e.textContent.toLowerCase()); b.search(''); return h; })()"); chk("Pinecone has its line, or in the list its heading (506)", t, "pinecone" in t)
    ed2 = [HEADERS, ["Vector Store", "", "", "", "", "", "https://pinecone.example/m"]]
    await drop(pg, write_xlsx(ed2), "one.xlsx", XT); await pg.locator("#view .cmsheet input.sw").check(); n0 = len(reqs)
    await pg.locator("#view .cmsheet .cmshok").click(); await pg.wait_for_timeout(1200)
    chk("with the switch on the page the row brought is read", reqs[n0:], any("pinecone.example" in u for u in reqs[n0:]))
    await E("S.reissue={locked:true}; draw()"); await pg.wait_for_timeout(300); before = await E(stored)
    nobox = await E("!document.querySelector('#view .stladdrow .cdadd')")
    dt = await pg.evaluate_handle(DT, [base64.b64encode(write_xlsx(ed)).decode(), "AI Capabilities - edited.xlsx", XT])
    for ev in ("dragenter", "dragover", "drop"): await pg.dispatch_event("#view .stladdrow", ev, {"dataTransfer": dt})
    await pg.wait_for_timeout(500); over = await E("document.querySelector('#view .stladdrow').classList.contains('over')"); after = await E(stored)
    t = await E("!!document.querySelector('#view .cmsheet')"); chk("locked - no add box, only the download (507); no drag-over look, no preview, nothing stored", [nobox, over, t, before == after], nobox and over is False and t is False and before == after)
    await pg.close()
    pg = await page(1440, []); E = pg.evaluate
    await E("S.delivIsAI=false; S.deployment.ai_capabilities=[]; draw()"); await pg.wait_for_timeout(300)
    t = await E("[[...document.querySelectorAll('#view .stladdrow .stdown > *')].map(e=>e.textContent), !!document.querySelector('#view .cmsyncp')]"); chk("no licence - the download under the add row, no sync panel", t, t == [["Download the map as a spreadsheet (.xlsx)"], False])
    fn, data = await fetch(pg); names, rows, bad = read_xlsx(data)
    chk("an empty map's download - the header row only", rows, rows == [HEADERS])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r357", "PASS" if ok else "FAIL")
asyncio.run(main())
