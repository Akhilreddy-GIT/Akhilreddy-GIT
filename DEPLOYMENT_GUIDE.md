# Phase 6 & Phase 7 — Repository Placement, Deployment, and Verification

This package is complete and pre-seeded with real data fetched on **2026-12-28**. Your profile renders correctly as soon as the files are pushed — you do **not** have to wait for the first GitHub Actions run.

---

## PHASE 6 — Exact repository structure and file placement

### 6.1 Target structure

Your GitHub profile README repository is **`Akhilreddy-GIT/Akhilreddy-GIT`** (a special repository named identically to your username). Place every file below at the **root** of that repository, preserving relative paths:

```text
Akhilreddy-GIT/
├── README.md                              # Complete new profile README (overwrites old README)
├── AUDIT_AND_DESIGN.md                    # Phase 1 audit + Phase 2 design spec (documentation, not rendered on profile)
├── DEPLOYMENT_GUIDE.md                    # This guide (optional on GitHub; safe to keep in root or docs/)
├── stats-config.json                      # Overwrite existing: public GitHub / LeetCode / Codeforces handles
├── config/
│   └── projects.json                      # Single source of truth for featured cards and unlinked references
├── data/
│   └── stats-snapshot.json                # Last-known-good verified stats snapshot used by cache fallback
├── assets/
│   ├── hero-dark.svg                      # Custom cinematic engineering banner (dark)
│   ├── hero-light.svg                     # Custom cinematic engineering banner (light)
│   ├── identity-dark.svg                  # Terminal whoami + direction cards (dark)
│   ├── identity-light.svg                 # Terminal whoami + direction cards (light)
│   ├── engineering-architecture-dark.svg  # 6-stage request lifecycle trace (dark)
│   ├── engineering-architecture-light.svg # 6-stage request lifecycle trace (light)
│   ├── engineering-philosophy-dark.svg    # Iterative build-loop illustration (dark)
│   ├── engineering-philosophy-light.svg   # Iterative build-loop illustration (light)
│   ├── learning-trajectory-dark.svg       # Honest learning-stage roadmap (dark)
│   ├── learning-trajectory-light.svg      # Honest learning-stage roadmap (light)
│   ├── tech-ecosystem-dark.svg            # 5-category bento technology map (dark)
│   ├── tech-ecosystem-light.svg           # 5-category bento technology map (light)
│   ├── links/
│   │   ├── github.svg                     # Monochrome clickable social pill
│   │   ├── linkedin.svg
│   │   ├── email.svg
│   │   ├── leetcode.svg
│   │   └── codeforces.svg
│   ├── projects/
│   │   ├── careerai-dark.svg              # 4 verified public projects, each dark + light
│   │   ├── careerai-light.svg
│   │   ├── todo-api-dark.svg
│   │   ├── todo-api-light.svg
│   │   ├── problem-solutions-dark.svg
│   │   ├── problem-solutions-light.svg
│   │   ├── machine-learning-dark.svg
│   │   └── machine-learning-light.svg
│   └── generated/
│       ├── github-overview-dark.svg       # Generated KPI + language mix cards
│       ├── github-overview-light.svg
│       ├── snake-dark.svg                 # Animated contribution calendar + trace
│       ├── snake-light.svg
│       ├── cp-stats-dark.svg              # LeetCode + Codeforces two-panel card
│       └── cp-stats-light.svg
├── scripts/
│   ├── theme.py                           # Shared palette, typography, contrast, SVG primitives
│   ├── generate_static_assets.py          # Deterministic generator for the 6 static graphic pairs + link pills
│   ├── generate_projects.py               # Project card generator + README marked-block synchronizer
│   ├── generate_stats.py                  # GitHub/LeetCode/Codeforces fetchers, cache fallback, SMIL snake
│   └── validate_profile.py                # Strict offline QC validator
├── tests/
│   ├── __init__.py                        # Test package marker (needed by unittest discovery)
│   └── test_generators.py                 # 8 unit tests: parsing, streaks, cache, geometry, URLs, idempotency
└── .github/
    └── workflows/
        └── profile-assets.yml             # Single least-privilege refresh + test + validate workflow
```

