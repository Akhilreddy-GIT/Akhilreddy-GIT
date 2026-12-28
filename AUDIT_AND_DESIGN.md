# Phase 1 & Phase 2 — Audit and Design System

Audit date: **2026-12-28**  
Audited repository: `https://github.com/Akhilreddy-GIT/Akhilreddy-GIT` (`main` branch)

---

## PHASE 1 — Analysis of the existing GitHub profile README

### 1.1 What is already working

- A recognizable emerald/mint accent (`#58E6C4`) that translates naturally into a Linear/Vercel-style palette.
- Correct personal links to GitHub, LinkedIn, and email in the header.
- An attempt at self-hosted competitive-programming SVG cards via GitHub Actions, with handles separated into `stats-config.json` (`Code_Ninja1512` on LeetCode, `Paradox.exe` on Codeforces).
- Two public project repositories with unusually honest documentation:
  - `CareerAI` documents real features, the live Render URL, and explicit limitations (free-tier SQLite resets on redeploy, single Groq LLM provider, no email verification).
  - `codsoft-todo-backend-fastapi` documents its layer separation, HTTP status codes, validation behavior, and future improvements without claiming they are built.

The redesign preserves these strengths and builds the portfolio narrative around **verified source code and honest engineering trade-offs**.

### 1.2 Live repository facts used in the redesign

GitHub API inspection found **5 public repositories** (none are forks):

| Repository | Verified stack / content | Status used in portfolio |
|:---|:---|:---|
| `CareerAI` | Flask, SQLAlchemy, SQLite, Groq (`llama-3.1-8b-instant`), PyMuPDF, bcrypt, Flask-Limiter, Render | Public · Live demo (demo verified HTTP 200 after a ~34 s cold start) |
| `codsoft-todo-backend-fastapi` | FastAPI, SQLAlchemy, Pydantic, SQLite | Public · Backend project |
| `Problem-Solutions` | C++ solutions across Codeforces, LeetCode, CodeChef, GFG, CSES; SolveBase sync (README snapshot reported 230 solved on 2026-12-23) | Public · Active · Auto-synced |
| `Machine-Learning` | Python, NumPy, Pandas; from-scratch simple linear regression (`MeraLR` class) with scikit-learn `train_test_split` | Public · Early-stage learning |
| `Akhilreddy-GIT` | Profile README repository | Not a project card |

Five other names in your brief — **InternHub**, **Ledger API**, **Secure Enterprise RAG Gateway**, **Interview Simulator**, and **Expiry Scanner** — do **not** have public repositories under `Akhilreddy-GIT` at audit time. (InternHub has descriptive material in your current README, which is cited as a learning scope; the other four are listed strictly as named references without invented features or URLs.)

### 1.3 Visual, technical, and structural weaknesses

#### A. External service fragility (measured, not hypothetical)

The old README references **8 external image hosts**:
`github-readme-stats.vercel.app`, `github-readme-streak-stats.herokuapp.com`, `github-readme-activity-graph.vercel.app`, `readme-typing-svg.demolab.com`, `img.shields.io`, `skillicons.dev`, `komarev.com`, and `raw.githubusercontent.com` (orphan `output` branch).

- `https://github-readme-stats.vercel.app/api?username=Akhilreddy-GIT...` returned **HTTP 503 Service Unavailable** during the audit. The top of your profile relied on a public instance that is currently failing.
- The streak card depends on a legacy Heroku app URL (`...herokuapp.com`) and renders an uncoordinated default theme with CSS font-size pop-in animations.
- Typing text, technology icons, badges, activity graph, and profile-view counter all break independently if their third-party host rate-limits or goes offline.

**Fix:** every image in the new README is served from the profile repository itself (relative `<img src="./assets/...">` plus GitHub raw URLs only for `<picture>` dark/light selection). No third-party image host is contacted when a recruiter views your profile.

#### B. Heavy, off-direction raster assets

The repository contains **8,019,345 bytes (~7.65 MiB)** of raster images:

