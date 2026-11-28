"""
Sets Python 3.10 as the default for the py launcher by writing
%LOCALAPPDATA%\py.ini, then verifies the change.
"""
import os, subprocess, sys

# 1. Write py.ini
ini_path = os.path.join(os.environ["LOCALAPPDATA"], "py.ini")
ini_content = "[defaults]\npython=3.10\n"
with open(ini_path, "w") as f:
    f.write(ini_content)
print(f"Written: {ini_path}")
print("Content:", ini_content.strip())

# 2. Verify py launcher now resolves to 3.10
result = subprocess.run(["py", "--version"], capture_output=True, text=True)
version = (result.stdout + result.stderr).strip()
print(f"\npy --version → {version}")

# 3. Confirm the exact path
result2 = subprocess.run(["py", "-c", "import sys; print(sys.executable)"],
                         capture_output=True, text=True)
exe = (result2.stdout + result2.stderr).strip()
print(f"py executable  → {exe}")

if "3.10" in version:
    print("\n✓ Python 3.10 is now the default for the py launcher.")
else:
    print("\n✗ Default did not change — check py.ini manually.")
