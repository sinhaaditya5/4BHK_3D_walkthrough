"""Fail if build.py or lib/shell.py hard-code a dimension.

    .venv/bin/python blender/tools/test_no_literals.py

Allowed bare numbers: 0, 1, 2, 0.5 and unit constants (12, 0.3048, 0.0254).
Every other number must come from dimensions.toml.
"""
import io
import pathlib
import sys
import tokenize

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILES = [ROOT / "blender" / "build.py", ROOT / "blender" / "lib" / "shell.py"]
ALLOWED = {0, 1, 2, 0.5, 12, 0.3048, 0.0254}

bad = []
for f in FILES:
    for tok in tokenize.generate_tokens(io.StringIO(f.read_text()).readline):
        if tok.type == tokenize.NUMBER:
            v = float(tok.string.replace("_", ""))
            if v not in ALLOWED:
                bad.append(f"{f.relative_to(ROOT)}:{tok.start[0]}: {tok.string}")
for b in bad:
    print("LITERAL", b)
print(f"{'FAILED' if bad else 'PASSED'}: {len(bad)} dimension literal(s) in {len(FILES)} files")
sys.exit(1 if bad else 0)
