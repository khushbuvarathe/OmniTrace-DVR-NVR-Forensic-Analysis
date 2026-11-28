"""
Install fpdf2 without fonttools (the C-extension that Device Guard blocks).
fpdf2's core PDF generation (text, shapes, cells) works fine without fonttools.
fonttools is only needed for subsetting TTF fonts - we use built-in fonts only.
"""
import subprocess, sys, os

target = r"C:\Users\varat\Desktop\pkgs"
py = sys.executable
print(f"Using Python: {py}\n")

steps = [
    # Remove any broken fpdf2 install first
    ([py, "-m", "pip", "install", "--target", target, "--no-deps", "fpdf2"],
     "fpdf2 (no deps)"),
    # Pillow for image support in reports - try it, may or may not be blocked
    ([py, "-m", "pip", "install", "--target", target, "Pillow"],
     "Pillow"),
]

for cmd, label in steps:
    print(f"--- {label} ---")
    r = subprocess.run(cmd, capture_output=True, text=True)
    output = r.stdout + r.stderr
    for line in [l for l in output.splitlines() if l.strip()][-8:]:
        print(line)
    print(f"exit code: {r.returncode}\n")

# Quick import test
print("--- Verifying fpdf2 import ---")
sys.path.insert(0, target)
try:
    from fpdf import FPDF
    # Quick smoke test
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, "Test OK")
    out = pdf.output()
    print(f"fpdf2 OK — generated {len(out)} bytes of PDF")
except Exception as e:
    print(f"fpdf2 FAILED: {e}")