`scripts/` uses **only the Python standard library**. No `requirements.txt`, no `pip install`, and no virtual environment are needed on GitHub Actions (`ubuntu-latest` includes Python 3.12). Locally, use **Python 3.11 or newer**.

### 6.2 Legacy files to remove from the repository

These belong to the old design and should be deleted so they do not conflict with or bloat the new setup:

| Legacy path | Why remove it |
|:---|:---|
| `.github/workflows/profile-visuals.yml` | **Must be deleted or disabled before deploying.** Otherwise the old workflow keeps running daily, overwriting root CP SVGs and pushing to the `output` branch. |
| `assets/leetcode-stats.svg`, `assets/codeforces-stats.svg` | Old root-level cards; new cards live in `assets/generated/cp-stats-*.svg`. |
| `assets/careerai.svg`, `assets/internhub.svg`, `assets/interview-simulator.svg`, `assets/todo-api.svg`, `assets/expiry-scanner.svg`, `assets/problem-solutions.svg` | Old unlinked root-level cards; replaced by `assets/projects/*`. |
| `assets/identity.svg` | Old single dark-only identity strip; replaced by `identity-dark/light.svg`. |
| `assets/itachi (1).png`, `assets/itachi.png`, `assets/Media.jpg`, `assets/hero.png` | ~8.02 MB of unused/off-direction raster files, including a 1-byte `hero.png`. Back them up locally first if you want to keep the artwork elsewhere. |

The `output` branch is no longer referenced by the new README. After verifying the new profile, you can delete that remote branch.

### 6.3 Recommended GitHub profile metadata (outside README)

During the audit, GitHub's API returned `"name": null` and `"bio": null` for `Akhilreddy-GIT`. That leaves your GitHub profile header nameless even with a polished README.

Go to **GitHub → avatar → Settings → Public profile** and set:

- **Name:** `Akhil` (or `Karumuru Nagasai Akhil Reddy`)
- **Bio:** `CSE ’29 · Backend engineering & applied AI · Python, FastAPI, SQL, LLMs · Learning and building in public`
- **Location:** `Andhra Pradesh, India`
- **Links (blog/website field or profile README links):** your LinkedIn URL

---

## PHASE 7 — Deployment and verification guide

### 7.1 Prerequisites

