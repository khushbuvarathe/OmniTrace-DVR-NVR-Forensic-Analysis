import sys
sys.path.insert(0, r'C:\Users\varat\Desktop\pkgs')

results = {}
for mod, pkg in [('flask','flask'),('fpdf','fpdf2'),('cv2','opencv'),('scapy','scapy')]:
    try:
        m = __import__(mod)
        results[pkg] = getattr(m, '__version__', 'installed')
    except ImportError as e:
        results[pkg] = f'MISSING: {e}'

for k, v in results.items():
    print(f'{k}: {v}')
