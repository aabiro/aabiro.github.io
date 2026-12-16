#!/usr/bin/env python3
"""Render assets/social-card.html with the homepage's Inter and portrait.

Run on a workstation with Chrome and ImageMagick installed:
    python3 scripts/render_social_card.py /tmp/og-image-portfolio.jpg

The site build copies the checked-in JPEG so it needs neither renderer.
"""

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from optimize_bundle import asset_bytes, load


ROOT = Path(__file__).resolve().parent.parent


def render(output: Path, browser: str) -> None:
    _, manifest, template = load(ROOT / "page" / "page.html")
    faces = re.findall(r"@font-face\s*\{[^}]*\}", template)
    for face in faces:
        if "font-family: 'Inter'" in face and "U+0000-00FF" in face:
            inter = re.search(r'url\("([^"]+)"\)', face)
            if inter:
                break
    else:
        raise ValueError("Could not find the homepage's Latin Inter font")

    with tempfile.TemporaryDirectory(prefix="portfolio-social-card-") as temp_dir:
        scratch = Path(temp_dir)
        for filename in ("social-card.html", "headshot.JPG"):
            shutil.copyfile(ROOT / "assets" / filename, scratch / filename)
        (scratch / "inter.woff2").write_bytes(asset_bytes(manifest[inter[1]]))

        png = scratch / "card.png"
        subprocess.run(
            [
                browser, "--headless", "--disable-background-networking", "--force-device-scale-factor=1",
                "--window-size=1200,630", "--virtual-time-budget=2000",
                f"--user-data-dir={scratch / 'chrome'}", f"--screenshot={png}",
                (scratch / "social-card.html").as_uri(),
            ],
            check=True,
            timeout=30,
        )
        subprocess.run(
            ["magick", str(png), "-strip", "-sampling-factor", "4:4:4", "-quality", "91", str(output)],
            check=True,
            timeout=30,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Path for the rendered .jpg")
    parser.add_argument("--browser", default="google-chrome", help="Chrome or Chromium executable")
    args = parser.parse_args()
    render(args.output, args.browser)
