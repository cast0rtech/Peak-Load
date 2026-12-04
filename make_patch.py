"""Create a small frontend-only update ZIP for the Windows portable build."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import sys

ROOT = Path(__file__).resolve().parent
dist = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"
output = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "release" / "Spitzenlast-Patch.zip"
if not (dist / "index.html").is_file():
    raise SystemExit(f"Frontend dist/index.html nicht gefunden: {dist}")
output.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
    archive.write(ROOT / "apply_patch.bat", "apply_patch.bat")
    archive.write(ROOT / "PATCH-INSTRUCCIONES.txt", "PATCH-INSTRUCCIONES.txt")
    for path in sorted(dist.rglob("*")):
        if path.is_file():
            archive.write(path, (Path("patch") / "dist" / path.relative_to(dist)).as_posix())
print(f"Patch portable creado: {output.resolve()}")
