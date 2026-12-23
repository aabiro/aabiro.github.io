#!/usr/bin/env python3
"""Inject the site's SEO / agent <head> metadata into the Claude Design page.

The Claude Design export ships a minimal <head> (title "Bundled Page", no OG /
Twitter / JSON-LD). This rewrites that head with the portfolio's full metadata
so serving the HTML does not regress the SEO / agent-readiness work. Runs as
part of scripts/build_site.sh; safe to re-run (idempotent on a fresh export).
"""
import json
import sys

SEO_HEAD = """<title>Aaryn Biro - Principal Engineer &amp; Founder</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">

  <!-- Primary SEO -->
  <meta name="description"
    content="Aaryn Biro builds GPU compute platforms, AI media systems, and production software. Explore his projects, engineering experience, and year in review.">
  <meta name="author" content="Aaryn Biro">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="https://aabiro.github.io/">

  <!-- Theme -->
  <meta name="theme-color" content="#0F766E">

  <!-- Open Graph / Facebook / LinkedIn -->
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://aabiro.github.io/">
  <meta property="og:site_name" content="Aaryn Biro">
  <meta property="og:title" content="Aaryn Biro - Principal Engineer &amp; Founder">
  <meta property="og:description"
    content="Founder and principal engineer building GPU compute platforms, AI media pipelines, and production systems.">
  <meta property="og:image" content="https://aabiro.github.io/og-image-portfolio.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Portrait of Aaryn Biro, Principal Engineer &amp; Founder. GPU compute, AI media, and production systems.">
  <meta property="og:locale" content="en_US">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Aaryn Biro - Principal Engineer &amp; Founder">
  <meta name="twitter:description"
    content="Founder and principal engineer building GPU compute platforms, AI media pipelines, and production systems.">
  <meta name="twitter:image" content="https://aabiro.github.io/og-image-portfolio.jpg">
  <meta name="twitter:image:alt" content="Portrait of Aaryn Biro, Principal Engineer &amp; Founder. GPU compute, AI media, and production systems.">

  <!-- iOS / PWA -->
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="Aaryn Biro">
  <link rel="apple-touch-icon" href="icons/Icon-192.png">

  <!-- Favicon -->
  <link rel="icon" type="image/png" sizes="512x512" href="favicon.png?v=fullsize-1">
  <link rel="shortcut icon" href="favicon.png?v=fullsize-1">

  <link rel="manifest" href="manifest.json">

  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Person",
        "@id": "https://aabiro.github.io/#person",
        "name": "Aaryn Biro",
        "url": "https://aabiro.github.io/",
        "image": "https://aabiro.github.io/assets/aaryn-biro.jpg",
        "jobTitle": "Principal Engineer & Founder",
        "email": "mailto:aaryn.alexander@gmail.com",
        "description": "Principal engineer and founder specializing in GPU compute orchestration, AI media pipelines, backend systems, and product engineering.",
        "address": {
          "@type": "PostalAddress",
          "addressLocality": "London",
          "addressRegion": "ON",
          "addressCountry": "CA"
        },
        "sameAs": [
          "https://github.com/aabiro",
          "https://www.linkedin.com/in/aabiro/"
        ],
        "knowsAbout": [
          "GPU compute orchestration",
          "AI media pipelines",
          "FastAPI",
          "Next.js",
          "HTML",
          "Distributed systems"
        ]
      },
      {
        "@type": "WebSite",
        "@id": "https://aabiro.github.io/#website",
        "url": "https://aabiro.github.io/",
        "name": "Aaryn Biro",
        "alternateName": "Aaryn Biro Portfolio",
        "description": "Professional portfolio for Aaryn Biro - principal engineer and founder.",
        "publisher": { "@id": "https://aabiro.github.io/#person" },
        "inLanguage": "en"
      },
      {
        "@type": "ProfilePage",
        "@id": "https://aabiro.github.io/#profile",
        "url": "https://aabiro.github.io/",
        "name": "Aaryn Biro - Principal Engineer & Founder",
        "isPartOf": { "@id": "https://aabiro.github.io/#website" },
        "mainEntity": { "@id": "https://aabiro.github.io/#person" },
        "primaryImageOfPage": "https://aabiro.github.io/assets/aaryn-biro.jpg"
      },
      {
        "@type": "CreativeWork",
        "@id": "https://aabiro.github.io/#xcelsior",
        "name": "Xcelsior",
        "url": "https://xcelsior.ca",
        "description": "GPU rental marketplace for developers and AI agents, with admission-gated hosts, one published rate per GPU model, per-second billing, and serverless inference.",
        "creator": { "@id": "https://aabiro.github.io/#person" },
        "keywords": ["GPU orchestration", "FastAPI", "PostgreSQL", "marketplace", "MCP"],
        "dateCreated": "2025"
      },
      {
        "@type": "CreativeWork",
        "@id": "https://aabiro.github.io/#pixelenhance",
        "name": "PixelEnhance Labs",
        "description": "AI media enhancement platform with async GPU jobs, model registry, and hybrid cloud routing.",
        "creator": { "@id": "https://aabiro.github.io/#person" },
        "keywords": ["AI media", "FastAPI", "PyTorch", "TensorRT", "video enhancement"],
        "dateCreated": "2024"
      },
      {
        "@type": "CreativeWork",
        "@id": "https://aabiro.github.io/#portfolio",
        "name": "Aaryn Biro Portfolio",
        "url": "https://aabiro.github.io/",
        "description": "Web portfolio with agent-ready documentation and downloadable resume.",
        "creator": { "@id": "https://aabiro.github.io/#person" },
        "encoding": {
          "@type": "MediaObject",
          "contentUrl": "https://aabiro.github.io/assets/Aaryn_Biro_Resume.pdf",
          "encodingFormat": "application/pdf",
          "name": "Aaryn Biro Resume"
        }
      }
    ]
  }
  </script>"""


