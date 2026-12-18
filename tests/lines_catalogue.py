"""Writes the catalogue of every warning and foot line, by step, in the bar's order.

Run by tests/run_all.sh. It writes `.briefs/Lines - every warning and foot line, by step.md`
when the folder `.briefs` is beside `tests` (a working copy), and always prints the line count.
foot_forms() gives each step's foot lines as patterns, {n} for a number; known() tells whether a text
met anywhere (a foot, a note, a warning, a band card, a dot card, a checklist note, a line of a party's card on Propagation, a line of the closing screen) is one of the catalogue's
forms; GATHER is the script the walks run in the page to meet them, step by step."""
import os, re, sys

COUNT = "{n} entries are still needed here. You can go on and come back."
COUNT1 = "1 entry is still needed here. You can go on and come back."
OK = "This step looks complete."
LATER = "Not yet included in this version of the Licence Manager."
AMBER = ["Something here no longer fits your answer in another step.",
         "Something here no longer fits your answers in another step.",
         "Something here no longer fits your answers in other steps."]
NOCAP = "Without an AI Capability this is not a Deployment under the Standard, and no licence can be issued for it (UT.2.8)."

LIST = [("list", ["Nothing found."], "in a list box (six records or more) when the search matches no line (first draft)"),
        ("list", ["{n} to do"], "at the right of a list box's head while any of its lines is to do; amber")]
LIST_SYNC = [("sync line", ["{five names} and {n} more"], "under Last sync when more than five records share a state; opens the list searched for it (first draft)")]

def counted(where="the step's open entries"):
  return [("foot", [COUNT1, COUNT], "some of " + where + " are still empty or not yet valid"), ("foot", [OK], "nothing is open in the step")]

