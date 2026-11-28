"""Install remaining deps: fpdf2 (pure-python only) + scapy"""
import subprocess, sys

target = r"C:\Users\varat\Desktop\pkgs"

# fpdf2 2.7.9 is the last version before fonttools became a hard dependency
# Try installing without fonttools first
cmds = [
    # scapy - pure python
    [sys.executable, "-m", "pip", "install", "scapy", f"--target={target}"],
    # fpdf2 without optional font deps
    [sys.executable, "-m", "pip", "install", "fpdf2", "--no-deps", f"--target={target}"],
    # Pillow is needed by fpdf2 for image embedding (try it)
    [sys.executable, "-m", "pip", "install", "Pillow", f"--target={target}"],
]

for cmd in cmds:
    pkg = cmd[4]
    print(f"\n=== {pkg} ===")
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).splitlines()
    for line in [l for l in out if l.strip()][-6:]:
        print(line)
    print("exit:", r.returncode)
