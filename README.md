# AIC-DC Licence Manager

The Licence Manager helps an organization adopt and keep an AIC-DC licence, the licence of the AI Commons Deployment Commitments. It takes a team through the steps that Chapter 5 of the Standard sets out, prepares the Deployment Declaration for signing, checks the signed copy against what was prepared, builds the licence page to publish, and afterwards keeps track of what falls due each year.

> **Pre-release.** The tool follows the working draft of the Standard (v0.9). The Clauses are not yet released, so do not issue a licence with it yet.

**Open it at https://licencemanager.aic-dc.net/** in Chrome or Edge on a computer. Safari and Firefox cannot yet keep a folder for a web page, so the tool asks for one of the other two.

## How it works

The page runs entirely in your browser. Its content security policy forbids it to contact any server, so nothing you enter leaves your computer.

Your licences live in a folder you choose, best on a shared drive that is backed up, and the tool asks once whether it is. Everything it writes there is plain JSON, PDF or HTML, readable without the tool.

What you sign is what binds you. The signed Deployment Declaration prevails over anything the tool shows, and using the tool is no approval of your licence by anyone.

## Questions and problems

Write to the Working Group at wg@aic-dc.net (the *Help* link in the tool does this), or open an **Issue** here. Say which step you were on and what you expected. Issues are public, so leave out anything confidential about your organization. Questions about the Clauses themselves are welcome too.

## Using the code yourself

The code is free under the Apache License 2.0: anyone may use, change and redistribute it, also inside their own systems, as long as `LICENSE` and `NOTICE` go with it. Fork the repository to keep a version of your own that can follow later changes, or download it with the green *Code* button.

The tool is a single HTML file. Build it as below, then serve it from your own web server over https (browsers let a page keep a folder only over a secure connection), or open the built file directly in Chrome or Edge. Improvements that would help everyone are welcome as pull requests.

### Build

Python 3 is all it needs:

```
cd src
python3 build_tool.py forms ../build/aic-dc-licence-manager.html declaration-template.docx
```

The page reads the schemas of the form files in `src/forms`, so a change to a form changes the page. `python3 make_published_schemas.py` in `src/` regenerates the Published Forms' schemas from them.

### Test

```
pip install playwright
playwright install chromium
tests/run_all.sh
```

Each of the 105 walks drives the built page through one part of the work (adopting a licence from an empty folder to issue, the life of an issued licence, each Profile's records, the gates and the panels) and prints what it saw. A walk that finds the page wrong stops with an error. The walk `life` deliberately tries to reach a server and prints the refusal, which is the content security policy at work.

## What is in this repository

| Folder | What it holds |
|---|---|
| `src/` | the page's source: template, script, styles, the form files (`src/forms`), the Declaration template, the bundled fonts and PDF.js |
| `published-forms/` | the Published Forms the tool produces (schemas, the notation page, an example), which are **not** under the Apache licence: see the README there |
| `docs/` | the built page, served by GitHub Pages |
| `tests/` | the 105 walks and their fixtures |
| `licenses/` | the licences of the bundled fonts |

## Licence

© AI Commons DC Working Group, 2026. The code is under the Apache License 2.0 (`LICENSE`). The Published Forms fall under [UT.17.11 of the AIC-DC Universal Terms](https://aic-dc.net/standard/chapter-3/#clause-UT.17.11) in [The Deployment Commitments Standard](https://aic-dc.net/standard/) (pre-release edition, Chapter 3), and the fonts under their own licences; no right is granted in the AIC-DC marks or the AI Commons wordmark (see `NOTICE` and `THIRD-PARTY-NOTICES.md`). The tool was developed by Claude models (Anthropic): Claude Opus 5.5.
