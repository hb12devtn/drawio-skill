#!/usr/bin/env python3
"""
Tests for generate_drawio_url.py

Run: python3 tests/test_generate_drawio_url.py
"""

import os
import sys
import json
import zlib
import base64
import tempfile
import subprocess
import unittest
from urllib.parse import unquote

# Add scripts dir to path so we can import the module
REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(REPO_DIR, "scripts", "generate_drawio_url.py")
EXAMPLES_DIR = os.path.join(REPO_DIR, "examples")

sys.path.insert(0, os.path.join(REPO_DIR, "scripts"))
from generate_drawio_url import compress_data, generate_drawio_url, generate_html, is_url


class TestCompressData(unittest.TestCase):
    """Test the compression pipeline."""

    def test_compress_roundtrip(self):
        """Verify data can be compressed and decompressed back to original."""
        original = "graph TD\n    A-->B"
        compressed = compress_data(original)

        # Reverse: base64 decode -> inflate -> URL decode
        raw = base64.b64decode(compressed)
        inflated = zlib.decompress(raw, -15).decode('utf-8')
        result = unquote(inflated)

        self.assertEqual(result, original)

    def test_compress_empty_string(self):
        """Empty string returns empty string."""
        self.assertEqual(compress_data(""), "")

    def test_compress_special_characters(self):
        """Special chars are handled via encodeURIComponent."""
        data = '<mxGraphModel><root>test & "quotes"</root></mxGraphModel>'
        compressed = compress_data(data)

        raw = base64.b64decode(compressed)
        inflated = zlib.decompress(raw, -15).decode('utf-8')
        result = unquote(inflated)

        self.assertEqual(result, data)

    def test_compress_unicode(self):
        """Unicode content survives the roundtrip."""
        data = "graph TD\n    A[مرحبا] --> B[世界]"
        compressed = compress_data(data)

        raw = base64.b64decode(compressed)
        inflated = zlib.decompress(raw, -15).decode('utf-8')
        result = unquote(inflated)

        self.assertEqual(result, data)


class TestGenerateDrawioUrl(unittest.TestCase):
    """Test URL generation with various options."""

    def _parse_url(self, url):
        """Parse a draw.io URL into base, params, and create payload."""
        base, rest = url.split("?", 1)
        params_str, hash_part = rest.split("#", 1)
        params = dict(p.split("=") for p in params_str.split("&"))
        create_json = unquote(hash_part.replace("create=", "", 1))
        create_obj = json.loads(create_json)
        return base, params, create_obj

    def test_default_mermaid(self):
        """Default URL has grid=0, pv=0 and mermaid type."""
        url = generate_drawio_url("graph TD\n    A-->B")
        base, params, create_obj = self._parse_url(url)

        self.assertEqual(base, "https://app.diagrams.net/")
        self.assertEqual(params["grid"], "0")
        self.assertEqual(params["pv"], "0")
        self.assertEqual(create_obj["type"], "mermaid")
        self.assertTrue(create_obj["compressed"])

    def test_xml_type(self):
        """XML type is set correctly."""
        url = generate_drawio_url("<mxGraphModel/>", diagram_type="xml")
        _, _, create_obj = self._parse_url(url)
        self.assertEqual(create_obj["type"], "xml")

    def test_csv_type(self):
        """CSV type is set correctly."""
        url = generate_drawio_url("name,parent\nCEO,", diagram_type="csv")
        _, _, create_obj = self._parse_url(url)
        self.assertEqual(create_obj["type"], "csv")

    def test_lightbox_mode(self):
        """Lightbox mode sets correct params."""
        url = generate_drawio_url("graph TD\n    A-->B", lightbox=True)
        _, params, _ = self._parse_url(url)
        self.assertEqual(params["lightbox"], "1")

    def test_dark_mode_true(self):
        """Dark mode true sets dark=1."""
        url = generate_drawio_url("graph TD\n    A-->B", dark="true")
        _, params, _ = self._parse_url(url)
        self.assertEqual(params["dark"], "1")

    def test_dark_mode_auto_no_param(self):
        """Dark mode auto does not set dark param."""
        url = generate_drawio_url("graph TD\n    A-->B", dark="auto")
        _, params, _ = self._parse_url(url)
        self.assertNotIn("dark", params)

    def test_custom_border(self):
        """Custom border value is set."""
        url = generate_drawio_url("graph TD\n    A-->B", border=20)
        _, params, _ = self._parse_url(url)
        self.assertEqual(params["border"], "20")

    def test_data_integrity(self):
        """Full roundtrip: URL data decompresses to original diagram."""
        original = "sequenceDiagram\n    A->>B: Hello\n    B-->>A: Hi"
        url = generate_drawio_url(original, diagram_type="mermaid")
        _, _, create_obj = self._parse_url(url)

        raw = base64.b64decode(create_obj["data"])
        inflated = zlib.decompress(raw, -15).decode('utf-8')
        result = unquote(inflated)

        self.assertEqual(result, original)


