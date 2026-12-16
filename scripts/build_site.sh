#!/usr/bin/env bash
# Assemble the static deploy directory (site/) that GitHub Pages serves.
#
# The page itself is the Claude Design export (page/page.html); this injects the
# portfolio's SEO / agent <head> and a static copy of its content into it, and
# gathers the supporting assets (favicon, icons, manifest, robots, sitemap, OG
# image, llms.txt, .well-known/agent.json, resume PDF) alongside it. The resume
# is expected to already be built by scripts/build_resume_pdf.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SITE="${SITE_OUTPUT_DIR:-$ROOT/site}"

rm -rf "$SITE"
mkdir -p "$SITE" "$SITE/.well-known" "$SITE/assets"

# 1. The page, with SEO / agent metadata injected into its <head>, plus a static
#    copy of its content for crawlers, link previewers and agents that do not
#    run JavaScript.
python3 "$ROOT/scripts/inject_seo.py" "$ROOT/page/page.html" "$SITE/index.html"
python3 "$ROOT/scripts/inject_static_profile.py" "$SITE/index.html"

# 2. Favicon + PWA icons + manifest.
cp "$ROOT/web/favicon.png" "$SITE/favicon.png"
cp -R "$ROOT/web/icons" "$SITE/icons"
cp "$ROOT/web/manifest.json" "$SITE/manifest.json"

# 3. Crawler + social assets.
cp "$ROOT/web/robots.txt" "$SITE/robots.txt"
cp "$ROOT/web/sitemap.xml" "$SITE/sitemap.xml"
# Keep serving the old path for previously shared links.
cp "$ROOT/web/og-image.jpg" "$ROOT/web/og-image-portfolio.jpg" "$SITE/"

# 4. Agent-readable assets.
cp "$ROOT/llms.txt" "$SITE/llms.txt"
cp "$ROOT/.well-known/agent.json" "$SITE/.well-known/agent.json"
cp "$ROOT/assets/github_contributions.json" "$SITE/github-contributions.json"

# 5. Downloadable resume and the portrait referenced by search metadata.
cp "$ROOT/assets/Aaryn_Biro_Resume.pdf" "$SITE/assets/Aaryn_Biro_Resume.pdf"
cp "$ROOT/assets/headshot.JPG" "$SITE/assets/aaryn-biro.jpg"

# 5b. The short edition of the year in review (a five-page PDF).
cp "$ROOT/assets/engineering-beyond-the-application-short-edition.pdf" "$SITE/assets/engineering-beyond-the-application-short-edition.pdf"

# 6. Standalone writing and engineering case studies.
cp -R "$ROOT/web/year" "$ROOT/web/work" "$SITE/"

# 7. GitHub Pages runs Jekyll by default; .nojekyll is required to serve
#    .well-known/ and any underscore-prefixed paths.
touch "$SITE/.nojekyll"

echo "-> built $SITE (index.html + year/ + SEO assets + resume + short edition)"
