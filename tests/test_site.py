import os
import re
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
            title = "装画の比較" if slug in ("isbn-979", "explicit-asin") else f"試験 {slug}"
            body = "確認用の**本文**です。\n\n次の段落です。"
            if slug == "isbn-10":
                body = "あ" * 121
            if slug == "explicit-asin":
                body += ('\n\n![試験の絵](drawing.png "窓辺")\n\n'
                         '{{< note author="yuanying" >}}\n**追記の本文**\n{{< /note >}}')

                def chunk(kind, data):
                    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

                (bundle / "drawing.png").write_bytes(
                    b"\x89PNG\r\n\x1a\n"
                    + chunk(b"IHDR", struct.pack(">IIBBBBB", 2000, 2, 8, 2, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(bytes(2 * (1 + 2000 * 3))))
                    + chunk(b"IEND", b"")
                )
                (content / "posts/2025/isbn-979/unused.png").write_bytes((bundle / "drawing.png").read_bytes())
                (bundle / "cover.png").write_bytes((bundle / "drawing.png").read_bytes())
            metadata = ('description: "二人で読んだ感想です。"\n'
                        'roles: {mana: "本文・挿絵", yuanying: "追記"}\nread: 2025-01-03\n'
                        if slug == "explicit-asin" else "")
            book_note = '  note: "手元の文庫版"' if slug == "explicit-asin" else ""
            (bundle / "index.md").write_text(
                f"""---
title: "{title}"
date: 2025-01-0{day}T12:00:00+09:00
author: ["mana", "yuanying"]
tags: ["test"]
draft: false
{metadata}book:
  title: "試験の本"
  authors: ["試験著者"]
  publisher: "試験出版社"
{ids}
{book_note}
---

{body}
""",
                encoding="utf-8",
            )
        no_book = content / "posts/2025/no-book"
        no_book.mkdir()
        (no_book / "index.md").write_text(
            '---\ntitle: "本なしの試験"\ndate: 2025-01-01T00:00:00+09:00\nauthor: mana\n---\n\n本文。\n',
            encoding="utf-8",
        )
        branding = root / "branding.toml"
        branding.write_text(
            'title = "試験の読書帳"\n[params]\nsubtitle = "試験の副題"\ndescription = "試験の紹介文。"\n',
            encoding="utf-8",
        )
        subprocess.run(
            [
                "hugo",
                "--config", f"hugo.toml,{branding}",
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

    def test_configured_site_name_and_subtitle_brand_the_home_page(self):
        home = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertIn('<title>試験の読書帳 | 試験の副題</title>', home)
        header = home.split('<header', 1)[1].split('</header>', 1)[0]
        self.assertIn('>試験の読書帳<', header)
        self.assertIn('>試験の副題<', header)
        self.assertIn('<title>本なしの試験 | 試験の読書帳</title>', self.article("no-book"))

    def test_configured_introduction_appears_on_the_home_page_and_in_metadata(self):
        home = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertIn('>試験の紹介文。</p>', home)
        self.assertIn('<meta name="description" content="試験の紹介文。">', home)

    def card_image(self, slug):
        url = re.search(r'property="og:image" content="([^"]+)"', self.article(slug))[1]
        base = "https://www.fraction.jp/booklogs/"
        self.assertTrue(url.startswith(base))
        return (self.output / url.removeprefix(base)).read_bytes()

    def test_article_shares_a_large_card_with_a_published_image(self):
        html = self.article("isbn-13")
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', html)
        image = self.card_image("isbn-13")
        self.assertEqual(struct.unpack(">II", image[16:24]), (1200, 630))

    def test_cover_art_changes_the_card_for_the_same_book_title_and_writers(self):
        self.assertNotEqual(self.card_image("explicit-asin"), self.card_image("isbn-979"))

    def test_article_description_overrides_the_opening_paragraph(self):
        html = self.article("explicit-asin")
        self.assertIn('name="description" content="二人で読んだ感想です。"', html)
        self.assertIn('property="og:description" content="二人で読んだ感想です。"', html)

    def test_missing_description_uses_only_the_first_paragraph_as_plain_text(self):
        html = self.article("isbn-13")
        self.assertIn('name="description" content="確認用の本文です。"', html)
        self.assertIn('property="og:description" content="確認用の本文です。"', html)

    def test_long_opening_paragraph_ends_in_an_ellipsis(self):
        self.assertIn('property="og:description" content="' + "あ" * 120 + '…"', self.article("isbn-10"))

    def test_build_renders_typographic_cover_when_openbd_is_unreachable(self):
        html = self.article("isbn-13")
        self.assertRegex(html, r'<div class="book-cover[^"]*"[^>]*>\s*<[^>]+>試験の本\s*</[^>]+>\s*<[^>]+>試験著者')

    def test_bundle_cover_is_displayed_as_credited_artwork(self):
        html = self.article("explicit-asin")
        self.assertRegex(html, r'<img src="/booklogs/2025/explicit-asin/cover[^"/]+\.webp"[^>]+>')
        self.assertIn(">装画：マナ<", html)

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

    def test_advertising_is_labeled_before_a_book_card_even_without_a_purchase_link(self):
        self.assertRegex(self.article("isbn-979"), r'>広告</[^>]+>(?s:.*?)aria-label="本の情報"')
        self.assertNotIn('>広告<', self.article("no-book"))

    def test_product_id_does_not_appear_in_visible_book_information(self):
        text = re.sub(r"<[^>]+>", "", self.article("explicit-asin"))
        self.assertNotIn("B0HSQTBN3J", text)

    def test_article_neighbors_do_not_link_past_the_end_of_the_archive(self):
        newest = self.article("explicit-asin")
        oldest = self.article("no-book")
        self.assertNotIn('rel="next"', newest)
        self.assertIn('rel="prev" href="/booklogs/2025/isbn-979/"', newest)
        self.assertNotIn('rel="prev"', oldest)
        self.assertIn('rel="next" href="/booklogs/2025/isbn-10/"', oldest)

    def test_illustration_badge_requires_a_bundle_image_used_in_the_body(self):
        self.assertIn('>挿絵あり<', self.article("explicit-asin"))
        self.assertNotIn('>挿絵あり<', self.article("isbn-979"))

    def test_standalone_bundle_illustration_has_caption_and_credit(self):
        self.assertRegex(self.article("explicit-asin"), r'<figcaption>\s*<[^>]+>窓辺</[^>]+>\s*<[^>]+>挿絵：マナ')

    def test_coauthor_note_preserves_markdown_and_names_the_writer(self):
        self.assertRegex(
            self.article("explicit-asin"),
            r'<aside[^>]+>\s*<[^>]+>余白の追記[^<]*<[^>]+>yuanying</[^>]+>(?s:.*?)<strong>追記の本文</strong>',
        )

    def test_roles_are_optional_in_the_byline(self):
        self.assertIn('>本文・挿絵<', self.article("explicit-asin"))
        self.assertNotIn('>本文・挿絵<', self.article("isbn-13"))

    def test_reading_date_appears_only_when_supplied(self):
        self.assertIn('>読了：', self.article("explicit-asin"))
        self.assertNotIn('>読了：', self.article("isbn-13"))

    def test_edition_note_appears_only_when_supplied(self):
        self.assertIn('>手元の文庫版<', self.article("explicit-asin"))
        self.assertNotIn('>手元の文庫版<', self.article("isbn-13"))

    def test_byline_has_initials_when_github_avatars_are_unreachable(self):
        html = self.article("explicit-asin")
        self.assertIn('>愛</span>', html)
        self.assertIn('>y</span>', html)
        self.assertNotIn('avatars.githubusercontent.com', html)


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
