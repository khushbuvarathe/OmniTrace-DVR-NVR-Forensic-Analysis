"""
Install fpdf2 2.7.4 — last version before fonttools became a hard dependency.
"""
import subprocess, sys, os, shutil

py = sys.executable
target = r"C:\Users\varat\Desktop\pkgs"

# Remove existing broken fpdf2 from pkgs
for entry in os.listdir(target):
    if entry.lower().startswith(("fpdf", "fonttools")):
        full = os.path.join(target, entry)
        try:
            shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
            print(f"Removed from pkgs: {entry}")
        except Exception as e:
            print(f"  skip {entry}: {e}")

# Install fpdf2 2.7.4 (pure-python, no fonttools dep)
print("\nInstalling fpdf2==2.7.4 ...")
r = subprocess.run(
    [py, "-m", "pip", "install", "fpdf2==2.7.4", "--no-deps",
     "--target", target],
    capture_output=True, text=True
)
for line in [l for l in (r.stdout+r.stderr).splitlines() if l.strip()][-8:]:
    print(line)
print(f"exit: {r.returncode}")

# Verify
print("\nVerifying import ...")
for k in list(sys.modules.keys()):
    if 'fpdf' in k or 'fonttools' in k:
        del sys.modules[k]
sys.path.insert(0, target)
try:
    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, "Report test")
    out = pdf.output()
    print(f"fpdf2 OK — {len(out)} bytes generated")
except Exception as e:
    print(f"fpdf2 FAILED: {e}")
