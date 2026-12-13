"""Builds clause-text.json from the masters of the Standard.

    python3 make_clause_text.py [folder of the masters]

The folder defaults to "DC Standard", two levels above this repository.
Only the clause body of each master is read: from its "# Chapter" heading on.
Each section is  id: [title, "", chapter, [its clauses]]  and each clause
id: [title, text, chapter]; the title is the clause's italic lead or its
defined term, or empty.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MASTERS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "DC Standard")
OUT = os.path.join(HERE, "clause-text.json")
CHAPTERS = [("3", "The Universal Terms", "chapter-3"), ("4.1", "Reciprocity (AIC-DC-R)", "chapter-4-1"), ("4.2", "Sustainability (AIC-DC-S)", "chapter-4-2"),
            ("4.3", "Openness (AIC-DC-O)", "chapter-4-3"), ("4.4", "Governance (AIC-DC-G)", "chapter-4-4"), ("4.5", "Access (AIC-DC-A)", "chapter-4-5"), ("4.6", "Value (AIC-DC-V)", "chapter-4-6")]
ID = r"(?:UT|[RSOGAV])\.\d+"
SEC = re.compile(r"^###\s+(" + ID + r")\s+(.+?)\s*$")
CLAUSE = re.compile(r"^(" + ID + r"\.\d+)\s+(.*)$")


def title_of(text):
    m = re.match(r"^\*\*(.+?)\*\*\s+-\s", text)
    if m: return m.group(1).strip()
    m = re.match(r"^\*([^*]+?)\.\*(?:\s|$)", text)
    if m: return m.group(1).strip()
    m = re.match(r"^\*([^*]+?)\*\s+-\s", text)
    if m: return m.group(1).strip()
    return ""


def read(path, chapter, out):
    lines = open(path, encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("# Chapter"))
    sec, cur, paras = None, None, []

    def close():
        nonlocal cur, paras
        if cur:
            text = "\n\n".join(p.strip() for p in paras if p.strip())
            out[cur] = [title_of(text), text, chapter]
        cur, paras = None, []

    para = []
    def flush():
        nonlocal para
        if para: paras.append("\n".join(para)); para = []

    for line in lines[start + 1:]:
        if line.startswith("#"):
            flush(); close()
            m = SEC.match(line)
            sec = m.group(1) if m else None
            if m: out[sec] = [m.group(2), "", chapter, []]
            continue
        if line.strip() == "---":
            flush(); close(); sec = None; continue
        m = CLAUSE.match(line)
        if m and sec and m.group(1).startswith(sec + "."):
            flush(); close()
            cur = m.group(1); out[sec][3].append(cur); para = [m.group(2)]
            continue
        if not line.strip(): flush(); continue
        if cur: para.append(line)
    flush(); close()


def main():
    out = {}
    names = os.listdir(MASTERS)
    for num, _, chapter in CHAPTERS:
        f = [n for n in names if n.startswith("DC Standard - Chapter %s - " % num) and n.endswith(" - WORKING.md")]
        if len(f) != 1: sys.exit("one master for Chapter %s expected, found %d" % (num, len(f)))
        read(os.path.join(MASTERS, f[0]), chapter, out)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    print("%d ids written to %s" % (len(out), os.path.basename(OUT)))


if __name__ == "__main__":
    main()
