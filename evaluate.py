"""
Batch evaluation of the full diagnosis system (CNN + ontology fusion) on labelled test images.

Test set layout: one folder per true class (folder names are matched the same way as the
CNN's class codes, so "Blister_Blight", "BlisterBlight" and "bb" all work):

    test_images/
        Blister_Blight/  img001.jpg ...
        Cercosporella/   ...
        Grey_Blight/     ...
        Healthy/         ...
        Red_Rust/        ...
        metadata.csv     (optional)

metadata.csv gives each image's real context. Every column except "file" is optional,
and a blank cell falls back to the command-line default:

    file,location,date,maturity,symptoms,humidity,temperature,sunshine
    Red_Rust/img001.jpg,Kandy,2026-10-03,MatureLeaf,OrangeRustPatches;...,,,
    Healthy/img007.jpg,Galle,2026-11-20,YoungLeaf,,84.2,26.1,4.3

  file         path relative to the test folder
  location     a plantation name from locations.py
  date         photo date (YYYY-MM-DD); weather is averaged over the days before it
  maturity     one of the ontology's maturity stages (see the output's header)
  symptoms     symptom class names separated by ";" (as recorded by whoever saw the leaf)
  humidity, temperature, sunshine
               fixed weather readings; when all three are given, the weather API is skipped

Usage:
    python evaluate.py test_images
    python evaluate.py test_images --location Kandy --date 2026-11-01 --maturity MatureLeaf
    python evaluate.py test_images --humidity 85 --temperature 22 --sunshine 4

Writes evaluation_results/predictions.csv (one row per image) and
evaluation_results/metrics.json, and prints a summary.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from keras.utils import load_img, img_to_array

import integration as system
from locations import TEA_PLANTATIONS
from symptoms import score_symptoms, ALL_SYMPTOMS
from weather import get_weather

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
LABELS = sorted({system.class_name(code) for code in system.class_list} | {"Healthy"})
PLANTATIONS = {site["name"].lower(): site for site in TEA_PLANTATIONS.values()}

# Fusion variants for the ablation study: each one drops a single evidence source.
VARIANTS = {
    "full_system": {},
    "no_environment": {"w_environment": 0.0},
    "no_symptoms": {"w_symptom": 0.0},
    "no_maturity": {"w_maturity": 0.0},
}


# ---------- Inputs ----------

def find_images(test_dir):
    """[(relative path, true label)] for every image in a class folder."""
    images = []
    for folder in sorted(p for p in test_dir.iterdir() if p.is_dir()):
        label = system.class_name(folder.name)
        if label not in LABELS:
            print(f"Skipping folder '{folder.name}': not one of the classes {LABELS}")
            continue
        for path in sorted(folder.rglob("*")):
            if path.suffix.lower() in IMAGE_EXTENSIONS:
                images.append((path.relative_to(test_dir).as_posix(), label))
    return images


def read_metadata(test_dir):
    path = test_dir / "metadata.csv"
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {row["file"].replace("\\", "/").strip(): row for row in csv.DictReader(f)}


def cell(row, column, default):
    value = (row.get(column) or "").strip()
    return value if value else default


_weather_cache = {}

def weather_for(location, photo_date):
    """Average weather before photo_date at a plantation, fetched once per (place, date)."""
    key = (location.lower(), photo_date)
    if key not in _weather_cache:
        site = PLANTATIONS.get(location.lower())
        if site is None:
            raise ValueError(f"Unknown location '{location}'. Use one of: "
                             f"{[s['name'] for s in TEA_PLANTATIONS.values()]}")
        _weather_cache[key] = get_weather(site["lat"], site["lon"], photo_date)
    return _weather_cache[key]


def image_context(row, args):
    """Location, date, maturity, symptoms and weather for one image."""
    location = cell(row, "location", args.location)
    photo_date = date.fromisoformat(cell(row, "date", args.date))
    maturity = cell(row, "maturity", args.maturity)
    if maturity not in system.MATURITY_STAGES:
        raise ValueError(f"Unknown maturity '{maturity}'. Use one of: {system.MATURITY_STAGES}")

    symptoms = [s.strip() for s in cell(row, "symptoms", "").split(";") if s.strip()]
    unknown = [s for s in symptoms if s not in ALL_SYMPTOMS]
    if unknown:
        raise ValueError(f"Unknown symptoms {unknown}. Use names from: {ALL_SYMPTOMS}")

    fixed = [cell(row, c, getattr(args, c)) for c in ("humidity", "temperature", "sunshine")]
    if all(v is not None for v in fixed):
        humidity, temperature, sunshine = (float(v) for v in fixed)
    else:
        humidity, temperature, sunshine = weather_for(location, photo_date)

    return {"location": location, "date": photo_date.isoformat(), "maturity": maturity,
            "symptoms": symptoms, "humidity": humidity, "temperature": temperature,
            "sunshine": sunshine, "month": photo_date.month}


# ---------- The system, without the interactive prompts ----------

def cnn_probabilities(image_path):
    """Same as integration.predict_disease, without Keras's per-image progress bar."""
    img = load_img(image_path, target_size=system.model.input_shape[1:3])
    batch = np.expand_dims(img_to_array(img), axis=0)
    predictions = system.model.predict(batch, verbose=0)[0]
    return {system.class_name(code): float(p) for code, p in zip(system.class_list, predictions)}


