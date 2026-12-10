import csv, sys
from pathlib import Path

PHOTO_DATE = "2026-12-08"
LOCATION   = "Hedigalla"

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "test_images")
rows = []

for img_path in sorted(folder.rglob("*")):
    if img_path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        continue

    class_folder = img_path.relative_to(folder).parts[0].lower().replace("_", "").replace(" ", "")
    maturity = "YoungLeaf" if "blister" in class_folder else "MatureLeaf"

    rows.append({
        "file": img_path.relative_to(folder).as_posix(),
        "location": LOCATION,
        "date": PHOTO_DATE,
        "maturity": maturity,
        "symptoms": "",       # only symptoms actually seen on the leaf
        "humidity": "", "temperature": "", "sunshine": "",
    })

out = folder / "metadata.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

young = sum(r["maturity"] == "YoungLeaf" for r in rows)
print(f"Wrote {len(rows)} rows to {out}  ({young} YoungLeaf, {len(rows) - young} MatureLeaf)")