RUNTIME_HEAD = SEO_HEAD.replace(
    '  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n\n',
    "",
)


def _js_html_literal(value: str) -> str:
    return json.dumps(value).replace("</", "<\\/")


def _preserve_head_in_bundled_template(html: str) -> str:
    """Carry SEO/PWA head tags into the document created by the page bundler."""
    if 'script type="__bundler/template"' not in html:
        return html
    if "const persistentHead =" in html:
        return html

    resource_marker = r"""    const resourceScript = '<script>window.__resources = ' +
      JSON.stringify(resourceMap).split('</' + 'script>').join('<\\/' + 'script>') +
      ';</' + 'script>';
"""
    if resource_marker not in html:
        sys.exit("inject_seo: expected bundled resource script marker not found")

    html = html.replace(
        resource_marker,
        f"    const persistentHead = {_js_html_literal(RUNTIME_HEAD)};\n"
        f"{resource_marker}",
        1,
    )

    insertion_marker = (
        "      template = template.slice(0, i) + resourceScript + template.slice(i);"
    )
    if insertion_marker not in html:
        sys.exit("inject_seo: expected bundled head insertion marker not found")

    return html.replace(
        insertion_marker,
        "      template = template.slice(0, i) + persistentHead + resourceScript + template.slice(i);",
        1,
    )


def main(src: str, dst: str) -> None:
    with open(src, "r", encoding="utf-8") as fh:
        html = fh.read()

    marker = "<title>Bundled Page</title>"
    if marker not in html:
        if "Aaryn Biro - Principal Engineer" in html:
            print("inject_seo: SEO head already present, copying through")
        else:
            sys.exit(f"inject_seo: expected marker {marker!r} not found in {src}")
    else:
        html = html.replace(marker, SEO_HEAD, 1)

    # Set the document language for accessibility / SEO.
    html = html.replace("<html>\n", '<html lang="en">\n', 1)
    html = _preserve_head_in_bundled_template(html)

    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"inject_seo: wrote {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: inject_seo.py <src.html> <dst.html>")
    main(sys.argv[1], sys.argv[2])
