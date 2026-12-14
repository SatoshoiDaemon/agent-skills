import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_static_site


class StaticAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def run_cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = audit_static_site.main([str(self.root), *args])
        return code, json.loads(output.getvalue())

    def test_finds_metadata_noindex_jsonld_and_global_block_without_echoing_page_text(self):
        self.write("index.html", """<!doctype html><html><head>
          <title>Private launch phrase not for report</title>
          <meta name="robots" content="noindex">
          <script type="application/ld+json">{broken</script>
          <a href="/missing">broken route</a>
        </head></html>""")
        self.write("robots.txt", "User-agent: *\nDisallow: /\n")
        code, report = self.run_cli("--base-url", "https://example.test", "--assume-public", "--check-local-links")
        self.assertEqual(code, 0)
        ids = {item["id"].split(":", 1)[0] for item in report["findings"]}
        self.assertTrue({"NOINDEX_DIRECTIVE", "ROBOTS_GLOBAL_BLOCK", "INVALID_JSONLD_1", "BROKEN_LOCAL_LINK"}.issubset(ids))
        robot_finding = next(item for item in report["findings"] if item["id"].startswith("ROBOTS_GLOBAL_BLOCK"))
        self.assertEqual(robot_finding["classification"], "potential")
        self.assertNotIn("Private launch phrase not for report", json.dumps(report))
        self.assertFalse(report["capabilities"]["network"])
        finding = next(item for item in report["findings"] if item["id"].startswith("INVALID_JSONLD"))
        self.assertTrue({"impact", "cause", "validation", "references"}.issubset(finding))

    def test_clean_static_fixture_has_no_findings(self):
        self.write("index.html", '''<!doctype html><html lang="en"><head>
          <title>Home</title><link rel="canonical" href="https://example.test/">
          <script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage"}</script>
        </head><body><a href="/about/">About</a></body></html>''')
        self.write("about/index.html", '<html lang="en"><head><title>About</title></head><body>About us</body></html>')
        self.write("robots.txt", "User-agent: *\nAllow: /\n")
        self.write("sitemap.xml", '''<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
          <url><loc>https://example.test/</loc></url>
          <url><loc>https://example.test/about/</loc></url>
        </urlset>''')
        _, report = self.run_cli("--base-url", "https://example.test", "--assume-public", "--check-local-links")
        self.assertEqual(report["findings"], [])

    def test_noindex_is_potential_without_public_intent_and_confirmed_with_it(self):
        self.write("index.html", '<html><head><meta name="robots" content="noindex"></head></html>')
        _, first = self.run_cli()
        _, second = self.run_cli("--assume-public")
        noindex_first = next(item for item in first["findings"] if item["id"].startswith("NOINDEX_DIRECTIVE"))
        noindex_second = next(item for item in second["findings"] if item["id"].startswith("NOINDEX_DIRECTIVE"))
        self.assertEqual(noindex_first["classification"], "potential")
        self.assertEqual(noindex_second["classification"], "confirmed")

    def test_invalid_canonical_and_malformed_sitemap_are_reported(self):
        self.write("index.html", '<html><head><title>Home</title><link rel="canonical" href="javascript:alert(1)"></head></html>')
        self.write("sitemap.xml", "<urlset>")
        _, report = self.run_cli("--base-url", "https://example.test")
        self.assertTrue(any(item["id"].startswith("INVALID_CANONICAL") for item in report["findings"]))
        self.assertTrue(any(item["id"].startswith("INVALID_SITEMAP_XML") for item in report["findings"]))

    def test_empty_canonical_is_reported(self):
        self.write("index.html", '<html><head><title>Home</title><link rel="canonical" href=""></head></html>')
        _, report = self.run_cli("--base-url", "https://example.test")
        self.assertTrue(any(item["id"].startswith("EMPTY_CANONICAL") for item in report["findings"]))

    def test_canonical_path_trailing_slashes_are_not_collapsed_as_equal(self):
        self.write("index.html", '''<html><head><title>Home</title>
          <link rel="canonical" href="https://example.test/products">
          <link rel="canonical" href="https://EXAMPLE.test/products/">
        </head></html>''')
        _, report = self.run_cli("--base-url", "https://example.test")
        item = next(item for item in report["findings"] if item["id"].startswith("MULTIPLE_CANONICALS"))
        self.assertEqual(item["severity"], "high")

    def test_canonical_host_case_alone_is_not_treated_as_conflict(self):
        self.write("index.html", '''<html><head><title>Home</title>
          <link rel="canonical" href="https://EXAMPLE.test/page">
          <link rel="canonical" href="https://example.test/page">
        </head></html>''')
        _, report = self.run_cli("--base-url", "https://example.test")
        item = next(item for item in report["findings"] if item["id"].startswith("MULTIPLE_CANONICALS"))
        self.assertEqual(item["severity"], "medium")

    def test_relative_canonical_is_not_misclassified_without_deployed_base_url(self):
        self.write("index.html", '<html><head><title>Home</title><link rel="canonical" href="/"></head></html>')
        _, report = self.run_cli()
        self.assertFalse(any(item["id"].startswith("INVALID_CANONICAL") for item in report["findings"]))

    def test_sitemap_namespace_duplicates_and_valid_locs(self):
        self.write("sitemap.xml", """<?xml version="1.0"?>
          <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
            <url><loc>https://example.test/</loc></url>
            <url><loc>https://example.test/</loc></url>
          </urlset>""")
        _, report = self.run_cli("--base-url", "https://example.test")
        self.assertEqual(report["sitemaps"][0]["url_count"], 2)
        matches = [item for item in report["findings"] if item["id"].startswith("SITEMAP_DUPLICATE_LOC")]
        self.assertEqual(len(matches), 1)

    def test_dtd_is_rejected_before_xml_parse(self):
        self.write("sitemap.xml", '<!DOCTYPE urlset [<!ENTITY x "boom">]><urlset>&x;</urlset>')
        _, report = self.run_cli()
        self.assertTrue(any(item["id"].startswith("SITEMAP_DTD_ENTITY") for item in report["findings"]))

    def test_robots_symlink_outside_root_is_not_read(self):
        external = self.root.parent / (self.root.name + "-robots.txt")
        external.write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        try:
            os.symlink(external, self.root / "robots.txt")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks are unavailable in this environment")
        try:
            _, report = self.run_cli("--assume-public")
            self.assertFalse(any(item["id"].startswith("ROBOTS_GLOBAL_BLOCK") for item in report["findings"]))
            self.assertTrue(any("resolves outside" in item for item in report["limitations"]))
        finally:
            external.unlink(missing_ok=True)

    def test_local_link_check_is_opt_in_and_requires_base_url(self):
        self.write("index.html", '<html><head><title>Home</title></head><body><a href="/missing">x</a></body></html>')
        code, report = self.run_cli()
        self.assertEqual(code, 0)
        self.assertFalse(any(item["id"].startswith("BROKEN_LOCAL_LINK") for item in report["findings"]))
        code, error = self.run_cli("--check-local-links")
        self.assertEqual(code, 2)
        self.assertIn("--base-url", error["error"])

    def test_duplicate_rule_ids_are_merged_for_machine_readable_reports(self):
        self.write("index.html", '<html><head><title>Same</title></head></html>')
        self.write("two.html", '<html><head><title>Same</title><meta name="description" content="a"><meta name="description" content="b"></head></html>')
        _, report = self.run_cli()
        ids = [item["id"] for item in report["findings"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_invalid_options_return_structured_error(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = audit_static_site.main([str(self.root), "--base-url", "file:///tmp"])
        self.assertEqual(code, 2)
        self.assertIn("absolute http(s)", json.loads(output.getvalue())["error"])


if __name__ == "__main__":
    unittest.main()
