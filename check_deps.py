import importlib
mods = ["pymongo", "bcrypt", "cryptography", "flask", "reportlab", "docx", "pptx", "pypdf"]
for m in mods:
    try:
        importlib.import_module(m)
        print(f"{m}: OK")
    except ImportError as e:
        print(f"{m}: MISSING ({e})")
