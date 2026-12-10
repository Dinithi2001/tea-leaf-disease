# Evaluation results (n = 462 test images)

## Table 1. Ablation study

| Configuration | Accuracy (%) | Macro F1 (%) | Δ Macro F1 vs full system |
|---|---:|---:|---:|
| CNN only | 84.4 | 83.8 | -9.6 |
| Fusion without symptoms | 87.2 | 86.9 | -6.5 |
| Fusion without environment | 92.2 | 92.3 | -1.1 |
| Fusion without maturity | 93.3 | 92.9 | -0.5 |
| **Full system (CNN + ontology)** | **93.7** | **93.4** | — |

## Table 2. Per-class results, CNN only vs full system

| Class | n | Precision CNN | Precision Full | Recall CNN | Recall Full | F1 CNN | F1 Full | Δ F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blister Blight | 100 | 88.9 | 93.5 | 88.0 | 100.0 | 88.4 | 96.6 | +8.2 |
| Cercosporella | 100 | 74.2 | 94.2 | 98.0 | 98.0 | 84.5 | 96.1 | +11.6 |
| Grey Blight | 62 | 80.7 | 96.3 | 74.2 | 83.9 | 77.3 | 89.7 | +12.3 |
| Healthy | 100 | 91.5 | 100.0 | 86.0 | 86.0 | 88.7 | 92.5 | +3.8 |
| Red Rust | 100 | 90.0 | 87.4 | 72.0 | 97.0 | 80.0 | 91.9 | +11.9 |

## Table 3. Decision levels of the full system

| Decision level | Images | Share (%) | Accuracy (%) |
|---|---:|---:|---:|
| Confirmed | 132 | 28.6 | 98.5 |
| Possible | 180 | 39.0 | 98.3 |
| Uncertain | 64 | 13.9 | 62.5 |
| Healthy | 86 | 18.6 | 100.0 |

## Table 4. Effect of ontology fusion on CNN predictions

| Outcome | Images |
|---|---:|
| Fusion changed the CNN's label | 51 |
| … and corrected a CNN error | 44 |
| … and broke a correct CNN prediction | 1 |
| … changed one wrong label to another wrong label | 6 |
