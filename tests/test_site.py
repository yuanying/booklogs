import os
import struct
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        root = Path(scratch.name)
        content = root / "content"
        cls.output = root / "public"
        for day, (slug, ids) in enumerate(
            [
                ("isbn-10", '  isbn: "0-8044-2957-X"'),
                ("isbn-13", '  isbn: "978-4-7808-0204-7"'),
                ("isbn-979", '  isbn: "979-10-90636-07-1"'),
                ("explicit-asin", '  asin: "B0HSQTBN3J"\n  isbn: "9784780802047"'),
            ],
            start=1,
        ):
            bundle = content / "posts" / "2025" / slug
            bundle.mkdir(parents=True)
            body = "確認用の本文です。"
            if slug == "explicit-asin":
                body += "\n\n![試験の絵](drawing.png)"

                def chunk(kind, data):
                    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

                (bundle / "drawing.png").write_bytes(
                    b"\x89PNG\r\n\x1a\n"
                    + chunk(b"IHDR", struct.pack(">IIBBBBB", 2000, 2, 8, 2, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(bytes(2 * (1 + 2000 * 3))))
                    + chunk(b"IEND", b"")
                )
            (bundle / "index.md").write_text(
                f"""---
title: "試験 {slug}"
date: 2025-01-0{day}T12:00:00+09:00
author: ["mana", "yuanying"]
tags: ["test"]
draft: false
book:
  title: "試験の本"
  authors: ["試験著者"]
  publisher: "試験出版社"
{ids}
---

{body}
""",
                encoding="utf-8",
            )
        subprocess.run(
            [
                "hugo",
                "--panicOnWarning",
                "--contentDir", str(content),
                "--destination", str(cls.output),
                "--cacheDir", str(root / "cache"),
            ],
            env={
                **os.environ,
                "HUGO_PAGINATION_PAGERSIZE": "1",
                "HUGO_SECURITY_HTTP_PROXYFROMENVIRONMENT": "true",
                "HTTPS_PROXY": "http://127.0.0.1:0",
                "NO_PROXY": "localhost",
            },
            check=True,
        )

    def article(self, slug):
        return (self.output / "2025" / slug / "index.html").read_text(encoding="utf-8")

    def test_build_renders_typographic_cover_when_openbd_is_unreachable(self):
        html = self.article("isbn-13")
        self.assertRegex(html, r'<div class="book-cover[^"]*"[^>]*>\s*<[^>]+>試験の本\s*</[^>]+>\s*<[^>]+>試験著者')

    def test_book_links_use_explicit_asin_or_convert_only_supported_isbn(self):
        for slug, asin in [("isbn-10", "080442957X"), ("isbn-13", "4780802040"), ("explicit-asin", "B0HSQTBN3J")]:
            with self.subTest(slug=slug):
                html = self.article(slug)
                self.assertIn(f'href="https://www.amazon.co.jp/dp/{asin}?tag=bonnohfract00-22"', html)
        self.assertNotIn("amazon.co.jp/dp/", self.article("isbn-979"))

    def test_older_posts_are_reachable_on_the_pages_origin_with_the_public_canonical(self):
        home = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/booklogs/2025/explicit-asin/"', home)
        self.assertIn('href="/booklogs/page/2/"', home)
        older = (self.output / "page/2/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/booklogs/2025/isbn-979/"', older)
        self.assertIn('<link rel="canonical" href="https://www.fraction.jp/booklogs/page/2/">', older)

    def test_large_bundle_image_offers_small_variants_and_links_to_the_original(self):
        html = self.article("explicit-asin")
        self.assertRegex(
            html,
            r'<a [^>]*href="/booklogs/2025/explicit-asin/drawing.png"[^>]*>\s*'
            r'<img [^>]*srcset="[^"]+ 800w, [^"]+ 1600w"',
        )
        self.assertTrue((self.output / "2025/explicit-asin/drawing.png").is_file())

    def test_coauthored_posts_are_reachable_from_both_author_lists(self):
        for author in ["mana", "yuanying"]:
            with self.subTest(author=author):
                index = (self.output / "author" / author / "index.html").read_text(encoding="utf-8")
                self.assertIn('href="/booklogs/2025/explicit-asin/"', index)


class BundleSizeTest(unittest.TestCase):
    def test_file_larger_than_five_mb_fails_bundle_check(self):
        check = Path("scripts/check-bundle-size.py").resolve()
        with tempfile.TemporaryDirectory() as scratch:
            bundle = Path(scratch) / "content/posts/2025/example"
            bundle.mkdir(parents=True)
            (bundle / "index.md").touch()
            image = bundle / "drawing.jpg"
            with image.open("wb") as file:
                file.truncate(5_000_000)
            subprocess.run(["python3", check], cwd=scratch, check=True)
            with image.open("r+b") as file:
                file.truncate(5_000_001)
            result = subprocess.run(
                ["python3", check], cwd=scratch, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("drawing.jpg", result.stderr)
