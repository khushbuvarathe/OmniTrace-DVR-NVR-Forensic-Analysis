"""Find where 'iup' comes from."""
import sys, os
sys.path.insert(0, r"C:\Users\varat\Desktop\pkgs")

# Patch __import__ to trace iup
_real_import = __builtins__.__import__ if hasattr(__builtins__, '__import__') else __import__

import builtins
_orig = builtins.__import__

def _traced(name, *args, **kwargs):
    if 'iup' in name.lower():
        import traceback
        print(f"\n>>> importing: {name}")
        traceback.print_stack(limit=8)
    return _orig(name, *args, **kwargs)

builtins.__import__ = _traced

try:
    from fpdf import FPDF
    print("FPDF imported OK")
except Exception as e:
    print(f"Error: {e}")
finally:
    builtins.__import__ = _orig
