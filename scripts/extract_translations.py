# -*- coding: utf-8 -*-
"""استخراج رشته‌های ترجمه‌پذیر از templateها و فایل‌های py پروژه.

خروجی: فایل فارسی-متنیِ همهٔ msgidها برای ساخت locale/fa/django.po
اجرا:  python3 scripts/extract_translations.py
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

TEMPLATES = BASE / "templates"
CODE_DIRS = ["core", "expenses", "vehicles", "dashboard", "config"]

TRANS_RE = re.compile(r"""{%\s*translate\s+(['"])(.+?)\1""")
GETTEXT_RE = re.compile(r"""_lazy?\(\s*(['"])(.+?)\1""")
GETTEXT2_RE = re.compile(r"""(?:[^a-zA-Z_]|^)_\(\s*(['"])(.+?)\1""")

found = set()

for tpl in TEMPLATES.rglob("*.html"):
    text = tpl.read_text(encoding="utf-8")
    for m in TRANS_RE.finditer(text):
        found.add(m.group(2))

for d in CODE_DIRS:
    for py in (BASE / d).rglob("*.py"):
        if "__pycache__" in str(py):
            continue
        text = py.read_text(encoding="utf-8")
        for m in GETTEXT_RE.finditer(text):
            found.add(m.group(2))
        for m in GETTEXT2_RE.finditer(text):
            found.add(m.group(2))

for s in sorted(found):
    sys.stdout.write(s + "\n---\n")
sys.stderr.write(f"\nTotal: {len(found)} strings\n")