# (id, name, [(kind, [forms], condition)])
STEPS = [
  ("ident", "Deliverable", counted()),
  ("deployer", "Deployer", counted() + [
    ("foot", ["A Related Party cannot take the role named above. Name another, and the step goes on."], "the party named in a role is a Related Party")]),
  ("caps", "AI Capabilities", counted() + [
    ("foot", ["As answered under AI Capability, this step cannot lead to a licence."], "AI Capability is answered no (the words AI Capability are a link to the question)"),
    ("warning", [NOCAP], "under the question AI Capability, while it is answered no"),
    ("band card", [NOCAP + " See the answer under AI Capabilities."], "on the warning before the Deployment band's name, while AI Capability is answered no"),
    ("bar", ["the step's segment amber"], "AI Capability is answered no")]),
  ("recip", "Recipients", counted()),
  ("rev", "Revenue", counted() + [
    ("foot", ["All previous entries are needed before you can go on."], "an entry of the Deployment band is still open")]),
  ("choose", "Profiles", counted("the Profiles' entries (no Commitment or Requirement yet; a Profile not open to the Deployment)") + [
    ("foot", AMBER[:1], "any dot is amber, all from one answer in one other step"),
    ("foot", AMBER[1:2], "dots are amber from several answers, all in one other step"),
    ("foot", AMBER[2:], "dots are amber from answers in several other steps"),
    ("dot card", ["Closed by your answer under Supply of the Deliverable: the Deliverable is not being supplied yet. The Deployment can commit to this Profile once the Deliverable starts reaching its Recipients (A.2.1)."], "Access, Commitment, while Supply of the Deliverable is answered no"),
    ("dot card", ["Closed by your answer under Revenue: the Deployment does not realize Deployment Revenue. The Deployment can commit to this Profile once it realizes Deployment Revenue ({l}.2.1)."], "Reciprocity or Value, Commitment, while Revenue is answered no"),
    ("dot card", ["Closed by your answer under External Supplier: no AI Capability involved in this Deployment comes from an external party, so there are no Upstream Suppliers in the Standard's sense. The Deployment can require this Profile upstream once there is at least one Upstream Supplier (UT.2.16)."], "Upstream Suppliers, while External Supplier is answered no"),
    ("dot card", ["Closed by your answer under Component Map: {Suppliers} does not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4).", "Closed by your answer under Component Map: {Suppliers} do not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4)."], "Upstream Suppliers, while a Supplier on the Component Map does not hold the Profile by its Matrix"),
    ("dot card", ["Closed by your answer under The Deliverable as an AI Capability: the Deliverable is not an AI Capability, so there can be no Downstream Operators in the Standard's sense (UT.2.17)."], "Downstream Operators, while The Deliverable as an AI Capability is answered no"),
    ("dot card", ["Closed by your answer under Supply of the Deliverable: the Deliverable is not being supplied yet. The Deployment can require this Profile downstream once the Deliverable starts reaching its Recipients (UT.2.17)."], "Downstream Operators, while Supply of the Deliverable is answered no"),
    ("dot card", ["Closed by your answer under Building on the Deliverable: no external party builds the Deliverable into their product or service, so there are no Downstream Operators in the Standard's sense. The Deployment can require this Profile downstream once there is at least one Downstream Operator (UT.2.17)."], "Downstream Operators, while Building on the Deliverable is answered no"),
    ("dot card", ["Closed by your answer under Downstream Operators: {Operators} does not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Downstream Operators already hold that Profile (UT.7.4).", "Closed by your answer under Downstream Operators: {Operators} do not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Downstream Operators already hold that Profile (UT.7.4)."], "Downstream Operators, while a named Operator under an agreement answered yes does not hold the Profile"),
    ("dot card", ["{agreements} is/are a Pre-existing Agreement(s): the Requirement of Downstream Operators cannot be set until … renewed or varied with its term…"], "Downstream Operators, while an agreement answered yes is Pre-existing (with the Operators' sentence after it, when some do not hold the Profile)"),
    ("dot card", ["{Parties} require(s) this Profile of you (UT.7.5). It is held once it is a Commitment here."], "Commitment, empty, while a Requirement received names the Profile"),
    ("dot card, added", ["As long as your answer in another step holds, you need to empty this position."], "under every closed card's text, on a filled dot"),
    ("bar", ["the step's segment amber"], "the step is done and holds open items (in question)"),
    ("checklist note", ["{Profile} · Commitment: required by a Requirement received (UT.7.5)"], "in What is still to do, under Notes, while a Requirement received names an empty Commitment; it does not hold up issue"),
    ("checklist note", ["These do not hold up issue."], "under the heading Notes in What is still to do")]),
  ("params", "Parameters", counted()),
  ("pubpage", "Licence Page", [("foot", ["The URL is still needed. You can go on and come back."], "the URL is empty"), ("foot", [OK], "the URL is given")]),
  ("agree", "Carrying the Licence", counted() + [
    ("drop line", ["or drop a spreadsheet of {agreements|Downstream Operators} here (.xlsx or .csv)"], "under + Add in the add box"),
    ("link", ["Download {the agreements|the Downstream Operators} as a spreadsheet (.xlsx)"], "under the diagram"),
    ("toast", ["{n} added, {m} updated from {file}.", "Nothing to change from {file}.", "This file has no column headed {Agreement|Operator}."], "after a spreadsheet is dropped; the map's other file messages as they stand"),
    ("panel help", ["Put the Recipient's name in place of [Recipient].", "Put the Recipient's name in place of [Recipient]. Give the address in Licence Page."], "on the notice to each party to a Pre-existing Agreement (UT.0.5), while one is listed; the second while no address is given"),
    ("note", ["No agreement yet"], "the name in the reserved Access box (kind line Access · Uptake within the Open Envelope), while Access is held and no agreement is answered yes; its To do item reads Access: uptake within the Open Envelope - to do"),
    ("note", ["Which agreements set the terms of uptake within the Open Envelope?"], "under it, in the same box, with Select a listed agreement and + Add an agreement"),
    ("list head", ["{n} Agreements", "1 Agreement", "Find an agreement"], "a list box's head and its search field, from six agreements on (first draft)"),
    ("heading", ["Pre-existing Agreements", "Carrying Agreements"], "in the agreements' list box, each with its count"),
    ("detail", ["Access · {what it deals with}"], "under an agreement's name in the list, when it sets the terms of uptake within the Open Envelope"),
    ("search", ["Find a kind of agreement"], "in the kinds dropdown, from six kinds on (first draft)"),
  ] + LIST + [
    ("question", ["Does this agreement set the terms of uptake within the Open Envelope?"], "in each agreement's open box while Access is held; a yes marks the agreement as setting the terms of uptake within the Open Envelope"),
    ("question", ["Does it carry the term requiring {Profile}?"], "in an agreement's open box, one per Profile required Downstream, after the reference and the notice, before Access; UT.7.1; Propagation's shared answer for the agreement; shown while an Operator not answered alone deals under it; term opens the panel on Carrying the Licence only; never counts on the agreement; as ruled"),
    ("panel", ["Suggested term for Downstream Operators", "It can stand in any agreement: it binds only Recipients who supply {Deliverable} onward in a product or service of their own."], "the third red panel, under the reference and the notice, folded, UT.7.1, while any Profile is required Downstream; its text is the Operator's suggested term of Propagation; as ruled"),
    ("status", ["Referenced", "To be notified", "Notified"], "at the left of a closed page's foot, To do or Done at its right, in the shape of Done; Referenced and Notified grey, To be notified amber"),
    ("pill", ["Access"], "on the branch of each agreement that sets the terms of uptake within the Open Envelope; on the reserved box's line while none is marked")]),
  ("map", "Component Map", counted() + [
    ("foot", [NOCAP + " At least one AI Capability is needed before you can go on."], "no AI Capability on the map (UT.2.8 is a citation)"),
    ("read line", ["The Licence Page could not be read; keep it up to date manually until it can be."], "under a Supplier's Matrix while Sync is on and its Licence Page could not be read; red"),
    ("list head", ["{n} Upstream Suppliers'", "Find a Capability or a Supplier", "{n} Native Capabilities", "Find a Capability"], "the heads and search fields of the map's two list boxes, from six AI Capabilities in a column on (first draft)"),
    ("heading", ["{Supplier}", "{Supplier} · Related", "Upstream Supplier not yet named", "Native Capabilities"], "in the map's list boxes; a Supplier's heading opens its box"),
    ("search", ["Find a Supplier"], "in the dropdown of Who supplies it?, from six entries on (first draft)"),
  ] + LIST + [
    ("bar", ["the step's segment amber"], "no AI Capability on the map")]),
  ("dnop", "Downstream Operators", counted() + [
    ("question", ["Operator"], "first in each Operator's open box; Identified / Unidentified"),
    ("item", ["A Downstream Operator: whether it is identified", "{Operator}: the agreement it deals under", "{Operator}: the date it took effect under {agreement}", "{Operator}: whether it has issued an AIC-DC licence", "Unidentified Operators: the agreement they deal under"], "in the step's To do, for each open question of an Operator"),
    ("link", ["+ Another agreement", "Remove this Operator", "Remove these Operators"], "in an Operator's open box; the last for Unidentified Operators"),
    ("deal line", ["Under {agreement} · Pre-existing · from {date}"], "in an Operator's open box, under its name, one per agreement; Pre-existing and the date as they stand"),
    ("more line", ["and 1 other agreement", "and {n} other agreements"], "in an Unidentified Operators' closed box, under the first agreement's name"),
    ("item", ["{Operator}: its Licence Page names no Deployment built on {Deliverable}"], "in the step's To do, for an Operator whose page names none (first draft)"),
    ("found line", ["Read today at {hh:mm}. {Two} of its Deployments name {Deliverable}'s Licence Page among their Upstream Suppliers: {A} and {B}.", "Read today at {hh:mm}. One of its Deployments names {Deliverable}'s Licence Page among their Upstream Suppliers: {A}.", "Read today at {hh:mm}. Its Licence Page names no Deployment built on {Deliverable}."], "under the sync panel in an Operator's open box, after a read; grey (first draft)"),
    ("card line", ["Its Licence Page names no Deployment built on {Deliverable}.", "No AIC-DC licence"], "on an Operator's card: amber when its page names none, grey when it has no licence (first draft)"),
    ("caption", ["not counted"], "under the empty Matrix of an Operator whose page names none (first draft)"),
    ("address line", ["Give the address in Licence Page."], "in an Operator's sync panel while this Deployment has no Licence Page address"),
    ("read line", ["The Licence Page could not be read; keep it up to date manually until it can be."], "under a named Operator's Matrix while Sync is on and its Licence Page could not be read; red"),
    ("drop line", ["or drop a spreadsheet of Downstream Operators here (.xlsx or .csv)"], "under + Add a Downstream Operator, as in Carrying the Licence"),
    ("list head", ["{n} Operators", "1 Operator", "Find an Operator"], "a list box's head and its search field, from six lines on (first draft)"),
    ("heading", ["Under {agreement}", "No agreement yet"], "in the Operators' list box; an Operator under two agreements stands under both and counts once"),
    ("detail", ["{Licence Code}", "No AIC-DC licence", "No Deployment on its Licence Page", "AIC-DC licence", "Licence not yet said", "Unidentified Operators"], "under a line's name in the Operators' list; No Deployment on its Licence Page amber (first drafts)"),
    ("search", ["Find an agreement"], "in the dropdown of The agreement it deals under, from six entries on (first draft)"),
  ] + LIST),
  ("prop", "Propagation", [
    ("foot", ["1 answer is still needed here before you can go on.", "{n} answers are still needed here before you can go on."], "there is no Mismatch and some yes/no in the first part of a card is not yes; an answer several Operators or Capabilities share counts once; a lane marked ? counts nothing; nothing after the step is reached"),
    ("foot", ["1 Mismatch is still open here. It has to be resolved before you can go on.", "{n} Mismatches are still open here. They have to be resolved before you can go on."], "a Commitment is missing, counted once for who should hold it and which Profile, however many agreements, Capabilities or parties it shows under; it stands alone, the answers' line not shown; nothing after the step is reached"),
    ("foot", [OK], "every lane shows Match or ?; End of this version at the right"),
    ("lead", ["Commitments meeting Requirements along the value chain."], "under the step's name; ruled"),
    ("list head", ["{n} Upstream Suppliers'", "{n} Operators", "Find a Capability or a Supplier", "Find an Operator"], "a side's list box, from six parties on that side (first draft)"),
    ("heading", ["Mismatch", "To do", "Not known", "Match"], "in a side's list box, each with its count; Not known is a first draft"),
    ("row", ["{Profile}, required of {Operator}: in {agreement}", "{Profile}, required of {Operator}: in its own contract"], "the accessible name of the yes/no in an Operator's card, one per agreement it deals under; no longer on the screen"),
    ("row line", ["One answer for every Operator under this agreement.", "Counts for every Operator under this agreement.", "For {Operator} alone."], "grey, under the question: not yet answered, answered, answered alone; none with one Operator under the agreement; approved as drawn"),
    ("link", ["Answer for {Operator} alone", "Use the answer for {agreement}"], "under the row line; the own answer is set aside, not deleted; neither for Unidentified Operators; approved as drawn"),
  ] + LIST + LIST_SYNC + [
    ("mark", ["Match", "Mismatch", "To do", "?"], "on each lane and in a party's window; ? carries the title Matrix not known"),
    ("row", ["{Profile}, required of {party}: in your agreement with {party}", "{Profile}, required of {party}: they do not hold it", "{Profile}, required of you by {party}", "{Profile}, required of Operators under {agreement}: in these general terms"], "the accessible names of the yes/no groups and of the marks in a party's card, one per Requirement; no longer on the screen"),
    ("part", ["Your licence's Requirement", "{party}'s Requirement"], "the two parts of a party's card, by who requires, a hairline between; the first asks, the second only marks; a part with nothing in it is not shown"),
    ("panel title", ["Suggested term for your agreement with {party}", "Suggested term for {agreement}", "Suggested term for {agreement} and {agreement}", "Suggested term for the contract with {Operator}", "Suggested term for {agreement} and the contract with {Operator}", "Suggested term for {agreement}, {agreement}, and the contract with {Operator}", "Suggested term for their agreement"], "the red panel after the last line of the first part of a party's card, folded until opened, UT.7.1 at the right: for a Supplier, or an Operator under no agreement yet; an agreement with Operators; two or more, each named, with the Oxford comma from three; an Operator answered alone, under all its agreements or under one, the contract named last and once, in place of the agreement or beside it where only some Profiles are answered so; Unidentified Operators under no agreement yet; as ruled"),
    ("panel line", ["Write your licence's Requirement into the agreement that governs the supply of {Capability} by {Supplier} to your Deployment.", "Write your licence's Requirements into the agreement that governs the supply of {Capability} by {Supplier} to your Deployment.", "Write your licence's Requirement into {agreement}, the agreement that governs the supply of {Deliverable} to the Downstream Operators.", "Write your licence's Requirements into {agreement}, the agreement that governs the supply of {Deliverable} to the Downstream Operators.", "Write your licence's Requirement into {agreement} and {agreement}, the agreements that govern the supply of {Deliverable} to the Downstream Operators.", "Write your licence's Requirements into {agreement} and {agreement}, the agreements that govern the supply of {Deliverable} to the Downstream Operators.", "Write your licence's Requirement into {agreement} and the contract with {Operator}, the agreements that govern the supply of {Deliverable} to {Operator}.", "Write your licence's Requirements into {agreement} and the contract with {Operator}, the agreements that govern the supply of {Deliverable} to {Operator}.", "Write your licence's Requirement into {agreement}, {agreement}, and the contract with {Operator}, the agreements that govern the supply of {Deliverable} to {Operator}.", "Write your licence's Requirements into {agreement}, {agreement}, and the contract with {Operator}, the agreements that govern the supply of {Deliverable} to {Operator}.", "Write your licence's Requirement into the contract that governs the supply of {Deliverable} to {Operator}.", "Write your licence's Requirements into the contract that governs the supply of {Deliverable} to {Operator}.", "Write your licence's Requirement into the agreement that governs the supply of {Deliverable} to {Operator}.", "Write your licence's Requirements into the agreement that governs the supply of {Deliverable} to {Operator}."], "over the text in the open panel; Requirement for one Profile, Requirements for more; a Supplier's Capabilities all named; as ruled"),
    ("panel text", ["Throughout this agreement, {Supplier} shall hold the Profile {Profile} as its own Commitment, under an AIC-DC licence issued for {Capability}. Its failure to hold it is a breach that entitles {Deployer} to end this agreement.", "Throughout this agreement, {Supplier} shall hold the Profiles {Profiles} as its own Commitments, under an AIC-DC licence issued for {Capability}. Its failure to hold any of them is a breach that entitles {Deployer} to end this agreement.", "Throughout this agreement, {Supplier} shall hold the Profile {Profile} as its own Commitment, under AIC-DC licences issued for {Capability} and {Capability}. Its failure to hold it is a breach that entitles {Deployer} to end this agreement.", "Throughout this agreement, {Supplier} shall hold the Profiles {Profiles} as its own Commitments, under AIC-DC licences issued for {Capability} and {Capability}. Its failure to hold any of them is a breach that entitles {Deployer} to end this agreement.", "Throughout this agreement, a Recipient that integrates {Deliverable} into its own product or service supplied onward shall hold the Profile {Profile} as its own Commitment, under an AIC-DC licence issued for that product or service. Its failure to hold it is a breach that entitles {Deployer} to end this agreement.", "Throughout this agreement, a Recipient that integrates {Deliverable} into its own product or service supplied onward shall hold the Profiles {Profiles} as its own Commitments, under an AIC-DC licence issued for that product or service. Its failure to hold any of them is a breach that entitles {Deployer} to end this agreement."], "the text to copy: for a Supplier of one Capability or several, for an Operator identified, alone or unidentified; every Profile required at that position in the Matrix's order, with the Oxford comma; as ruled"),
    ("column head", ["{party}'s Commitment", "Your Commitment", "Written into your agreement with {party}", "Written into {agreement}", "Written into the agreement", "Written into its own contract", "Written into these general terms"], "13px grey over the Commitment's mark and the yes/no, on every line; narrow, before each; Unidentified Operators have no Commitment column; under two agreements or more one head, Written into the agreement, and each agreement's name over its Profiles, 14px, 600"),
    ("note", ["{party} has issued no AIC-DC licence: it holds no Profile.", "Matrix not known: what passes between them is checked once {party}'s Licence Matrix is known.", "No Requirement passes between them."], "in a party's card: it has no licence, its Matrix is not known, or nothing passes"),
    ("link", ["Edit {party}", "Sync this AIC-DC licence", "Close"], "at the foot of the card under the domino, from the left; Edit unfolds the party's record from its own step, its triangle down, then up; the red link opens the record at its sync panel and is not there while the record is open; none for Unidentified Operators"),
    ("button", ["Copy", "yes", "no", "Clear"], "Copy under the text in the open panel; yes and no on each line of the first part, Clear under them once answered"),
    ("kind line", ["Upstream Supplier's", "Downstream Operator's", "Downstream Operator", "Unidentified Operators", "The Deliverable"], "over the name in each box of the board; Downstream Operator's over a Deployment read from its Licence Page"),
    ("detail", ["Under {agreement}", "Under {agreement} · Under {agreement}", "{Supplier} · Related Party", "A Supplier not yet named", "An AI Capability not yet named"], "under the name in a box, and in its place while it is not given"),
    ("sync panel", ["Sync all AIC-DC licences", "Check and update all the Licence Pages each time the Licence Manager opens", "Sync now"], "the red panel under the last Supplier"),
    ("box", ["{agreement's page}", "Upstream Supplier {Supplier}"], "beside the card while the record is open, joined to the field that names it: an Operator's agreements at the left, a Capability's Supplier at the right; a click opens it in the card")]),
  ("vend", "After the Value Chain: the closing screen, not a step", [
    ("foot", ["End of this version"], "at the right of the last Value Chain step's foot, as a next step, once nothing there is open; also under the grey mark in the bar's gap and on the folded bar, on this screen only"),
    ("heading", ["This version of the Licence Manager ends here."], "26px in the serif"),
    ("line", ["AIC-DC licences can be issued once the first edition of the Standard is published. The version of the Licence Manager that enables issuing a licence, and managing it once issued, will be published together with the Standard."], "under the heading"),
    ("name card", [LATER, "Opens with the first edition of the Standard."], "the second, grey line under the name of a striped segment, hovered or focused, the second on Issue's; narrow, under the band's name in the bar's list; a click on any of them, or on a striped band's name, opens this screen")]),
  ("scope", "Deployment Scope", [("closed", [LATER], "on the band's clock and each of its segments")]),
  ("records", "Records (Reciprocity, Sustainability, Governance records, Licence Notes, Limits of law)", [("closed", [LATER], "on the band's clock and each of its segments")]),
  ("declare", "Declaration", [("foot", [], "no foot line"),
    ("warning", ["Do not sign yet: 1 thing must stand first, and the three days start at signature. The form can be downloaded for reading meanwhile.",
                 "Do not sign yet: {n} things must stand first, and the three days start at signature. The form can be downloaded for reading meanwhile."], "under Take it for signing, while entries due before signing are open")]),
  ("scan", "Sign", [("foot", [], "no foot line")]),
  ("decl", "Check the scan", [("foot", [], "no foot line")]),
  ("publish", "Publish", [("toast", ["Not yet: complete what is still open first (listed above)."], "Publish is pressed while entries are open")]),
]

