"""Run this with: python install_deps.py
Installs all required packages to C:\\Users\\varat\\Desktop\\pkgs
"""
import subprocess, sys

pkgs = ["flask==3.0.3", "fpdf2", "pytest", "opencv-python-headless", "scapy"]
target = r"C:\Users\varat\Desktop\pkgs"

for pkg in pkgs:
    print(f"\n=== Installing {pkg} ===")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", pkg, f"--target={target}"],
        capture_output=True, text=True
    )
    out = result.stdout + result.stderr
    # Print last few lines to keep output short
    lines = [l for l in out.splitlines() if l.strip()]
    for line in lines[-5:]:
        print(line)
    if result.returncode != 0:
        print(f"  !! Failed with code {result.returncode}")
    else:
        print(f"  OK")