def diagnose(cnn_results, ctx, **weights):
    """(predicted label, decision level, final score) exactly as integration.py decides it."""
    if system.is_healthy_result(cnn_results, ctx["symptoms"]):
        return "Healthy", "healthy", cnn_results["Healthy"]

    h, t, s, m = ctx["humidity"], ctx["temperature"], ctx["sunshine"], ctx["month"]
    ranked = system.score_diseases(
        cnn_results,
        system.check_environmental_support(h, t, s, m),
        score_symptoms(ctx["symptoms"]),
        system.check_maturity_support(ctx["maturity"]),
        environmental_matches=system.check_environmental_match(h, t, s, m),
        **weights,
    )
    top, info = next(iter(ranked.items()))
    level, _ = system.classify_diagnosis(info)
    return top, level, info["final_score"]


# ---------- Metrics ----------

def metrics(y_true, y_pred):
    confusion = {t: {p: 0 for p in LABELS} for t in LABELS}
    for t, p in zip(y_true, y_pred):
        confusion[t][p] += 1

    per_class = {}
    for label in LABELS:
        tp = confusion[label][label]
        predicted = sum(confusion[t][label] for t in LABELS)
        actual = sum(confusion[label].values())
        precision = tp / predicted if predicted else 0.0
        recall = tp / actual if actual else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {"precision": precision, "recall": recall, "f1": f1, "support": actual}

    present = [l for l in LABELS if per_class[l]["support"]]
    return {
        "accuracy": sum(t == p for t, p in zip(y_true, y_pred)) / len(y_true),
        "macro_f1": sum(per_class[l]["f1"] for l in present) / len(present),
        "per_class": per_class,
        "confusion_matrix": confusion,
    }


def print_report(name, m):
    print(f"\n=== {name} ===")
    print(f"Accuracy: {m['accuracy']:.1%}   Macro F1 (classes in test set): {m['macro_f1']:.3f}")
    print(f"{'class':<15}{'precision':>10}{'recall':>10}{'f1':>8}{'n':>6}")
    for label, c in m["per_class"].items():
        print(f"{label:<15}{c['precision']:>10.1%}{c['recall']:>10.1%}{c['f1']:>8.3f}{c['support']:>6}")
    width = max(len(l) for l in LABELS) + 2
    print("\nConfusion matrix (rows = true, columns = predicted):")
    print(" " * width + "".join(f"{l[:10]:>11}" for l in LABELS))
    for t in LABELS:
        print(f"{t:<{width}}" + "".join(f"{m['confusion_matrix'][t][p]:>11}" for p in LABELS))


# ---------- Main ----------