def foot_forms():
  return {i: [f for k, fs, c in L if k == "foot" for f in fs] for i, n, L in STEPS}

def matches(step, text):
  text = text.strip()
  for f in foot_forms().get(step, []):
    if re.fullmatch(re.escape(f).replace(r"\{n\}", r"\d+"), text): return True
  return False

def _rx(f):
  r = re.escape(f)
  r = re.sub(r"\\\{[^}]*\\\}", ".+?", r)              # {anything} stands for words
  r = r.replace("…", ".*").replace(r"\(s\)", "s?")  # … for anything, (s) for a plural
  r = re.sub(r"(\w+)/(\w+)", r"(?:\1|\2)", r)        # it/them
  return r

def forms(steps=None):
  return [f for i, n, L in (steps or STEPS) for k, fs, c in L for f in fs]

def known(text, steps=None):
  text = re.sub(r"\s+", " ", text).strip()
  return any(re.fullmatch(_rx(f), text) for f in forms(steps) if not re.fullmatch(r"\{[^}]*\}", f))   # a value alone, such as {Supplier}, is no words to meet

# Run in the page as an async function: visits every step in the bar, returns [where, text] for every
# foot line, note, warning line, band card and closed line, the Profiles dots' cards, and the checklist's notes.
GATHER = """async () => { const out = [], add = (w, t) => { t = (t || '').replace(/\\s+/g, ' ').trim(); if (t) out.push([w, t]); }, wait = ms => new Promise(r => setTimeout(r, ms)), at0 = S.at;
  for (const id of steps().map(x => x.id)) { S.at = id; draw(); await wait(120);
    const d = document.querySelector('#view .nav.dock .dst'); if (d) d.querySelectorAll('p').forEach(p => add(id + ' foot', p.textContent));
    document.querySelectorAll('#view .cdacc .nm, #view .cdacc .dl').forEach(p => add(id + ' note', p.textContent));
    document.querySelectorAll('#view p').forEach(p => { if (!p.closest('.nav') && /--warn/.test(p.getAttribute('style') || '')) add(id + ' warning', p.textContent); });
    if (id === 'choose') document.querySelectorAll('#view button.mxd').forEach(b => { const tr = b.closest('tr'), l = tr && tr.dataset.l, k = b.dataset.k; if (!l || !k) return; mxCard(b, l, k, true, b.classList.contains('amber')); const c = document.querySelector('.clcard.mxcard'); if (c) c.querySelectorAll('.clb p').forEach(p => add('choose dot card ' + l + '/' + k, p.textContent)); clClose(); }); }
  // every party's card on Propagation, and the closing screen
  if (steps().some(x => x.id === 'prop')) prParties().forEach(P => { const c = prCard(P), w = 'prop card ' + P.nm; c.querySelectorAll('.prhead>*, .prhw, .prunk, p.qh, .prsh>button, .prmk, .cdref .hd .t, .cdref .help, .cdref .reftxt, .cdref .refcopy, .prfoot button').forEach(e => add(w, e.textContent.replace(/[\u25B4\u25BE]/g, '')));
    c.querySelectorAll('.prsh').forEach(e => [...e.childNodes].forEach(x => { if (x.nodeType === 3) add(w, x.textContent); })); });
  if (steps().some(x => x.id === 'prop')) { S.at = 'prop'; draw(); await wait(120); document.querySelectorAll('#view .prbox .k, #view .prdv .k, #view .prd .cdref:not([class*=prterm]) .t, #view .prd .swl, #view .prd .lk, #view .lead').forEach(e => { if (!e.closest('.prdock')) add('prop board', e.textContent); }); }
  if (vEndOn()) { S.at = V_END; draw(); await wait(120); document.querySelectorAll('#view .vendh, #view .vendp, #view .vendb>p, #view .vendb li, #steps>li.vend span, #view .nav.dock .dst p').forEach(e => add('vend line', e.textContent)); document.querySelectorAll('#steps .gnote').forEach(e => add('vend note', e.textContent)); }
  document.querySelectorAll('.lockcard').forEach(c => add('band card', c.textContent));
  openTodo(); document.querySelectorAll('#todo .tnotes p').forEach(p => add('checklist note', p.textContent)); document.querySelectorAll('#todo .tnotes li').forEach(li => add('checklist note', (li.firstChild || {}).textContent)); const t = document.getElementById('todo'); if (t) t.remove();
  S.at = at0; draw(); return out; }"""

