# SPDX-License-Identifier: Apache-2.0. Copyright 2026 AI Commons DCWG. See LICENSE and NOTICE.
"""Assembles the setup page: one file, working without a connection. Schemas, parameter names, floors, versions and layers are read
from the files the forms are built from; nothing is typed into the page. Usage: python3 build_tool.py <forms folder> <out.html>"""
import json, sys, base64, os
src, out = sys.argv[1], sys.argv[2]
J = lambda f: json.load(open(os.path.join(src, f), encoding="utf-8"))
REL = J("release.json"); ver = lambda l: REL.get("form_files", "v1")
SCH = {"declaration": J("declaration.schema.json"), "deployment": J("deployment.form.schema.json"), **{l: J(f"profile-{l}.{ver(l)}.form.schema.json") for l in "RSOGAV"}}
_d = SCH["declaration"]["properties"]; _d["universal_terms"].update(const=REL["universal_terms"], default=REL["universal_terms"])
for _l, _p in _d["entries"]["properties"]["profiles"]["properties"].items(): _p["properties"]["module_version"].update(const=REL["modules"][_l], default=REL["modules"][_l])
face = lambda fam, f, w=400: "@font-face{font-family:\"%s\";font-weight:%d;src:url(data:font/woff2;base64,%s) format(\"woff2\")}" % (fam, w, base64.b64encode(open(f, "rb").read()).decode())
marks = face("AICDC Marks", "marks.woff2")
fonts = marks + face("AICDC Serif", "aicdc-serif-regular.woff2") + face("DM Mono", "dm-mono-regular.woff2") + face("DM Mono", "dm-mono-medium.woff2", 500)
import re
svg = lambda f, fix=lambda x: x: "data:image/svg+xml;base64," + base64.b64encode(fix(open(f, encoding="utf-8").read()).encode()).decode()
MARK = svg("favicon.svg", lambda x: re.sub(r"@media \(prefers-color-scheme: dark\) \{[^}]*\} \}", "", x)); WORDMARK = svg("ai-commons-wordmark.svg")
import zipfile
z = zipfile.ZipFile(sys.argv[3])
NM = {"R": "Reciprocity", "S": "Sustainability", "O": "Openness", "G": "Governance", "A": "Access", "V": "Value"}
def dver(x):
    x, k = re.subn(r"Universal Terms v[0-9.]+", "Universal Terms " + REL["universal_terms"], x); assert k == 2
    for l, n in NM.items(): x, k = re.subn("AIC-DC " + n + r" Module v[0-9.]+", "AIC-DC " + n + " Module " + REL["modules"][l], x); assert k == 1
    return x
docx = [[n, "t", dver(z.read(n).decode("utf-8"))] if n == "word/document.xml" else [n, "b", base64.b64encode(z.read(n)).decode()] for n in z.namelist() if not n.endswith("/")]
SCH["declaration"]["description"] = re.sub(r"Universal Terms v[0-9.]*[0-9]", "Universal Terms " + REL["universal_terms"], SCH["declaration"]["description"])
RIPPLES = open("ripples.svg", encoding="utf-8").read()
data = {"SCHEMAS": SCH, "PARAMS": J("parameters.json"), "REL": REL, "LAYERS": {k: v for k, v in J("layers.json").items() if k != "note"}, "PAGE_FONTS": marks, "DOCX": docx, "MARK": MARK, "WORDMARK": WORDMARK, "RIPPLES": RIPPLES}
t = open("tool.template.html", encoding="utf-8").read()
assert t.count("/*FONTS*/") == 1 and t.count("/*DATA*/") == 1 and t.count("/*PDFJS*/") == 1
t = t.replace("/*PDFJS*/", open("pdf.min.js", encoding="utf-8").read()).replace("/*PDFJSW*/", open("pdf.worker.min.js", encoding="utf-8").read())
assert t.count("/*MANAGER*/") == 1 and t.count("/*MCSS*/") == 1
t = t.replace("/*MANAGER*/", open("manager.js", encoding="utf-8").read()).replace("/*MCSS*/", open("manager.css", encoding="utf-8").read())
t = t.replace("/*FAVICON*/", svg("favicon.svg"))
t = t.replace("/*FONTS*/", fonts).replace("/*DATA*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
open(out, "w", encoding="utf-8").write(t); print(out, round(len(t) / 1024), "KB")
