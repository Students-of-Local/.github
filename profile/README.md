<p align="center"><img src="https://raw.githubusercontent.com/Students-of-Local/.github/main/brand/logo-500.png" width="120" alt="Students of Local: blue circle with a cloud cutout and three leaves"></p>

# Students of Local

Open-source local AI studios, tested agent skill suites, and self-hosted tools that run on your own hardware.

## The 6-Saint Agent Skill Suites

Six sharply scoped, open-source skill packs backed by deterministic checkers and paired zero-regression gates. **Model floor:** `DeepSeek-V4.1-Flash-1214` through frontier models (toaster-class `<=3B` local models live in [Project 90](https://github.com/Students-of-Local/project-90-public)).

| Easy Name | Patron Saint | Repository | Core Domain & Deterministic Checkers |
| --- | --- | --- | --- |
| **Hildegard (Creative)** | St. Hildegard of Bingen | [hildegard](https://github.com/Students-of-Local/hildegard) | Pure creative works: posters (with public-archive craft distillation), graphic design, logos, illustration, film, documentaries (Plutarch), animation/motion/Baku, photo/video editing, music, SFX, voice, creative 3D, creative writing |
| **Kolbe (Software & AI)** | St. Maximilian Kolbe | [kolbe](https://github.com/Students-of-Local/kolbe) | Software engineering, responsive web design & UI/UX, full-stack systems, AI/ML & agents, ultrafast performance (`bench_gate.py`), reliability/resilience (`resilience_audit.py`), security (`security_audit.py`), paired zero-regression evals (`eval_gate.py`) |
| **Dunstan (Physical & Hardware)** | St. Dunstan | [dunstan](https://github.com/Students-of-Local/dunstan) | Physical engineering: computers & RTL/FPGA, KiCad PCBs & Backplane, parametric CAD (OpenSCAD, SolidCraft, Forma, Smoothstone), 3D printing, DFM, BOMs, enclosures, architecture (formerly `Gantrel`) |
| **Ivo (Business & Law)** | St. Ivo | [ivo](https://github.com/Students-of-Local/ivo) | Business operations, personal finance, tax, career, contracts, US state law, suppliers, and legal prep backed by deterministic Python math engines (formerly `Homobonus` & `Erastus`) |
| **Aquinas (Academic)** | St. Thomas Aquinas | [aquinas](https://github.com/Students-of-Local/aquinas) | Academic research, literature reviews, citations, scholarly writing, presentations, grants, open textbooks, flashcards, and Socratic study (supersedes `Myelinate`) |
| **Albertus (Science)** | St. Albert the Great | [albertus](https://github.com/Students-of-Local/albertus) | Frontier scientific research, verified chemistry/biology modeling, autonomous `10x` hill-climbing, and mathematical/algorithmic discovery |

### Cross-Saint Hopping (When Work Spans Domains)

Each Saint stays lean by hopping cleanly on overlaps instead of duplicating another domain:
- **Creative web showcases or games:** `Hildegard (Creative)` owns art direction, posters, logos, illustration, motion, and audio; `Kolbe (Software & AI)` owns HTML/CSS/JS/TS engineering, responsive grids, Core Web Vitals, SEO/Agent-Native Web, performance, and security.
- **Hardware + firmware or companion apps:** `Dunstan (Physical & Hardware)` owns schematics, PCBs, pinouts, RTL timing, and enclosures; `Kolbe (Software & AI)` owns firmware, host drivers, protocols, companion dashboards, and security.
- **CAD + studio product renders:** `Dunstan (Physical & Hardware)` keeps CAD/STEP dimensions authoritative; `Hildegard (Creative)` owns Baku/Blender studio lighting, lookdev, and launch film.
- **Hardware BOMs + manufacturing sourcing:** `Dunstan (Physical & Hardware)` validates specs and BOM quantities; `Ivo (Business & Law)` handles supplier vetting, RFQs, Incoterms, tariffs, and contracts.

## Core Tools, Studios & Infrastructure

| Project | Role | What it does |
| --- | --- | --- |
| [Local Studio](https://github.com/Students-of-Local/local-studio) | Studio GUI | Native Mac and Linux app for running coding-agent threads on local and cloud models with a live GPU dashboard |
| [Local Studio Search (`LSS`)](https://github.com/Students-of-Local/local-studio-search) | Default Search | Single-binary Rust + TypeScript MCP agent search, crawl, archive, and media engine (`lss`) with zero API keys and anti-prompt-injection framing |
| [Local Studio Use (`LSB` / `LSC`)](https://github.com/Students-of-Local/local-studio-use) | Default Browser & Computer Use | Browser use (`LSB`) and desktop computer use (`LSC`) for AI agents via Chrome extension, native helper, and MCP server |
| [Tentmaker](https://github.com/Students-of-Local/tentmaker) | Self-Hosted CI | Free, open-source self-hosted CI running GitHub Actions, Forgejo, and GitLab jobs on your own Linux, macOS, and Windows machines in throwaway sandboxes |
| [Isidore](https://github.com/Students-of-Local/isidore) | Verification Infra | Self-hosted, post-quantum-ready P2P AI model verification, adaptive compliance, and crypto-paid inference framework |
| [Project 90](https://github.com/Students-of-Local/project-90-public) | `<=3B` Benchmark | Distilled skills, deterministic checkers, and held-out baselines proving `<=3B` local models (`LFM3-1.7B`) on repetitive tasks |

## 1-Minute Quick Install

Install any Saint skill pack in one command:

```sh
npx skills add Students-of-Local/hildegard   # Hildegard (Creative)
npx skills add Students-of-Local/kolbe       # Kolbe (Software & AI)
npx skills add Students-of-Local/ivo         # Ivo (Business & Law)
npx skills add Students-of-Local/aquinas     # Aquinas (Academic)
npx skills add Students-of-Local/albertus    # Albertus (Science)

# Dunstan (Physical & Hardware) plugin + CAD/hardware CLIs
git clone https://github.com/Students-of-Local/dunstan ~/.local-studio/plugins/dunstan && cd ~/.local-studio/plugins/dunstan && uv tool install -e ./stone && uv tool install -e .
```

Install the default tooling & CI stack (`LSS`, `LSB`/`LSC`, `Tentmaker`):

```sh
# Tentmaker self-hosted CI
curl -fsSL https://raw.githubusercontent.com/Students-of-Local/tentmaker/main/scripts/install.sh | sh && sudo tentmaker setup

# Local Studio Search (LSS)
git clone https://github.com/Students-of-Local/local-studio-search && cd local-studio-search && cargo build --release --bin lss

# Local Studio Use (LSB browser + LSC computer use)
git clone https://github.com/Students-of-Local/local-studio-use && cd local-studio-use && ./scripts/setup-siblings.sh && npm run build && (cd cli && npm run build && npm link) && local-studio-browser setup
```

Work is tracked on the [project board](https://github.com/orgs/Students-of-Local/projects). People and agents both use it; [BOARD.md](https://github.com/Students-of-Local/.github/blob/main/BOARD.md) has the board rules and [CONTRIBUTING.md](https://github.com/Students-of-Local/.github/blob/main/CONTRIBUTING.md) has the repo guidelines.