| File | Size | Problem |
|:---|---:|:---|
| `assets/itachi (1).png` | 5,431,357 B (~5.18 MiB) | Loaded on every profile view; filename contains spaces and parentheses; anime theme conflicts with the Linear/Vercel direction |
| `assets/Media.jpg` | 1,531,555 B | Unreferenced in `main` README |
| `assets/itachi.png` | 1,056,432 B | Unreferenced duplicate asset |
| `assets/hero.png` | 1 B | Broken/empty 1-byte artifact |

**Decision:** replace the Itachi banner rather than try to force anime art into a precision engineering aesthetic. Keep Itachi only in personal repositories if you want; for a recruiter-facing profile, an original system-topology banner is stronger. The complete new SVG system is **425,377 B (~415 KiB) across all 31 dark, light, and link assets combined**, and a browser loads only one theme variant — **~214,751 B (~210 KiB) initial image payload**, roughly **25× smaller than the old banner alone**.

#### C. Misleading or unlinked project cards

- All 6 featured-project `<img>` cards say `↗ explore` inside the SVG, but **none is wrapped in `<a href="...">`** — they are not clickable. The `explore` label promises an interaction that does not exist.
- `careerai.svg` labels CareerAI `● building`, although its repository documents a deployed application with 12 modules. Meanwhile CareerAI's real `onrender.com` demo link was never surfaced on the profile.
- `Machine-Learning` is a live public repository but was omitted from the project showcase, while several cards for unlinked projects took prime space with only a generic one-line description.
- Project SVG cards are fixed `760×230` canvases rendered at `width="49%"`. Inside GitHub's ~830 px content column, two-up placement renders each card at roughly 400 px wide, scaling a 16 px label down to **~8.4 px** and 13 px footer text to **~6.8 px**.
- The competitive-programming cards repeat the same mistake: two `760×260` cards at `width="48%"` scale 14 px labels to **~7.3 px** on desktop, and smaller on mobile.

**Fix:** full-width `1200×316` project cards with large sans/mono typography, explicit `Repo` and `Live demo` HTML links underneath, clickable cards, problem/architecture/decision structure, and verification status.

#### D. Broken identity and profile-link accuracy

