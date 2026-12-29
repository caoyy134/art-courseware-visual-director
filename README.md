# Art Courseware Visual Director

English | [简体中文](README.zh-CN.md)

An anti-template **Visual Director Agent Skill (v2.0)** for designing interactive HTML courseware in art, sketching, art history, and anime education.

Instead of letting AI fall back to repetitive SaaS dashboards, generic card grids, or cramped desktop typography, this skill enforces a structured visual-direction workflow grounded in **real lesson assets**, **tactile physical media**, **cross-lesson anti-collision**, **classroom TV legibility**, and **100% offline single-file delivery**.

---

## Why This Skill?

AI-generated presentations and HTML decks frequently suffer from five real-world classroom problems:

1. **Template Fatigue** — Every lesson looks like the same generic top-bar + pill buttons + white shadow-card layout.
2. **Disconnected Colors** — Hard-coded palettes ignore the mood and pigments of the actual artworks shown in class.
3. **Cross-Lesson Repetition** — Consecutive lessons reuse identical light/dark polarity, hues, and navigation skeletons.
4. **Unreadable from the Back Row** — Tiny 11–14px desktop text disappears on 70–80" classroom TVs viewed from 7–8 meters away.
5. **Broken Assets Offline** — External CDNs, remote fonts, or fragile layout reflows fail in air-gapped classrooms and narrow preview panes.

**Art Courseware Visual Director** turns real classroom art-teaching experience into a repeatable, tool-agnostic `SKILL.md` package.

---

## Key Highlights

### 1. Four Explicit Design Dials
Every course brief declares four concrete parameters before a single line of HTML is written—replacing vague prompts like *"make it look more modern"*:

| Dial | Range | Purpose |
| :--- | :--- | :--- |
| `DESIGN_VARIANCE` | `1–10` | Layout freedom (`1–3` academic grid → `4–6` editorial/gallery → `7–10` asymmetric zine/scrapbook) |
| `MOTION_INTENSITY` | `1–10` | Interaction physics (`1–3` calm transitions → `4–7` sliders/flips/perspective → `8–10` foil shimmer/snap motion) |
| `VISUAL_DENSITY` | `1–10` | Spatial density (`1–3` museum whitespace → `4–6` visual split → `7–10` archival pinboard/handbook) |
| `SURFACE_TACTILITY` | Physical medium | Offline CSS/SVG texture anchored in real material (halftone newsprint, PVC sheen, 5mm grid journal, velvet lace, blueprint vellum, plaster wall, etc.) |

### 2. Five-Step Mandatory Workflow (SOP)
- **Step 0 — Cross-Lesson Anti-Collision**: Checks `references/style-registry.json` so a new lesson never repeats the recent 1–2 lessons' *polarity + color family + navigation skeleton*.
- **Step 1 — Asset-First 60-30-10 Color Extraction**: Runs `scripts/analyze_assets.py` on the lesson's real reference images to derive a disciplined 60% neutral base, 30% structural ink, and 10% focal accents.
- **Step 2 — Anti-Template Blacklist & 8 Worldview Container Archetypes**: Bans SaaS-style chrome and rotates through 8 grounded visual worlds (*Gallery Dark Wall*, *Da Vinci Sketchbook*, *Blueprint Drafting Table*, *Indie Zine Comic*, *PVC Ita-Bag Showcase*, *Swiss Bauhaus Poster*, *Ring-Bound Washi Scrapbook*, and *Velvet Ribbon Display*).
- **Step 3 — 3-Direction Style Tile Gate**: Generates a lightweight `style-tiles.html` showing 3 genuinely distinct visual directions with real lesson assets (grid comparison + full-screen preview) before building the full deck.
- **Step 4 — Delivery Self-Check & Style Write-Back**: Verifies JS syntax, zero external requests, dual-viewport proportional scaling (`1920×1080` and narrow `760×780`), and logs the finalized fingerprint back into `references/style-registry.json`.

### 3. Classroom-Ready Guardrails
- **Image-First Minimalism**: Visuals/diagrams occupy **≥ 65%–85%** of the viewport; teacher talk tracks and minute schedules move into companion lesson plans (`*.md`), keeping only an optional floating countdown timer (`T`) on screen.
- **70–80" Classroom TV Typography** (on a fixed `1440×810` virtual stage): Cover `58–68px`, Slide Title `36–44px`, Subtitle `22–26px`, Body `≥ 19px`, Labels/SVG callouts `≥ 15px`. No `vw`/`vh` units inside the stage.
- **Proportional 16:9 Stage Engine**: Scales smoothly via `transform: scale(min(vw/1440, vh/810))` with zero reflow, zero overlap, and zero scrollbars across monitors and side-panel previews.
- **100% Offline Single-File HTML**: Keeps originals in `assets/` and embeds media inline (Base64) with zero CDN or web-font dependencies.

---

## Installation

### Prerequisites
- Python 3.8+ (only required for the color extraction helper script)
- `Pillow` for image palette quantization:

```bash
pip install -r requirements.txt
```

### Add as an Agent Skill

Clone or copy this folder into your AI coding assistant's skills directory:

- **Antigravity**:
  ```bash
  git clone https://github.com/caoyy134/art-courseware-visual-director.git ~/.gemini/config/skills/art-courseware-visual-director
  ```
- **Claude Code / Cursor / Codex / Gemini CLI (and other Agent Skills hosts)**:
  Place the repository inside your host's global or project-level `skills/art-courseware-visual-director/` directory (keeping `SKILL.md` at the folder root).

Once installed, prompt your agent as usual—for example:
> *"Design an interactive offline HTML courseware for a sketching lesson using the images in `./assets/`. Follow the `art-courseware-visual-director` workflow and show me 3 style tiles first."*

---

## Asset Color Extraction CLI

Analyze a folder of reference images and generate a 60-30-10 color recommendation:

```bash
python scripts/analyze_assets.py "<path-to-assets-folder>" --max-images 8
```

Output structured JSON for automated pipelines or agent consumption:

```bash
python scripts/analyze_assets.py "<path-to-assets-folder>" --max-images 8 --json
```

Supported image formats: `.jpg`, `.jpeg`, `.png`, `.webp`.

The report includes:
- Overall atmosphere (polarity, saturation style, warm/cool temperature score)
- Recommended **60-30-10** palette candidates (dominant base, structural ink, accent colors)
- Deduplicated global dominant colors with coverage ratios
- Per-image dimensions, orientation, aspect ratio, and top swatches

---

## Repository Structure

```text
art-courseware-visual-director/
├── SKILL.md                              # Core skill specification (v2.0)
├── README.md                             # English documentation
├── README.zh-CN.md                       # Simplified Chinese documentation
├── requirements.txt                      # Python dependency (Pillow)
├── LICENSE                               # MIT License
├── .gitignore
├── scripts/
│   └── analyze_assets.py                 # 60-30-10 asset color & mood analyzer
└── references/
    ├── style-registry.json               # Clean blank anti-collision registry template
    └── style-registry.example.json       # De-identified example entries
```

> **Tip:** Copy entries from `references/style-registry.example.json` as a format reference when building your own cross-lesson history in `references/style-registry.json`.

---

## Roadmap

- Add sample screenshots of real classroom decks generated with different worldview archetypes
- Provide an optional single-file HTML Base64 packer helper script
- Expand starter templates for `style-tiles.html`

---

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2026 caoyy134.