def write(path=None):
  out = ["# Lines - every warning and foot line, by step", "",
         "Written by `tests/lines_catalogue.py`, run by `tests/run_all.sh`. In the bar's order; for each line its exact words, every form, and when it shows.", "",
         "Marks, not lines: the To do dot (the To do mark's amber dot, its size) at the end of a required field still empty, in an open card, an open Supplier's box, an agreement's or an Operator's box and the fields of any step whose empties count as entries; inside a text field's right edge, after a yes/no or a choice. It goes as soon as the field is answered. Optional fields have none.", "",
         "Held for Propagation: a Requirement received from a Supplier's Matrix asks no date and counts no entry; the item *<Profile> received from <name>: the date it runs from* is not shown anywhere until Propagation asks it.", ""]
  n = 0
  for i, name, L in STEPS:
    out += ["## " + name, ""]
    for k, fs, c in L:
      if not fs: out.append("- *" + k + "*: " + c); continue
      for f in fs: out.append("- *" + k + "*: " + f + " - when " + c); n += 1
    out.append("")
  here = os.path.dirname(os.path.abspath(__file__)); b = os.path.join(here, "..", ".briefs")
  if path is None and os.path.isdir(b): path = os.path.join(b, "Lines - every warning and foot line, by step.md")
  if path: open(path, "w").write("\n".join(out) + "\n")
  print("lines catalogue:", n, "lines")
  return n

if __name__ == "__main__":
  write()