- Footer LeetCode and Codeforces buttons point to `https://leetcode.com/` and `https://codeforces.com/` — platform homepages — even though your real handles are already configured in `stats-config.json`. Your handles also verified live via both official APIs (`Code_Ninja1512` and `Paradox.exe` both belong to Akhil's public profiles, consistent with `Problem-Solutions` linking `Paradox.exe`).
- The GitHub user API currently returns `"name": null` and `"bio": null` on your account — GitHub's own profile header therefore does not display your name.
- `2nd Year CS` is hardcoded in a table cell and will go stale. Graduating year (`2029`) is the durable fact.

#### E. Template noise and visual clutter

- Repeated tagline (`BUILD • LEARN • SOLVE • REPEAT`) appears three times (typing SVG, `identity.svg`, footer).
- Identity is shown three ways back-to-back: `identity.svg` banner, a `whoami` code block, and a 5-column emoji summary table.
- Roughly two dozen emojis across headings, tree output, learning table, and an ASCII `IDEA → BUILD → BREAK` loop. Emoji glyphs have inconsistent monospace advance widths, causing box-drawing diagrams to misalign on mobile.
- Rainbow brand badges (`#EA4335` Gmail red, LinkedIn blue, LeetCode orange) fight the restrained dark-emerald direction.
- `skillicons.dev` rows plus shields.io badges form a generic icon wall. One badge uses the wrong brand logo: `LangChain-...&logo=chainlink` displays the **Chainlink** cryptocurrency logo, not LangChain.
- `komarev.com` profile-view counter adds a third-party tracking pixel with no value to an engineering recruiter.

#### F. Redundant analytics and fragile workflows

- Four separate GitHub analytics images (stats, streak, top languages, activity graph) plus a contribution snake duplicate metrics and styling languages.
- `github-readme-stats` URL requests `count_private=true`, but a public unauthenticated Vercel instance cannot truthfully count your private repositories without a properly scoped token.
- Existing workflow `.github/workflows/profile-visuals.yml` splits publishing across two mechanisms:
  - Snake uses `Platane/snk` plus `crazy-max/ghaction-github-pages@v3.1.0` to publish to an orphan `output` branch.
  - Stats commits to `main` on every run. GitHub commits show near-daily `chore: refresh competitive programming stats` bot commits even when numbers barely change.
- `scripts/generate_stats.py` catches exceptions and overwrites the card content with `("Status", "temporary API error")` and a truncated error string. A single LeetCode Cloudflare block during a scheduled run **destroys the last known-good stats on the public profile** until a later run succeeds.
- Dark/light `<picture>` support existed only for the snake; custom dark-background cards were forced onto light-mode pages unchanged.

#### G. Honesty and positioning

Your brief explicitly states you are a student continuously building skills. The new README avoids senior-engineer framing, omits unverified achievements/certifications, distinguishes current learning from completed work, labels architecture diagrams as conceptual models, and links project cards to repositories whose READMEs substantiate the claims.

---

## PHASE 2 — Original design system

### 2.1 Visual concept: “Trace / System Studio”

A quiet charcoal studio interface built around **systems, traces, and evidence**:
- Near-black canvas rather than pure `#000000`, so cards and borders layer cleanly.
- One primary accent family (mint/emerald) and one supporting signal color (cyan). Amber appears only for “exploring / cached snapshot” states.
- Technical grid patterns appear sparingly (hero and subtle dividers), never behind dense body text.
- No anime artwork, rainbow icon rows, emoji section headers, or decorative horizontal rules between every section.

### 2.2 Color palette (WCAG verified)

| Token | Dark | Light | Role |
|:---|:---|:---|:---|
| `canvas` | `#0B0F14` | `#FFFFFF` | Outer card background |
| `surface` | `#101720` | `#F6F8FA` | Panel / card fill |
| `elevated` | `#16212D` | `#EBF0F5` | Chips and inner modules |
| `border` | `#243242` | `#D5DEE8` | 1.2–2 px hairlines |
| `text` | `#EDF3F5` | `#0E1722` | Primary headings and figures |
| `secondary` | `#B2C1CE` | `#344454` | Body prose |
| `muted` | `#8A9BAA` | `#556676` | Metadata and captions |
| `mint` | `#58E6C4` | `#087A5B` | Primary accent (light variant darkened for contrast) |
| `emerald` | `#34D399` | `#0B8A63` | Secondary positive signal |
| `cyan` | `#38BDF8` | `#0369A1` | Data/AI signal |
| `amber` | `#F5C451` | `#8A5A00` | Learning / cached-status state |

`scripts/validate_profile.py` enforces **WCAG AA ≥ 4.5:1** for all six text/accent foreground tokens against all three background tokens (`canvas`, `surface`, `elevated`) in both themes. Measured minimum is **4.64:1** (`light mint` on `elevated`); dark-mode body text exceeds 6.3:1 and primary text exceeds 14.5:1.

### 2.3 Typography

SVG images on GitHub cannot load external web fonts reliably, so all graphics use cross-platform stacks:

- **Display / prose:** `'Inter','Segoe UI',system-ui,-apple-system,BlinkMacSystemFont,sans-serif` (14–96 px, weights 500–800).
- **Mono / engineering labels:** `'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace` (11–23 px, letter-spacing 0.8–1.6 px on uppercase micro-labels).
- **Glyph rule:** vector `<path>` geometry is used for arrows and icons instead of Unicode arrow glyphs, after preview testing showed tofu-box fallback in default Cairo fonts.
- **Markdown layer:** standard GitHub headings (`##`) and real Markdown tables carry key information outside SVGs so browser zoom, search, translation, and screen readers work normally.

### 2.4 Spacing, shape, and layout

- **Base unit:** 4 px spacing scale; card outer margins 24–36 px; internal padding 28–36 px.
- **Corner radii:** 22 px outer banner, 18 px panels, 14–16 px cards, 8–11 px chips/nodes.
- **Borders:** 1.2–2 px solid `border` color; accent bars (5 px) used only on project cards.
- **Grid alignment:** bento columns at exact arithmetic spacing (e.g., 5 columns × 216 px + 4 gaps × 18 px + 2 margins × 24 px = 1200 px). Roadmap and flow nodes are programmatically checked for label length and chip-row count.
- **Responsive rule:** full-width `1200 px` viewBox cards with no two-up tiny-text cards. Critical facts also appear in real Markdown.

### 2.5 Component vocabulary

1. **Hero banner (`hero-{dark,light}.svg`):** oversized name, cursor blink, engineering tagline, metadata bar, and animated 4-node system-topology trace (`API`, `AI`, `SQL`, `CI` orbiting a `PY` core).
2. **Social pills (`assets/links/*.svg`):** monochrome dark buttons with local vector arrowheads, wrapped in real `<a>` tags so clicks always work (internal SVG links inside `<img>` are not clickable on GitHub).
3. **Terminal identity (`identity-*`):** static readable terminal output (never flashes invisible during loop resets) with blinking prompt cursor and four concise direction cards.
4. **Project product cards (`projects/*`):** status pill with semantic accent, problem statement, 4-node architecture flow with vector arrowheads, wrapped tech chips, decision callout, and repo path footer.
5. **Request lifecycle (`engineering-architecture-*`):** 6-layer boundary flow with moving packet dots and bottom cross-cutting principles. Explicitly labeled `CONCEPTUAL MODEL`.
6. **Build loop (`engineering-philosophy-*`):** elliptical 7-node loop (overlap-tested in code) with two traveling signals and three principle cards.
7. **Trajectory roadmap (`learning-trajectory-*`):** horizontal progress tracks across four phases with explicit `Current focus` / `Building depth` / `Exploring next` legend and an honesty caption.
8. **Analytics (`assets/generated/*`):**
   - `github-overview`: 4 non-redundant KPIs + public-repo byte-weighted language mix.
   - `snake`: the contribution calendar *and* animated SMIL snake combined into a single panel (eliminates separate duplicate heatmap).
   - `cp-stats`: one symmetric two-panel card for LeetCode and Codeforces.

### 2.6 Motion and animation direction

- **Technology:** SVG SMIL (`<animate>`, `<animateMotion>`) only. No `<script>`, no `<foreignObject>`, no CSS layout dependencies sanitized by GitHub, no external JS.
- **Purposeful motion:**
  - Cursor blink signals a live terminal without moving text.
  - Packets along topology/request paths illustrate data flow.
  - Orbiting dot illustrates iteration around a closed loop.
  - Snake illustrates contribution history rather than merely decorating a border.
  - Project cards are intentionally **static** to feel like serious product documentation and load instantly.
- **Static-frame correctness:** every animated element has sensible initial `cx`/`cy`/opacity values. Even if SMIL is disabled or a static renderer takes a first frame, no text disappears and no shapes pile up at `(0,0)`.
- **Performance:** the snake compresses collinear grid points into corners and supplies matching `keyPoints`/`keyTimes` for constant pixel speed — ~32 KB per theme instead of ~188 KB of unoptimized frame lists. Motion was verified at multiple timestamps (`t=0s, 3s, 6s`) in headless Chromium.

### 2.7 Dark/light strategy

Every primary graphic has `-dark.svg` and `-light.svg` variants. The README uses GitHub's supported `<picture>` pattern:
- `<source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Akhilreddy-GIT/Akhilreddy-GIT/main/...">`
- `<source media="(prefers-color-scheme: light)" srcset="...">`
- Fallback `<img src="./assets/...-light.svg">` with descriptive `alt` text and relative local path.

Social pills use a dark button surface that remains legible on both dark and light page themes.
