#!/usr/bin/env python3
"""
Generate draw.io URLs from diagram content (Mermaid, XML, or CSV).

Outputs a self-contained HTML page with a clickable button that opens the
diagram in the draw.io web editor. The URL uses a hash fragment (#create=...),
so diagram data stays client-side and is never sent to any server.

This script mirrors the full feature set of the draw.io MCP server (index.js),
including lightbox mode, dark mode, border, and URL fetching.

Usage:
    python3 generate_drawio_url.py --type mermaid --input diagram.txt --output result.html
    python3 generate_drawio_url.py --type xml --input diagram.xml --output result.html --lightbox --dark true
    python3 generate_drawio_url.py --type csv --url https://example.com/data.csv --output result.html

    # Or pipe content via stdin:
    echo "graph TD\\n    A-->B" | python3 generate_drawio_url.py --type mermaid --output result.html
"""

import json
import zlib
import base64
import sys
import argparse
from urllib.parse import quote, urlencode
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

DRAWIO_BASE_URL = "https://app.diagrams.net/"


def compress_data(data: str) -> str:
    """Compress data using deflateRaw and encode as base64.

    Matches the compression used by draw.io's MCP server (index.js):
    encodeURIComponent -> pako.deflateRaw -> base64

    Args:
        data: Raw diagram content string

    Returns:
        Base64-encoded compressed string
    """
    if not data:
        return data
    encoded = quote(data, safe='')
    c = zlib.compressobj(9, zlib.DEFLATED, -15)  # -15 = raw deflate (no header)
    raw_deflate = c.compress(encoded.encode('utf-8')) + c.flush()
    return base64.b64encode(raw_deflate).decode()


def generate_drawio_url(
    data: str,
    diagram_type: str = "mermaid",
    lightbox: bool = False,
    dark: str = "auto",
    border: int = 10,
    edit: str = "_blank",
) -> str:
    """Generate a draw.io URL with compressed diagram data.

    Mirrors generateDrawioUrl() from index.js with full parameter support.

    Args:
        data: The diagram source code (Mermaid, XML, or CSV)
        diagram_type: One of "mermaid", "xml", or "csv"
        lightbox: Open in lightbox (read-only) mode
        dark: Dark mode - "auto", "true", or "false"
        border: Border size in pixels (default: 10)
        edit: Edit target (default: "_blank")

    Returns:
        The full draw.io URL with the diagram encoded in the hash fragment
    """
    compressed_data = compress_data(data)

    create_obj = {
        "type": diagram_type,
        "compressed": True,
        "data": compressed_data,
    }

    params = {}

    if lightbox:
        params["lightbox"] = "1"
        params["edit"] = "_blank"
        params["border"] = str(border)
    else:
        params["grid"] = "0"
        params["pv"] = "0"

    if dark == "true":
        params["dark"] = "1"

    params["border"] = str(border)
    params["edit"] = edit

    create_hash = "#create=" + quote(json.dumps(create_obj), safe='')
    params_str = urlencode(params)

    return DRAWIO_BASE_URL + ("?" + params_str if params_str else "") + create_hash


def fetch_url_content(url: str) -> str:
    """Fetch content from a URL.

    Mirrors fetchContent() from index.js.

    Args:
        url: The URL to fetch content from

    Returns:
        The fetched text content

    Raises:
        SystemExit: If the fetch fails
    """
    try:
        with urlopen(url) as response:
            return response.read().decode('utf-8')
    except HTTPError as e:
        print(f"Error: Failed to fetch {url}: {e.code} {e.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as e:
        print(f"Error: Failed to fetch {url}: {e.reason}", file=sys.stderr)
        sys.exit(1)


def is_url(text: str) -> bool:
    """Check if the input string is a URL.

    Mirrors isUrl() from index.js.
    """
    return text.strip().startswith(("http://", "https://"))


def generate_html(url: str, title: str = "Diagram Ready") -> str:
    """Generate a self-contained HTML page with a clickable button to open draw.io.

    Args:
        url: The draw.io URL
        title: Title shown on the HTML page

    Returns:
        Complete HTML page as a string
    """
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
    background: #f8f9fa;
  }}
  .card {{
    text-align: center;
    background: white;
    border-radius: 12px;
    padding: 40px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  }}
  .card h2 {{
    margin: 0 0 8px;
    color: #1a1a1a;
  }}
  .card p {{
    margin: 0 0 24px;
    color: #666;
  }}
  .btn {{
    display: inline-block;
    padding: 14px 32px;
    background: #4285f4;
    color: white;
    text-decoration: none;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 500;
    transition: background 0.2s;
  }}
  .btn:hover {{
    background: #3367d6;
  }}
</style>
</head>
<body>
  <div class="card">
    <h2>{title}</h2>
    <p>Click below to open your diagram in draw.io</p>
    <a class="btn" href="{url}" target="_blank" rel="noopener noreferrer">
      Open in draw.io
    </a>
  </div>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(
        description="Generate draw.io URLs from diagram content. "
                    "Mirrors the full feature set of the draw.io MCP server."
    )
    parser.add_argument(
        "--type", "-t",
        choices=["mermaid", "xml", "csv"],
        default="mermaid",
        help="Diagram format type (default: mermaid)"
    )
    parser.add_argument(
        "--input", "-i",
        help="Input file path (reads from stdin if neither --input nor --url is provided)"
    )
    parser.add_argument(
        "--url", "-u",
        help="Fetch diagram content from this URL instead of a local file"
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output HTML file path"
    )
    parser.add_argument(
        "--title",
        default="Diagram Ready",
        help="Title shown on the HTML page (default: 'Diagram Ready')"
    )
    parser.add_argument(
        "--lightbox",
        action="store_true",
        default=False,
        help="Open in lightbox (read-only) mode"
    )
    parser.add_argument(
        "--dark",
        choices=["auto", "true", "false"],
        default="auto",
        help="Dark mode setting (default: auto)"
    )
    parser.add_argument(
        "--border",
        type=int,
        default=10,
        help="Border size in pixels (default: 10)"
    )
    parser.add_argument(
        "--edit",
        default="_blank",
        help="Edit target (default: _blank)"
    )

    args = parser.parse_args()

    # Read diagram content from URL, file, or stdin
    if args.url:
        diagram_code = fetch_url_content(args.url)
    elif args.input:
        with open(args.input, 'r', encoding='utf-8') as f:
            diagram_code = f.read()
    else:
        diagram_code = sys.stdin.read()

    if not diagram_code.strip():
        print("Error: Empty diagram content", file=sys.stderr)
        sys.exit(1)

    # Generate URL and HTML
    url = generate_drawio_url(
        diagram_code,
        diagram_type=args.type,
        lightbox=args.lightbox,
        dark=args.dark,
        border=args.border,
        edit=args.edit,
    )
    html = generate_html(url, args.title)

    # Write output
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"HTML file written to: {args.output}")


if __name__ == "__main__":
    main()