- A local clone of `https://github.com/Akhilreddy-GIT/Akhilreddy-GIT` (or GitHub's web upload interface).
- Python 3.11+ only if you want to regenerate/validate locally before pushing.
- No API keys and no personal access tokens.

### 7.2 Step 1 — Back up the current profile

Using Bash or **Git Bash** on Windows:

```bash
git clone https://github.com/Akhilreddy-GIT/Akhilreddy-GIT.git
cd Akhilreddy-GIT

# Create a remote backup branch you can restore from at any time
git checkout -b backup/before-redesign
git push -u origin backup/before-redesign
git checkout main
git pull origin main
```

### 7.3 Step 2 — Copy the new package and remove legacy files

From the directory containing this unpacked package (`Akhilreddy-GIT-profile/`), copy its contents into your local clone, **overwriting `README.md` and `stats-config.json`**.

Then run from the repository root (Git Bash / Linux / macOS):

```bash
git rm -f .github/workflows/profile-visuals.yml \
  assets/leetcode-stats.svg assets/codeforces-stats.svg \
  assets/careerai.svg assets/internhub.svg assets/interview-simulator.svg \
  assets/todo-api.svg assets/expiry-scanner.svg assets/problem-solutions.svg \
  assets/identity.svg \
  "assets/itachi (1).png" assets/itachi.png assets/Media.jpg assets/hero.png
```

Equivalent PowerShell cleanup (run from your local clone after copying files):

```powershell
$legacy = @(
  ".github/workflows/profile-visuals.yml",
  "assets/leetcode-stats.svg", "assets/codeforces-stats.svg",
  "assets/careerai.svg", "assets/internhub.svg", "assets/interview-simulator.svg",
  "assets/todo-api.svg", "assets/expiry-scanner.svg", "assets/problem-solutions.svg",
  "assets/identity.svg", "assets/itachi (1).png", "assets/itachi.png",
  "assets/Media.jpg", "assets/hero.png"
)
git rm -f $legacy
```

### 7.4 Step 3 — Run local verification before pushing

From your repository root:

```bash
# Regenerate deterministic static and project SVGs and sync README project block
python3 scripts/generate_static_assets.py
python3 scripts/generate_projects.py

# Offline render from the seeded real snapshot (no network needed)
python3 scripts/generate_stats.py --cache-only

# Optional: fetch fresh live stats right now from your local IP (recommended once to seed fresh numbers)
# python3 scripts/generate_stats.py

# Run the unit tests and strict validator — both must exit with code 0
python3 -m unittest discover -s tests -v
python3 scripts/validate_profile.py
```

Expected validator output:

```text
PROFILE VALIDATION PASSED: 31 valid SVGs (... KiB total), all local/remote asset mappings verified, zero external image hosts, WCAG AA contrast OK, no placeholders, least-privilege workflow OK.
```

Commit and push:

```bash
git add .
git commit -m "feat: redesign GitHub profile with self-hosted SVG portfolio"
git push origin main
```

All referenced asset paths in `README.md` are **new filenames**, so GitHub's Camo image proxy fetches them fresh rather than serving cached copies of old graphics.

### 7.5 Step 4 — Check GitHub Actions settings and run the workflow once

1. Open `https://github.com/Akhilreddy-GIT/Akhilreddy-GIT/settings/actions`.
2. Under **Workflow permissions**, ensure either:
   - the workflow's own `permissions: contents: write` block is honored, or
   - **Read and write permissions** is selected if your repository policy forces `GITHUB_TOKEN` to read-only by default.
   - Under **Workflow permissions / Action permissions**, allow GitHub Actions (`actions/checkout@v7` is the only third-party action used).
3. Open the **Actions** tab → **Refresh profile assets** workflow → **Run workflow** (`Branch: main`).
4. Confirm every step is green:
   - **Generate static SVGs and project cards**
   - **Refresh GitHub, LeetCode, and Codeforces SVGs**
   - **Run unit tests**
   - **Validate README, SVGs, links, and workflow**
   - **Commit updated assets (if changed)**
5. If live stats are unchanged from the pre-seeded snapshot, the commit step logs `All generated assets already up to date.` — that is success, not a skipped refresh.

### 7.6 Step 5 — Verify live profile rendering

Check each item:

- Open `https://github.com/Akhilreddy-GIT` in a desktop browser (not only repository preview) — profile README renders at full profile width here.
- Switch GitHub theme between **Dark** and **Light** (`Settings → Appearance`) and confirm hero, cards, diagrams, and stats switch cleanly.
- Resize the browser to ~390 px mobile width (or open on the GitHub mobile app) and confirm real Markdown text below graphics is readable.
- Click all **5 hero social pills** (GitHub, LinkedIn, Email, LeetCode, Codeforces). Confirm LeetCode lands on `Code_Ninja1512` and Codeforces on `Paradox.exe`.
- Click each **project card image** and its text `Repository:` link. Open CareerAI's **Live demo** link and confirm the note explains cold-start delay and ephemeral demo SQLite.
- Expand the `<details>` section **Referenced tracks whose public repository links are not yet listed** to confirm honest statuses.
- Verify raw asset URLs return HTTP `200`:

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://raw.githubusercontent.com/Akhilreddy-GIT/Akhilreddy-GIT/main/assets/hero-dark.svg
curl -s -o /dev/null -w "%{http_code}\n" https://raw.githubusercontent.com/Akhilreddy-GIT/Akhilreddy-GIT/main/assets/generated/cp-stats-dark.svg
```

Both should print `200`. After 24 hours, optionally delete the obsolete orphan branch:

```bash
git push origin --delete output
```

---

## Secrets, permissions, and configuration

### Required secrets

**None.** The workflow uses only GitHub's automatically provisioned `GITHUB_TOKEN` (referenced in workflow syntax as `${{ secrets.GITHUB_TOKEN }}` — this token is injected by GitHub for every workflow run and is **not** a personal access token you create).

- `GITHUB_TOKEN` is used inside `generate_stats.py` only to give `api.github.com` requests a higher rate limit (1,000 requests/hour vs 60/hour unauthenticated).
- LeetCode uses its public GraphQL endpoint; Codeforces uses its public REST API. Neither needs a secret in this setup.
- Never commit personal passwords, session cookies, or LLM API keys into `stats-config.json` or workflow YAML.

### Permissions model

The workflow declares at top level:

```yaml
permissions:
  contents: write
```

It requests **only** repository-content write access because generated SVGs are committed back into `main`. It requests no `issues`, `packages`, `pull-requests`, `deployments`, or `pages` write permissions and uses no third-party deployment action.

Other built-in safeguards:

- `concurrency: group: profile-assets` with `cancel-in-progress: false` prevents overlapping runs from pushing conflicting commits.
- Commits made with the built-in `GITHUB_TOKEN` do **not** trigger new `push` workflow runs under GitHub's recursion-prevention rule — so committing refreshed SVGs to `main` cannot cause an infinite loop.
- `python3 scripts/generate_stats.py` exits `0` on transient upstream API failures (while recording them in `$GITHUB_STEP_SUMMARY` and stderr) so cached cards stay published. Unit-test or validator failures **do** fail the workflow and block a broken commit.

### `stats-config.json` — handles

```json
{
  "github": "Akhilreddy-GIT",
  "leetcode": "Code_Ninja1512",
  "codeforces": "Paradox.exe"
}
```

If you change a handle later, **also update the matching profile links in `README.md`** (the hero pill `<a href>` and the Competitive Programming table). `validate_profile.py` intentionally cross-checks `stats-config.json` against the README links so the old bug (homepage buttons despite configured handles) cannot silently return.

### `config/projects.json` — project cards and links

`README.md` between `<!-- PROJECTS:START -->` and `<!-- PROJECTS:END -->` is managed by `scripts/generate_projects.py`. Do not hand-edit inside those markers — run the script instead.

Each entry in `featured` supports:

| Field | Rule |
|:---|:---|
| `slug` | Unique lowercase kebab-case (`[a-z0-9-]+`); controls `assets/projects/{slug}-{dark,light}.svg` filenames |
| `name`, `status` | Display title and status label (`status` containing `learning`, `early`, or `reference` renders cyan; otherwise mint) |
| `repo_url` | Required for featured cards; must start with `https://github.com/` and cannot contain placeholders |
| `demo_url`, `demo_note` | Optional (`null` omits). Use `demo_note` to disclose cold starts, ephemeral DBs, or preview status |
| `problem` | Must wrap into at most **2 lines at width 62** |
| `decision` | Must wrap into at most **2 lines at width 68** |
| `flow` | **Exactly 4** short labels, **≤10 characters each**, for the architecture nodes |
| `stack` | Chip list that must fit into **at most 2 rows** inside the card |

The generator raises a clear `ValueError` if any text would overflow or truncate — it never silently cuts off words.

**Promoting a referenced project to a full card (example: InternHub):**

1. Publish the repository on GitHub and copy its real URL.
2. Remove the `InternHub` object from `"references"` in `config/projects.json`.
3. Add it to `"featured"` with verified facts only (problem it solves, real architecture flow, real stack, real decision, status such as `"Public · In progress"`).
4. Run:
   ```bash
   python3 scripts/generate_projects.py
   python3 scripts/validate_profile.py
   git add README.md config/projects.json assets/projects
   git commit -m "docs: feature InternHub with verified repository link"
   git push
   ```

---

## How the automation works

| Trigger | Behavior |
|:---|:---|
| **Schedule** `23 2 * * *` | Runs daily at 02:23 UTC (off-peak minute). Refreshes all cards and tests. |
| **Push to `main`** | Regenerates and validates after you edit README, config, or scripts. |
| **Manual `workflow_dispatch`** | Re-run anytime from GitHub's Actions tab. |

Data and failure behavior:

- **GitHub:** public profile/repos API (languages weighted by bytes across non-fork repos) and public contribution calendar HTML (`github.com/users/<user>/contributions`). The calendar is labeled **public contributions** so private work is never implied. Streak math grants the current day a grace period (an incomplete today does not reset yesterday's active streak).
- **LeetCode:** official GraphQL `submitStatsGlobal`, plus `userCalendar` and `userContestRanking` (secondary query failures are isolated so solved counts still render).
- **Codeforces:** official `user.info`, paginated `user.status` (deduplicating accepted problems), and `user.rating` (contest count). A 2-second pause is added between pages to respect Codeforces rate guidance.
- **Caching (`data/stats-snapshot.json`):** each source updates independently. If LeetCode or Codeforces rate-limits a GitHub datacenter IP, the previous successful data and `verified_at` date are kept, and the card footer changes to `Cached snapshot · last verified YYYY-MM-DD`. Error strings never replace numbers.
- **GitHub's 60-day schedule rule:** GitHub automatically disables scheduled workflows in repositories with no activity for 60 days. Manually running `workflow_dispatch` re-enables future runs (and scheduled runs themselves count as activity in most cases, but a manual run always reactivates).

---

## Troubleshooting

| Symptom | Likely cause | Exact fix |
|:---|:---|:---|
| Workflow `git push` fails with 403 / permission denied | Repository Actions policy restricts `GITHUB_TOKEN` to read-only | Settings → Actions → General → Workflow permissions → select **Read and write permissions** → Save. Re-run workflow. |
| LeetCode or Codeforces card shows `Cached snapshot` | Cloudflare/upstream blocked the GitHub Actions runner IP | This is expected occasional behavior and safe by design. Run `python3 scripts/generate_stats.py` locally from your home network and push the updated `data/` + `assets/generated/` files to seed fresh numbers. |
| Old workflow still commits daily / snake branch keeps updating | `.github/workflows/profile-visuals.yml` was not removed or is still enabled | Delete the file on `main` and check **Actions** tab to disable any lingering workflow. |
| Images appear unchanged right after a stats commit | Browser or GitHub Camo cache TTL on stable raw URLs | Hard refresh (`Ctrl+F5`) and check the file directly on GitHub under `assets/generated/` to confirm the new commit is present. |
| Project generator raises `Text too long` | `problem`/`decision` exceeds 2 wrapped lines | Tighten wording in `config/projects.json` (more concise technical prose fits the card layout better than truncation). |
| Validator reports broken local asset | A referenced SVG was deleted or renamed by hand | Run all three generator scripts again, then `python3 scripts/validate_profile.py`. |
| `python3 -m unittest discover -s tests -v` finds 0 tests | `tests/__init__.py` missing or wrong working directory | Run from the repository root and ensure `tests/__init__.py` exists. |

---

## Quality-control coverage summary (mapped to brief section 14)

1. **Markdown & HTML tags:** validator rejects `<script>`, `<style>`, inline `onerror`, `javascript:` URLs, and non-HTTPS/non-mailto links; project block HTML is machine-generated consistently.
2. **SVG syntax, references, and relative paths:** all 31 SVGs parsed via XML parser; every `./assets/...` and raw `main/assets/...` URL mapped back to an existing local file.
3. **External image URLs:** zero third-party `<img>` hosts; `<source>` URLs restricted strictly to `raw.githubusercontent.com/Akhilreddy-GIT/Akhilreddy-GIT/main/` with matching local files.
4. **Workflows & dynamic services:** least-privilege `contents: write` verified; PyYAML structural checks on triggers and permissions; upstream HTTP/JSON responses tested live on 2026-12-28.
5. **Mobile, desktop, dark/light:** full-width large-typography SVGs; dark/light pairs on every major graphic; key information duplicated in real Markdown for mobile zoom and screen readers.
6. **Accessibility:** `role="img"`, `<title>`/`<desc>` or `aria-label` on every SVG, non-empty `alt` on every `<img>`, contrast ≥ 4.5 enforced across 36 token/background combinations.
7. **Loading performance:** ~210 KiB initial SVG image payload per theme versus a single 5.18 MiB old banner plus third-party calls; all stats/snake SVGs served from GitHub's own raw host.
8. **Accuracy of personal claims:** CSE undergraduate graduating 2029; no senior-engineer claims; project facts taken from verified READMEs/code; unlinked reference names segregated without invented URLs or features; config URL guards and banned-claim regex checks enforced in CI.
