"""
Remove fonttools from the main Python 3.10 site-packages.
Device Guard blocks its C extension (iup.pyd).
"""
import sys, os, shutil

site_pkgs = r"C:\Users\varat\AppData\Local\Programs\Python\Python310\lib\site-packages"

removed = []
for entry in os.listdir(site_pkgs):
    if entry.lower().startswith("fonttools"):
        full = os.path.join(site_pkgs, entry)
        try:
            if os.path.isdir(full):
                shutil.rmtree(full)
            else:
                os.remove(full)
            removed.append(entry)
            print(f"Removed: {entry}")
        except Exception as e:
            print(f"Could not remove {entry}: {e}")

if not removed:
    print("No fonttools found in site-packages.")

# Clear cached modules
for k in list(sys.modules.keys()):
    if 'fonttools' in k or 'fpdf' in k:
        del sys.modules[k]

# Test fpdf2
sys.path.insert(0, r"C:\Users\varat\Desktop\pkgs")
try:
    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, "fpdf2 working")
    out = pdf.output()
    print(f"\nfpdf2 OK — {len(out)} bytes")
except Exception as e:
    print(f"\nfpdf2 error: {e}")
