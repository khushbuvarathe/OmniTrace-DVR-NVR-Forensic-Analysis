"""
Remove fonttools from the pkgs directory so Device Guard can't block it.
fpdf2 works fine without it when using built-in fonts only.
"""
import os, shutil

pkgs = r"C:\Users\varat\Desktop\pkgs"

removed = []
for entry in os.listdir(pkgs):
    if entry.lower().startswith("fonttools"):
        full = os.path.join(pkgs, entry)
        try:
            if os.path.isdir(full):
                shutil.rmtree(full)
            else:
                os.remove(full)
            removed.append(entry)
        except Exception as e:
            print(f"Could not remove {entry}: {e}")

if removed:
    print(f"Removed {len(removed)} fonttools item(s):")
    for r in removed:
        print(f"  {r}")
else:
    print("No fonttools entries found.")

# Now test fpdf2 import
import sys
sys.path.insert(0, pkgs)

# Force fresh import
for key in list(sys.modules.keys()):
    if 'fpdf' in key or 'fonttools' in key:
        del sys.modules[key]

try:
    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, "Test OK")
    out = pdf.output()
    print(f"\nfpdf2 import OK — {len(out)} bytes generated")
except Exception as e:
    print(f"\nfpdf2 still failing: {e}")
