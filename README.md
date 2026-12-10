# AIC-DC Licence Manager

> **An evaluation build for the draft Standard v0.9: the Clauses are not yet released, and a licence should not be issued on it.**

The Licence Manager helps an organization prepare and keep a licence under the Deployment Commitments of the AI Commons (AIC-DC). It identifies the deployment, records the Commitments it takes on and the Requirements it sets for its suppliers and operators, prepares the Deployment Declaration for signing, checks the signed scan against what was prepared, builds the licence page to publish, and keeps track of what falls due once the licence is issued.

It is published by the AI Commons DC Working Group, free of charge, under the Apache License 2.0, and was developed by Claude models (Anthropic): Claude Opus 5.5. What a team signs is what binds it: the signed Deployment Declaration governs over anything the tool shows, and using the tool is no approval of a licence by anyone.

## Try it

Open **https://licencemanager.aic-dc.net/** in Chrome or Edge on a computer, or download `docs/index.html` and open the file. It is one self-contained page.

Safari and Firefox cannot yet keep a folder for the page, so it says at once to use Chrome or Edge.

## Use the code in your own organization

The Apache License 2.0 lets anyone use, change and redistribute the code, including inside their own systems, provided they keep the licence and the `NOTICE` with it (see `LICENSE`). To take a copy:

- **Fork** the repository on GitHub (the *Fork* button at the top of this page) to keep your own version that can follow later changes here; or
- **Download** it: the green *Code* button, then *Download ZIP*; or clone it with `git clone https://github.com/aic-dc/licence-manager.git`.

The page is one HTML file. Build it as below and serve it from any web server of your own **over https** (browsers let a page keep a folder only over a secure connection), or open the built file directly from a computer in Chrome or Edge. Changes that would help everyone are welcome as pull requests; questions go to Issues.

## It sends nothing anywhere

The page runs entirely in the browser. Its content security policy forbids it to contact any server, so nothing a team enters leaves the computer. Licences are kept in a folder the team chooses, preferably on a shared drive that is backed up; the files it writes are plain JSON, PDF and HTML.

## What is in this repository

| Folder | What it holds |
|---|---|
| `src/` | the page's source: the template, the script, the styles, the form files it reads (`src/forms`), the Declaration template, the bundled fonts and PDF.js |
| `published-forms/` | the Published Forms of the AIC-DC Clauses the tool produces: schemas, the notation page, an example; **not Apache-licensed** (see the README there) |
| `docs/` | the built page, served by GitHub Pages |
| `tests/` | 47 walks of the page in Chromium, with their fixtures |
| `licenses/` | the licences of the bundled fonts |

## Build

Python 3, nothing else:

```
cd src
python3 build_tool.py forms ../build/aic-dc-licence-manager.html declaration-template.docx
```

The page reads the form files' schemas, so a change to a form changes the page. To regenerate the Published Forms' schemas from the form files, run `python3 make_published_schemas.py` in `src/`.

## Test

```
pip install playwright
playwright install chromium
tests/run_all.sh
```

Each walk drives the built page in `build/` through a part of the work - adopting a licence from an empty folder to issue, the life of an issued licence, each Profile's records, the gates and the panels - and prints what it saw; a walk that finds the page wrong stops with an error, and any error the page raises is printed. The walk `life` deliberately tries to reach a server and prints the refusal: that is the content security policy working.

## Reporting what did not work

Use the **Issues** of this repository for anything you could not do or could not understand, and for anything the page did wrongly. Say which step you were on and what you expected; leave out anything confidential about your organization, since issues are public. A question about the Clauses themselves is welcome there too.

## Licence

© AI Commons DC Working Group, 2026. The code is under the Apache License 2.0 (`LICENSE`). The Published Forms are under UT.17.11 of the AIC-DC Clauses, the fonts under their own licences, and no right is granted in the AIC-DC marks or the AI Commons wordmark: see `NOTICE` and `THIRD-PARTY-NOTICES.md`.