def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("test_dir", type=Path)
    parser.add_argument("--out", type=Path, default=Path("evaluation_results"))
    parser.add_argument("--location", default="Nuwara Eliya",
                        help="default plantation for images without one in metadata.csv")
    parser.add_argument("--date", default=date.today().isoformat(),
                        help="default photo date (YYYY-MM-DD)")
    parser.add_argument("--maturity", default=system.MATURITY_STAGES[0],
                        help=f"default maturity, one of {system.MATURITY_STAGES}")
    parser.add_argument("--humidity", type=float, help="fixed default humidity %%")
    parser.add_argument("--temperature", type=float, help="fixed default temperature °C")
    parser.add_argument("--sunshine", type=float, help="fixed default sunshine h/day")
    args = parser.parse_args()

    images = find_images(args.test_dir)
    if not images:
        raise SystemExit(f"No images found in class folders under {args.test_dir}")
    metadata = read_metadata(args.test_dir)
    missing = [f for f, _ in images if f not in metadata]
    print(f"{len(images)} test images, {Counter(l for _, l in images)}")
    if metadata and missing:
        print(f"{len(missing)} images have no metadata.csv row and use the defaults.")

    rows = []
    for i, (rel, truth) in enumerate(images, 1):
        ctx = image_context(metadata.get(rel, {}), args)
        cnn = cnn_probabilities(args.test_dir / rel)
        row = {"file": rel, "true": truth, "cnn_pred": max(cnn, key=cnn.get),
               **{f"cnn_{k}": round(v, 4) for k, v in cnn.items()},
               **{k: v for k, v in ctx.items() if k != "symptoms"},
               "symptoms": ";".join(ctx["symptoms"])}
        for variant, weights in VARIANTS.items():
            pred, level, score = diagnose(cnn, ctx, **weights)
            row[f"{variant}_pred"] = pred
            if variant == "full_system":
                row["level"], row["final_score"] = level, round(score, 4)
        rows.append(row)
        mark = "ok " if row["full_system_pred"] == truth else "ERR"
        print(f"[{i}/{len(images)}] {mark} {rel}: true={truth} cnn={row['cnn_pred']} "
              f"system={row['full_system_pred']} ({row['level']})")

    y_true = [r["true"] for r in rows]
    results = {"n_images": len(rows), "labels": LABELS}
    results["cnn_only"] = metrics(y_true, [r["cnn_pred"] for r in rows])
    for variant in VARIANTS:
        results[variant] = metrics(y_true, [r[f"{variant}_pred"] for r in rows])

    # How trustworthy each decision level is: share of correct diagnoses at that level.
    by_level = defaultdict(list)
    for r in rows:
        by_level[r["level"]].append(r["full_system_pred"] == r["true"])
    results["decision_levels"] = {lvl: {"count": len(v), "accuracy": sum(v) / len(v)}
                                  for lvl, v in by_level.items()}

    # Where the fusion changed the CNN's answer, and whether that helped.
    changed = [r for r in rows if r["cnn_pred"] != r["full_system_pred"]]
    results["fusion_changes"] = {
        "changed": len(changed),
        "fixed_cnn_error": sum(r["full_system_pred"] == r["true"] for r in changed),
        "broke_correct_cnn": sum(r["cnn_pred"] == r["true"] for r in changed),
    }

    print_report("CNN only", results["cnn_only"])
    print_report("Full system (CNN + ontology fusion)", results["full_system"])

    print("\n=== Ablation (accuracy / macro F1) ===")
    for name in ["cnn_only", *VARIANTS]:
        print(f"{name:<16}{results[name]['accuracy']:>8.1%}{results[name]['macro_f1']:>8.3f}")

    print("\n=== Decision levels (full system) ===")
    for lvl, d in results["decision_levels"].items():
        print(f"{lvl:<11} {d['count']:>4} images, {d['accuracy']:.1%} correct")

    fc = results["fusion_changes"]
    print(f"\nFusion changed the CNN's answer on {fc['changed']} images: "
          f"fixed {fc['fixed_cnn_error']}, broke {fc['broke_correct_cnn']}.")

    args.out.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with open(args.out / "predictions.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    with open(args.out / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nWrote {args.out / 'predictions.csv'} and {args.out / 'metrics.json'}")


if __name__ == "__main__":
    main()
