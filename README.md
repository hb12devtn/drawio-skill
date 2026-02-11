# drawio-skill

A Claude skill for generating [draw.io](https://www.draw.io) diagrams from natural language requests. Based on the official [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp) project.

When a user asks Claude to create any diagram, this skill generates a clickable URL that opens the diagram directly in the draw.io web editor — no installation required, no data sent to any server.

## Features

- **Three format support**: Mermaid (recommended), CSV, and native XML
- **Full draw.io MCP parity**: Lightbox mode, dark mode, border, URL fetching — mirrors the complete `index.js` feature set
- **Privacy-friendly**: Diagram data is encoded in the URL hash fragment (`#create=...`), which stays client-side and is never transmitted to any server
- **Base64-safe**: Outputs HTML artifacts so the compressed URL never passes through LLM token generation (which would corrupt it)

## Supported Diagram Types

| Category | Examples |
|----------|----------|
| Standard | Flowcharts, org charts, mind maps, timelines, Venn diagrams |
| Software | UML (class, sequence, activity, use case), ERD, architecture diagrams |
| Cloud/Infra | AWS, Azure, GCP, Kubernetes, network topology |
| Engineering | Electrical circuits, digital logic, P&ID, floor plans |
| Business | BPMN, value streams, customer journeys, SWOT |
| UI/UX | Wireframes, mockups, sitemaps |

## Installation

Copy the `drawio-skill` folder into your Claude skills directory:

```
/mnt/skills/user/drawio-skill/
```

### Directory Structure

```
drawio-skill/
├── SKILL.md                              # Skill definition (triggers, instructions)
├── scripts/
│   └── generate_drawio_url.py            # URL generation engine
├── references/
│   └── format-examples.md               # Mermaid, CSV, XML examples & style reference
├── examples/
│   ├── flowchart.mermaid                 # Sample Mermaid flowchart
│   ├── sequence.mermaid                  # Sample sequence diagram
│   ├── orgchart.csv                      # Sample CSV org chart
│   └── basic-shapes.xml                  # Sample draw.io XML
├── tests/
│   └── test_generate_drawio_url.py       # Automated tests
├── README.md
├── LICENSE
└── .gitignore
```

## Usage

### As a Claude Skill

Once installed, Claude will automatically use this skill when a user requests any diagram. Claude will:

1. Determine the best format (Mermaid, CSV, or XML)
2. Generate the diagram code
3. Run `scripts/generate_drawio_url.py` to produce a compressed URL
4. Present an HTML file with a clickable "Open in draw.io" button

### Standalone CLI

The generation script can also be used independently:

```bash
# Mermaid flowchart
python3 scripts/generate_drawio_url.py -t mermaid -i diagram.txt -o output.html

# XML diagram in dark mode with lightbox (read-only)
python3 scripts/generate_drawio_url.py -t xml -i arch.xml -o output.html --lightbox --dark true

# Fetch CSV from a URL
python3 scripts/generate_drawio_url.py -t csv --url https://example.com/org.csv -o output.html

# Pipe from stdin
echo "graph TD; A-->B; B-->C" | python3 scripts/generate_drawio_url.py -t mermaid -o output.html
```

### CLI Flags

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--type` | `-t` | `mermaid` | Diagram format: `mermaid`, `xml`, or `csv` |
| `--input` | `-i` | stdin | Input file path |
| `--url` | `-u` | — | Fetch diagram content from a URL |
| `--output` | `-o` | (required) | Output HTML file path |
| `--title` | — | `Diagram Ready` | Title on the HTML page |
| `--lightbox` | — | off | Read-only view mode |
| `--dark` | — | `auto` | Dark mode: `auto`, `true`, or `false` |
| `--border` | — | `10` | Border size in pixels |
| `--edit` | — | `_blank` | Edit target |

## How It Works

```
User request
    │
    ▼
Claude generates diagram code (Mermaid / CSV / XML)
    │
    ▼
generate_drawio_url.py
    ├── encodeURIComponent(diagram)
    ├── zlib deflateRaw (wbits=-15, raw deflate)
    ├── base64 encode
    ├── JSON wrap: {"type":"...", "compressed":true, "data":"..."}
    └── URL: https://app.diagrams.net/?...#create={encoded_json}
    │
    ▼
HTML page with clickable button
    │
    ▼
User clicks → draw.io opens with diagram ready to edit
```

The `#create=` hash fragment is never sent to draw.io's servers — the browser processes it entirely client-side.

## Running Tests

```bash
python3 tests/test_generate_drawio_url.py
```

## Credits

- Based on the official [draw.io MCP server](https://github.com/jgraph/drawio-mcp) by [JGraph](https://github.com/jgraph)
- URL generation logic mirrors `src/index.js` from `@drawio/mcp` v1.1.0
- HTML artifact pattern from `src/claude-project-instructions.txt`

## License

MIT — see [LICENSE](LICENSE)
