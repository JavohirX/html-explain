# html-explain: a Claude Code skill that writes HTML explainer pages

**html-explain is an open-source [Claude Code](https://claude.com/claude-code) skill that turns a codebase, service, integration or concept into a self-contained HTML explainer page.** Each page teaches the topic as a problem story (situation → problem → fix → next problem), in short plain sentences, with real numbers, one running example and a D2 or Mermaid diagram in every chapter. Before you see a page, a "cold read" hands each chapter to a separate model that has no context and checks what a newcomer would actually take away.

Use it when you (or a teammate) need to understand an unfamiliar system fast: onboarding docs, architecture walkthroughs, payment or API integrations, internal tools, or "I don't get what X does".

- **Type:** Claude Code skill ([Agent Skill](https://code.claude.com/docs/en/skills), `SKILL.md`) plus Python build scripts
- **Output:** local, offline HTML pages with a sidebar, numbered references and inlined SVG diagrams
- **Requires:** Python 3.10+, `beautifulsoup4`, `playwright`, [D2](https://github.com/terrastruct/d2), the `claude` CLI
- **License:** MIT

## Contents

- [What it does](#what-it-does)
- [How it works: the pipeline](#how-it-works-the-pipeline)
- [Install](#install)
- [Usage](#usage)
- [Labels and pictures](#labels-and-pictures)
- [The cold read](#the-cold-read)
- [Layout](#layout)
- [FAQ](#faq)
- [License](#license)

## What it does

`SKILL.md` is the skill itself: the rules Claude follows when you ask for an explainer. This README is for people who want to install, use or work on the skill.

With the skill installed, you ask Claude Code something like *"make an HTML page explaining how our checkout talks to the payment provider"*. Claude then:

1. reads the project's own sources and computes every number it will show,
2. plans the story, one job per chapter (the one statement the reader leaves the chapter with),
3. writes the page from a fixed template and design system (7 colors, 4 sizes, 2 weights, 3 fonts: Unbounded, Open Sans, Cousine),
4. draws diagrams in [D2](https://d2lang.com) and sequences in [Mermaid](https://mermaid.js.org),
5. builds the page, screenshots it, and runs the cold read before reporting back.

Pages for one project live in one folder and link to each other through a sidebar. `build.py` also writes `index.html`, a "book" that holds every page and the project map in a single file.

Every page has a light theme (warm paper) and a dark one (cool slate, soft off-white text, no pure black or white). The page follows the system setting until the reader presses "Switch to dark / light" in the sidebar, and the choice is remembered. Diagrams follow the theme without being re-rendered: `build.py` warns about any diagram color that has no dark twin.

## How it works: the pipeline

```
1 Gather    read the project's sources, compute every number
2 Plan      the story chain, and one job per chapter: the statement the reader leaves with
3 Template  copy assets/template.html, write the plan JSON into its <head> before any prose
4 Write     the chapters, each serving its job
5 Diagrams  diagrams/NAME.d2, rendered by D2
6 Build     scripts/build.py   summary from the plan, rule checks, numbering, sidebar
7 Look      scripts/check.py   screenshots, then a reread as the reader
8 Cold read scripts/coldread.py  each chapter read by a model with no context, then judged
9 Report    to the user, who answers by reference number (5-6-5)
```

The plan is the single source for four things: the plan itself, the summary at the top of the page, the label above every picture, and the answer key for the cold read.

## Install

Clone into your Claude Code user skills folder:

```
git clone https://github.com/JavohirX/html-explain.git ~/.claude/skills/html-explain
```

Then install the dependencies:

```
pip install beautifulsoup4 playwright
```

- [D2](https://github.com/terrastruct/d2/releases) on `PATH` or in `%LOCALAPPDATA%\Programs\d2\`
- Playwright with the Edge channel, for screenshots (`scripts/check.py`)
- The `claude` CLI, for the cold read

Claude Code picks the skill up automatically. Invoke it with `/html-explain` or just ask for an HTML explainer page.

## Usage

```
python scripts/build.py <pages-folder> [--force]
python scripts/check.py <page.html> <out-folder>
python scripts/coldread.py <page.html> <out-folder> [--chapter ID ...] [--runs 3] [--model haiku]
                           [--picture-model haiku] [--text-only] [--bundle-only]
```

`--bundle-only` writes what the reader would get, without calling a model.

## Labels and pictures

Every block that isn't a plain paragraph says what it is. Boxes, lists and tables carry `data-role` (and `data-name`), and `build.py` writes the label next to the reference number: "6-8 QUESTION FOR SVETLANA", "6-6 RULES what every setting declares". Lint warns about any block without one.

Every chapter has an overview picture: one map per page that grows chapter by chapter, with the new piece in rust. Other pictures are illustrations (one narrow case with numbers) or complements (easier seen than read). Each picture's type and job are in the plan, and `build.py` writes "OVERVIEW <job>" above it and a colour key under it, from the D2 classes it uses.

## The cold read

The writer can't un-know what they meant, so they can't judge their own chapter. `coldread.py` gives each chapter to a model (Haiku by default) holding only what a human reader would hold at that point:

- the summaries of the older pages,
- the previous page in full,
- this page from the top through the chapter, without this page's summary and without the chapter's check answers.

It runs `claude -p` with no tools, no CLAUDE.md, no memory and an empty working folder, 3 times per chapter. `repeated.md` is the one to read first: the chapter's job next to what each run learned, the check answers, and only the findings two or more runs share. `report.md` has everything: the terms each run knew only from outside, and its assumptions and questions, grouped by reference number. A finding that repeats across runs is real.

The chapter's own pictures go in as real images. Pictures get two more reads, because you can't see whether a reader uses a picture, only what's lost without it: each picture alone (does it show its job?), and the chapter without each complement picture (does the picture add anything?). `--text-only` skips the pictures for quick rereads.

The first test: the old chapter 1 of a project page framed five products as test cases but showed only outputs. None of 3 runs mentioned any input. After the rewrite, all 3 did, and the runs found two more real gaps.

## Layout

```
SKILL.md              the rules Claude follows
assets/template.html  page skeleton, with the plan block and the summary marker
assets/explainers.css the design system (7 colors, 4 sizes, 2 weights, 3 fonts), light and dark
assets/explainers.js  answers in the page, reading place, Top button, the book
assets/theme.d2       diagram classes
assets/fonts/         fonts D2 embeds in diagrams
scripts/build.py      build step
scripts/check.py      screenshots
scripts/coldread.py   cold read
scripts/pages.py      shared helpers: page order, plan, chapters, summary, plain text
```

## FAQ

### What is a Claude Code skill?

A skill is a folder with a `SKILL.md` file that tells Claude Code how to do one kind of task, plus any scripts and assets it needs. Claude loads it when your request matches the skill's description, or when you type `/html-explain`.

### How is this different from asking an LLM to "explain this codebase"?

A plain prompt gives you a wall of text whose quality you can't check. html-explain fixes the structure (one problem and one fix per chapter), forces real numbers computed from your sources, adds a diagram to every chapter, and tests the result with a context-free model before you read it.

### Do the pages need a server or internet access?

No server. Pages are local HTML files with diagrams inlined as SVG. Web fonts load from Google Fonts and Mermaid loads from a pinned jsDelivr CDN, so those two need a connection; everything else works offline.

### What does the cold read cost?

It calls `claude -p` 3 times per chapter by default, with Haiku as the model. Use `--runs`, `--chapter`, `--text-only` or `--bundle-only` to make it cheaper.

### Can I use it outside Claude Code?

The build scripts are plain Python and work on any folder of pages that follows the template. The writing rules in `SKILL.md` are written for Claude Code.

## License

[MIT](LICENSE) © 2026 JavohirX

## Author

Made by [JavohirX](https://github.com/JavohirX).