class TestGenerateHtml(unittest.TestCase):
    """Test HTML output generation."""

    def test_html_contains_url(self):
        """Generated HTML contains the draw.io URL in an href."""
        url = "https://app.diagrams.net/?grid=0#create=test"
        html = generate_html(url)
        self.assertIn(f'href="{url}"', html)

    def test_html_contains_title(self):
        """Custom title appears in HTML."""
        html = generate_html("https://example.com", title="My Diagram")
        self.assertIn("My Diagram", html)

    def test_html_is_valid_structure(self):
        """HTML has doctype, html, head, body tags."""
        html = generate_html("https://example.com")
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("<html>", html)
        self.assertIn("</html>", html)
        self.assertIn('target="_blank"', html)


class TestIsUrl(unittest.TestCase):
    """Test URL detection."""

    def test_http_url(self):
        self.assertTrue(is_url("http://example.com"))

    def test_https_url(self):
        self.assertTrue(is_url("https://example.com/diagram.xml"))

    def test_not_url_plain_text(self):
        self.assertFalse(is_url("graph TD\n    A-->B"))

    def test_not_url_xml(self):
        self.assertFalse(is_url("<mxGraphModel>"))

    def test_not_url_file_path(self):
        self.assertFalse(is_url("/path/to/file.txt"))


class TestCLIIntegration(unittest.TestCase):
    """Integration tests using the script as a CLI tool."""

    def _run_script(self, args, stdin_data=None):
        """Run the script and return (returncode, stdout, stderr)."""
        cmd = [sys.executable, SCRIPT_PATH] + args
        result = subprocess.run(
            cmd,
            input=stdin_data,
            capture_output=True,
            text=True,
        )
        return result.returncode, result.stdout, result.stderr

    def test_mermaid_from_file(self):
        """Generate HTML from a Mermaid example file."""
        input_file = os.path.join(EXAMPLES_DIR, "flowchart.mermaid")
        if not os.path.exists(input_file):
            self.skipTest("Example file not found")

        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name

        try:
            rc, stdout, stderr = self._run_script([
                "-t", "mermaid", "-i", input_file, "-o", output_path
            ])
            self.assertEqual(rc, 0)
            self.assertIn("HTML file written to", stdout)

            with open(output_path) as f:
                html = f.read()
            self.assertIn("app.diagrams.net", html)
            self.assertIn("Open in draw.io", html)
        finally:
            os.unlink(output_path)

    def test_xml_from_file(self):
        """Generate HTML from an XML example file."""
        input_file = os.path.join(EXAMPLES_DIR, "basic-shapes.xml")
        if not os.path.exists(input_file):
            self.skipTest("Example file not found")

        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name

        try:
            rc, _, _ = self._run_script([
                "-t", "xml", "-i", input_file, "-o", output_path
            ])
            self.assertEqual(rc, 0)

            with open(output_path) as f:
                html = f.read()
            self.assertIn("#create=", html)
        finally:
            os.unlink(output_path)

    def test_csv_from_file(self):
        """Generate HTML from a CSV example file."""
        input_file = os.path.join(EXAMPLES_DIR, "orgchart.csv")
        if not os.path.exists(input_file):
            self.skipTest("Example file not found")

        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name

        try:
            rc, _, _ = self._run_script([
                "-t", "csv", "-i", input_file, "-o", output_path
            ])
            self.assertEqual(rc, 0)
        finally:
            os.unlink(output_path)

    def test_stdin_input(self):
        """Generate HTML from stdin input."""
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name

        try:
            rc, _, _ = self._run_script(
                ["-t", "mermaid", "-o", output_path],
                stdin_data="graph LR; A-->B; B-->C"
            )
            self.assertEqual(rc, 0)
        finally:
            os.unlink(output_path)

    def test_lightbox_and_dark_flags(self):
        """Lightbox and dark flags produce correct URL params."""
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name

        try:
            rc, _, _ = self._run_script(
                ["-t", "mermaid", "-o", output_path, "--lightbox", "--dark", "true"],
                stdin_data="graph TD; A-->B"
            )
            self.assertEqual(rc, 0)

            with open(output_path) as f:
                html = f.read()
            self.assertIn("lightbox=1", html)
            self.assertIn("dark=1", html)
        finally:
            os.unlink(output_path)

    def test_empty_input_fails(self):
        """Empty input should exit with error."""
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            output_path = f.name

        try:
            rc, _, stderr = self._run_script(
                ["-t", "mermaid", "-o", output_path],
                stdin_data=""
            )
            self.assertNotEqual(rc, 0)
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
