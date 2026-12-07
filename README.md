# TesseraCount — complete Full-stack app command-line tool example app

This repository contains the complete source for **TesseraCount**, an open-source command-line tool built with Full-stack app. A single-file, standard-library-only Python CLI that estimates mosaic tile orders: it takes each room's size and tile size, computes area and tile count, applies a grout gap and a waste factor to produce a buyable til…. Everything TesseraCount needs to run is here — code, seed data, install scripts. Apache-2.0-licensed — use TesseraCount commercially, self-host it, or [remix TesseraCount on cenius.ai](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp) to make it yours.


[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE) ![Stack](https://img.shields.io/badge/Stack-Full--stack%20app-3b82f6) [![Built with cenius.ai](https://img.shields.io/badge/Built%20with-cenius.ai-8b5cf6)](https://cenius.ai)

[![Open in cenius.ai](https://img.shields.io/badge/▶%20Open%20%26%20edit%20in-cenius.ai-8b5cf6?style=for-the-badge)](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp)

> **▶ [Open & edit in cenius.ai](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp)** — one click to an editable workspace: describe changes in plain English, get an instant preview, one-click deploy and host. Modifications made on the platform come with full rebrand & relicense rights.

_Local clone? See [Quick start](#quick-start) below. cenius.ai is the zero-setup path._

## Demo

![TesseraCount demo — command-line tool built with Full-stack app](.github/media/hero.gif)

▶ **[Video walkthrough](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp)** — see the app in action on the cenius.ai project page · [MP4 file](.github/media/demo.mp4)

## Screenshots

<img src=".github/media/shot-1.png" width="32%" alt="TesseraCount command-line tool screenshot 1"/> <img src=".github/media/shot-2.png" width="32%" alt="TesseraCount command-line tool screenshot 2"/>

## Features

- Area and tile count estimator
- Grout gap and waste factor
- Cut sheet per room layout

## Quick start

```bash
./install.sh   # installs dependencies + seeds demo data
```

See [`INSTALL.md`](INSTALL.md) for full setup and usage instructions.

## Usage guide

Every walkthrough below is a real, runnable session from this project. Input is
one value per line on stdin; output is plain ASCII on stdout.

### 1. One room, straight lay, no grout line

```bash
printf 'Bathroom floor\n12\n10\n10\n10\n\n10\nn\n10\n' | python3 tesseracount.py
```

The answers in order: name, length 12 ft, width 10 ft, tile 10 x 10 in, grout
gap empty (0), waste 10%, no second room, 10 tiles per box.

```
  Room 1: Bathroom floor
  Area                  17280 sq in (120.0 sq ft)
  Tile coverage         100 sq in (10 x 10 in tile + 0 in grout)
  Tiles before waste    173
  Tiles with waste      191 (10% waste)

  Cut sheet             straight lay, 10 in pitch
    Full tiles per row    14
    Full rows             12
    Edge cut (length)     4 in
    Edge cut (width)      0 in
    Full tiles total      168 (14 per row x 12 rows)
    Edge pieces           12 (10 x 4 in)
    Widest edge cut       4 in
```

Read it as: 172.8 tiles of coverage rounded up to 173, plus 10% waste makes 191,
which is 20 boxes at 10 per box. The 12 ft side holds 14 full tiles and needs one
4 in cut per row; the 10 ft side is 12 clean rows.

### 2. Two rooms in one order

```bash
python3 tesseracount.py < examples/two-room-session.txt
```

_Full guide: [`USAGE.md`](USAGE.md)_

## Architecture

The repository contains 14 files of Full-stack app source, organised under `examples/`. Dependency management and data seeding are both handled by `./install.sh` — run it once, then start the server. For environment-specific setup, see [`INSTALL.md`](INSTALL.md).

## FAQ

### How do I get TesseraCount running locally?

`git clone` + `./install.sh` gets you a running instance — the install script provisions dependencies and demo data. Full steps live in [`INSTALL.md`](INSTALL.md); nothing external is needed to try it.

### Is TesseraCount free for commercial use?

The code is under the Apache-2.0 license, which allows commercial use without restriction. You can build, sell, and deploy it freely. Full text: [LICENSE](LICENSE).

### What technologies are in TesseraCount's stack?

TesseraCount is a Full-stack app application — and this repository holds the complete, runnable source, not a stripped-down sample. Highlights include cut sheet per room layout.

### Can I change TesseraCount without writing code?

[cenius.ai](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp) handles the implementation. Tell it what you want in everyday words, pick up the updated build. No coding needed.

### Is white-labeling TesseraCount allowed?

Yes. The MIT license lets you remove the original branding and ship under your own name. For a guided approach, [remix it on cenius.ai](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp): you get a fresh build with full rebrand and relicense rights.

## License & rebranding

Released under the [Apache License 2.0](LICENSE) (© 2026 Cenius AI) — free for personal and commercial use. The Cenius name/logo are trademarks (see NOTICE).

**Need a customized version?** [Remix this app on cenius.ai](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp) — modifications made on the platform come with **full rebrand & relicense rights** over your derivative.

## Built with cenius.ai

This entire application — code, design, seeded demo data — was generated on **[cenius.ai](https://cenius.ai)** from a plain-English description.

- 🚀 [Build your own app on cenius.ai](https://cenius.ai)
- 🎛️ [Remix TesseraCount on the marketplace](https://cenius.ai/marketplace/p/tesseracount?ref=gh&utm_campaign=tesseracount-webapp) — open it in a workspace, prompt for changes, and ship your own version.

More open-source apps: [the Cenius-ai catalog](https://github.com/Cenius-ai) · [showcase index](https://github.com/Cenius-ai/showcase)
