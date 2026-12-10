# Evaluation results (n = 462 test images)

Runs compared: **No symptoms**; **Symptoms by disease**. The first run (**No symptoms**) is the main result.

## Table 1. Accuracy, macro F1 and paired change against the CNN

| Configuration | No symptoms: accuracy (%) | No symptoms: macro F1 | No symptoms: corrected / introduced | No symptoms: McNemar | Symptoms by disease: accuracy (%) | Symptoms by disease: macro F1 | Symptoms by disease: corrected / introduced | Symptoms by disease: McNemar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CNN only | 84.4 | 0.838 | — | — | 84.4 | 0.838 | — | — |
| Fusion without environment | 85.5 | 0.847 | 5 / 0 | p = 0.063 | 92.2 | 0.923 | 36 / 0 | p < 0.001 |
| Fusion without maturity | 86.4 | 0.859 | 18 / 9 | p = 0.122 | 93.3 | 0.929 | 42 / 1 | p < 0.001 |
| Fusion without symptoms | 87.0 | 0.866 | 20 / 8 | p = 0.036 | 87.2 | 0.869 | 21 / 8 | p = 0.024 |
| **Full system (CNN + ontology)** | **87.0** | **0.866** | 20 / 8 | p = 0.036 | **93.7** | **0.934** | 44 / 1 | p < 0.001 |

Corrected = CNN wrong, configuration right. Introduced = CNN right, configuration wrong. McNemar = exact two-sided test on those discordant images.

## Table 2. Per-class results, CNN only vs full system (No symptoms)

| Class | Images | CNN precision | CNN recall | CNN F1 | Full precision | Full recall | Full F1 | Δ F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blister Blight | 100 | 0.889 | 0.880 | 0.884 | 0.921 | 0.930 | 0.925 | +0.041 |
| Cercosporella | 100 | 0.742 | 0.980 | 0.845 | 0.857 | 0.900 | 0.878 | +0.033 |
| Grey Blight | 62 | 0.807 | 0.742 | 0.773 | 0.857 | 0.774 | 0.814 | +0.040 |
| Healthy | 100 | 0.915 | 0.860 | 0.887 | 0.915 | 0.860 | 0.887 | +0.000 |
| Red Rust | 100 | 0.900 | 0.720 | 0.800 | 0.802 | 0.850 | 0.825 | +0.025 |
| **Macro average** | 462 | 0.851 | 0.836 | 0.838 | 0.870 | 0.863 | 0.866 | +0.028 |

## Table 3. Per-class results, CNN only vs full system (Symptoms by disease)

| Class | Images | CNN precision | CNN recall | CNN F1 | Full precision | Full recall | Full F1 | Δ F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blister Blight | 100 | 0.889 | 0.880 | 0.884 | 0.935 | 1.000 | 0.966 | +0.082 |
| Cercosporella | 100 | 0.742 | 0.980 | 0.845 | 0.942 | 0.980 | 0.961 | +0.116 |
| Grey Blight | 62 | 0.807 | 0.742 | 0.773 | 0.963 | 0.839 | 0.897 | +0.123 |
| Healthy | 100 | 0.915 | 0.860 | 0.887 | 1.000 | 0.860 | 0.925 | +0.038 |
| Red Rust | 100 | 0.900 | 0.720 | 0.800 | 0.874 | 0.970 | 0.919 | +0.119 |
| **Macro average** | 462 | 0.851 | 0.836 | 0.838 | 0.943 | 0.930 | 0.934 | +0.096 |

## Table 4. Decision levels of the full system

| Decision level | No symptoms: images | No symptoms: accuracy (%) | No symptoms: errors | Symptoms by disease: images | Symptoms by disease: accuracy (%) | Symptoms by disease: errors |
|---|---:|---:|---:|---:|---:|---:|
| Confirmed | 17 | 88.2 | 2 | 132 | 98.5 | 2 |
| Possible | 193 | 98.4 | 3 | 180 | 98.3 | 3 |
| Uncertain | 158 | 70.3 | 47 | 64 | 62.5 | 24 |
| Healthy (no fused level) | 94 | 91.5 | 8 | 86 | 100.0 | 0 |
| **All images** | 462 | 87.0 | 60 | 462 | 93.7 | 29 |

Errors labelled Uncertain: No symptoms: 47 of 60 (78.3%); Symptoms by disease: 24 of 29 (82.8%)

## Table 5. Effect of ontology fusion on CNN predictions

| Outcome | No symptoms | Symptoms by disease |
|---|---:|---:|
| Fusion changed the CNN's label | 35 | 51 |
| … and corrected a CNN error | 20 | 44 |
| … and introduced a new error | 8 | 1 |
| … changed one wrong label to another wrong label | 7 | 6 |
| Net images gained | +12 | +43 |
