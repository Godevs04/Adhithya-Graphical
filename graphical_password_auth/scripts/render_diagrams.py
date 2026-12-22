"""
Render every Mermaid diagram (documentation/diagrams/**/*.mmd) to PNG.

Requires Node.js and the Mermaid CLI:
    npm install -g @mermaid-js/mermaid-cli      (or set MMDC=/path/to/mmdc)
Uses the locally installed Google Chrome when PUPPETEER_EXECUTABLE_PATH is set.

    python scripts/render_diagrams.py
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "documentation" / "diagrams"
CONFIG = {
    "theme": "default",
    "themeVariables": {
        "fontFamily": "Arial, Helvetica, sans-serif",
        "primaryColor": "#dbeafe",
        "primaryBorderColor": "#2563eb",
        "lineColor": "#334155",
        "fontSize": "15px",
    },
}


def main():
    mmdc = os.environ.get("MMDC") or shutil.which("mmdc")
    if not mmdc:
        sys.exit("mmdc not found. Install with: npm install -g @mermaid-js/mermaid-cli")
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "config.json"
        cfg.write_text(json.dumps(CONFIG))
        puppeteer = Path(tmp) / "puppeteer.json"
        puppeteer.write_text(json.dumps({"args": ["--no-sandbox"]}))
        failures = 0
        for source in sorted(ROOT.rglob("*.mmd")):
            target = source.with_suffix(".png")
            cmd = [
                mmdc,
                "-i",
                str(source),
                "-o",
                str(target),
                "-c",
                str(cfg),
                "-p",
                str(puppeteer),
                "-b",
                "white",
                "-s",
                "2",
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            status = "ok" if result.returncode == 0 else "FAILED"
            failures += result.returncode != 0
            print(f"{status:6} {source.relative_to(ROOT)}")
            if result.returncode:
                print(result.stderr[-800:])
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
