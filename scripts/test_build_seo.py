#!/usr/bin/env python3
"""Self-check for build_seo.py: run on a temp copy of the site, assert outputs.

Run: python3 scripts/test_build_seo.py
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def run_build(site):
    subprocess.run([sys.executable, str(site / "scripts/build_seo.py")], check=True, capture_output=True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / "site"
        shutil.copytree(REPO, site, ignore=shutil.ignore_patterns(".git", "images", "assets"))
        works = json.loads((site / "data/works.json").read_text(encoding="utf-8"))
        works[0]["title"] = 'Evil <script>alert(1)</script> "x"'
        works[1]["visible"] = False
        (site / "data/works.json").write_text(json.dumps(works, ensure_ascii=False), encoding="utf-8")

        run_build(site)
        first = (site / "index.html").read_text(encoding="utf-8")
        run_build(site)
        index = (site / "index.html").read_text(encoding="utf-8")

        assert first == index, "build is not idempotent"
        assert "<script>alert(1)" not in index, "title not escaped in index"
        assert "Evil alert(1) &quot;x&quot;" in index, "title text lost or quote unescaped"
        page = (site / "works" / f"{works[0]['id']}.html").read_text(encoding="utf-8")
        assert "<script>alert(1)" not in page, "title not escaped in work page"
        assert not (site / "works" / f"{works[1]['id']}.html").exists(), "hidden work got a page"
        assert works[1]["id"] not in (site / "sitemap.xml").read_text(encoding="utf-8")
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', index + page, re.S):
            json.loads(block)
    print("test_build_seo: ok")


if __name__ == "__main__":
    main()
