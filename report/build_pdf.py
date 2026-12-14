"""Turn report/report.md into report/report.pdf.

Run:  pip install markdown==3.7   (once)
      python report/build_pdf.py  (needs Chrome or Edge)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
BROWSERS = ["chrome", "google-chrome", "chromium", "msedge",
            "C:/Program Files/Google/Chrome/Application/chrome.exe",
            "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
STYLE = """
@page { size: letter; margin: 2cm; }
body { font: 10.5pt/1.45 Georgia, serif; color: #191919; }
h1, h2, h3 { font-family: Arial, sans-serif; line-height: 1.2; break-after: avoid; }
h1 { font-size: 20pt; } h2 { font-size: 14pt; margin-top: 1.5em; } h3 { font-size: 11.5pt; }
table { border-collapse: collapse; margin: .8em 0; font: 9pt Arial, sans-serif; }
tr { break-inside: avoid; }
p:has(+ table) { break-after: avoid; }
th, td { border-bottom: 1px solid #ddd; padding: 3px 9px; text-align: left; }
img { max-width: 100%; }
p:has(img) { break-inside: avoid; }
code { font: 9pt Consolas, monospace; background: #f3f3f3; padding: 0 2px; }
pre { background: #f3f3f3; padding: 8px; break-inside: avoid; }
"""


def main():
    text = (HERE / "report.md").read_text(encoding="utf-8")
    if "[TAYO:" in text:
        print("Note: the report still has", text.count("[TAYO:"), "[TAYO: ...] notes to replace.")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    page = (f"<!doctype html><html lang='en'><meta charset='utf-8'><title>Mini-Copilot</title>"
            f"<base href='{HERE.as_uri()}/'><style>{STYLE}</style>{body}</html>")
    browser = next((shutil.which(b) for b in BROWSERS if shutil.which(b)), None)
    if not browser:
        sys.exit("Chrome or Edge not found")
    pdf = HERE / "report.pdf"
    pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html = Path(tmp) / "report.html"
        html.write_text(page, encoding="utf-8")
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp}/profile", f"--print-to-pdf={pdf}", html.as_uri()],
                       check=True, capture_output=True, timeout=120)
    if not pdf.exists():
        sys.exit("The browser did not create the PDF")
    print("Saved", pdf)


if __name__ == "__main__":
    main()
