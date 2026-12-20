# PythonFerrofluidTerminal

**Web version:** https://ferrofluid-three.sudarshantechlabs.com

![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3](https://img.shields.io/badge/python-3-blue) ![Terminal](https://img.shields.io/badge/platform-terminal-lightgrey)

> A steel dish of glossy black ferrofluid that rises into spikes under a moving magnet, drawn in the terminal with 24-bit colour upper half blocks.

PythonFerrofluidTerminal is a Python terminal version of ThreeJSFerrofluid. It renders a dish, table and magnetic spikes as a coloured half-block picture.

## Overview

`ferrofluid.py` ports the page's per-frame magnet movement, field-strength easing, and ferrofluid surface height equations. The view uses upper half-block cells, with distinct RGB colours for the top and bottom pixel.

## Features

- A magnet that moves with the idle animation, pointer clicks or arrow keys.
- Hexagonal spike field with page strength, height, spacing and roughness settings.
- Space lowers the magnet and raises the field.
- Snapshot, self-check, twin-check and benchmark modes.

## Usage

```sh
python3 -B ferrofluid.py
```

## Keys

- SGR mouse click: aim magnet and press while held
- Arrow keys: move magnet
- `Space`: lower magnet
- `+` / `-`: strength up / down
- `H` / `J`: spike height up / down
- `S` / `A`: spacing up / down
- `R` / `F`: roughness up / down
- `M`: show or hide magnet
- `Q` or `Esc`: quit

## Options

- `--at T`: print a plain-text frame at time T
- `--seed N`: accepted seed; the page frame contains no random draws
- `--strength X`, `--height X`, `--spacing X`, `--roughness X`: set page controls
- `--selftest` / `--selftest-control`: known-answer check / deliberate failure
- `--dump N`: emit N frame states as JSON
- Hidden: `--bench N`: measure N rendered frames

## Requirements

- Python 3, standard library only
- POSIX terminal for live key and mouse input

## How It Works

- **Page logic.** The `PAGE` section ports the animation loop's state updates and the `ferroHeight` surface equation. The Node twin check extracts the actual page `frame()` function and compares every frame.
- **Rendering.** Each cell contains two vertical square pixels. The terminal drawing samples the page's height field and uses a compact material approximation because the page's three.js shader and HDR environment need a GPU renderer.
- **Controls.** Terminal keys map the web panel sliders to discrete steps. SGR mouse coordinates aim at the dish; press and release update the lower magnet state.

## Checks

```sh
python3 -B ferrofluid.py --selftest
python3 -B ferrofluid.py --selftest-control
node checks/js-twin.mjs
node checks/js-twin.mjs --control
COLUMNS=120 LINES=40 python3 -B ferrofluid.py --at 3
COLUMNS=30 LINES=10 python3 -B ferrofluid.py --at 1
COLUMNS=120 LINES=40 python3 -B ferrofluid.py --bench 90
```

## Tech Stack

- **Language**: Python 3, standard library only
- **Rendering**: 24-bit ANSI upper half blocks
- **Input**: POSIX terminal keys and SGR mouse reports
- **Maths**: hexagonal grid, Gaussian field and page height function
- **Build**: none

## License

MIT © 2026 Sudarshan Kishor Chaudhari (SudarshanTechLabs) — see [LICENSE](LICENSE).

---

## About

I'm Sudarshan Kishor Chaudhari, a Senior Quality Engineer, Test Automation specialist, and AI systems builder based in Bangkok, Thailand.

I have 13+ years of experience in software quality engineering, working across SaaS, fintech, gaming, web, mobile, cloud, and digital signage platforms. My background combines hands-on test automation with QA leadership, test strategy, CI/CD, release quality, production investigation, and cross-platform validation.

Alongside my professional QA career, I run [SudarshanTechLabs](https://sudarshantechlabs.com/), my independent engineering and product lab where I design, build, test, and ship software across Android, web, AI, cybersecurity, developer tooling, and cross-platform applications.

### What I work on

- ⚙️ **Quality Engineering & Test Automation** — Playwright, Selenium, Cypress, Appium, API testing, automation frameworks, end-to-end testing, CI/CD, release gates, GitHub Actions, risk-based testing, and production validation
- 🤖 **AI Systems & Automation** — AI agents, multi-agent orchestration, MCP servers, AI-assisted QA, prompt tooling, developer workflows, automation systems, and Claude Code plugins
- 📱 **Mobile & Cross-Platform Applications** — Android applications built with Kotlin and Jetpack Compose, Google Play releases, automated build and publishing pipelines, and cross-platform development spanning iOS, web, Windows, and macOS
- 🌐 **Web Applications & Platforms** — Full-stack applications using Next.js, TypeScript, Firebase, Cloudflare, REST APIs, and modern web infrastructure
- 🛠️ **Developer Tooling & CLI Engineering** — Rust, Python, TypeScript, CLI utilities, multi-repository tooling, build automation, release tooling, and engineering productivity systems
- 🛡️ **Cybersecurity & Observability** — Threat detection, log analysis, security auditing, vulnerability assessment, monitoring, and security-focused developer tools
- 📺 **Digital Signage & Device Platforms** — Content validation, playback testing, device compatibility, production investigation, monitoring, and QA across diverse hardware and operating-system environments

My work sits at the intersection of quality engineering, automation, AI, and software development. I approach products with a QA mindset from the beginning: understanding failure modes, designing for testability, automating repetitive work, and building release confidence into the engineering process.

Through SudarshanTechLabs, I also build products and tools from idea to production, covering architecture, development, testing, CI/CD, automation, monitoring, and ongoing maintenance.

🌐 [sudarshantechlabs.com](https://sudarshantechlabs.com/) · 💼 [LinkedIn](https://linkedin.com/in/sudarshan-chaudhari) · 🐙 [GitHub](https://github.com/SUDARSHANCHAUDHARI) · ✉️ [sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)
