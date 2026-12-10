## 4.4 Paired evaluation of CNN-only and hybrid diagnosis
A set of 462 labelled tea leaf images photographed at Hedigalla on 8 December 2026 was used to compare the CNN with the full TeaGuard pipeline. It contained 100 images each of blister blight, Cercosporella leaf disease, Healthy and red rust, and 62 grey blight images. These images were collected after model training and were not part of the training, validation or 516-image test sets, so they form an independent test set. The CNN's accuracy on this set (84.4%) was lower than on the held-out test set in Section 4.1 (90.89%), which suggests that performance falls on newly collected field images. Each image was processed once by the saved MobileNetV2 model. The same CNN probabilities were then scored by the knowledge layer, so every comparison in this section is paired on identical images and identical image evidence.

The contextual inputs were assigned rather than recorded leaf by leaf. All images shared the capture date and garden location, so the weather service returned one summary for the whole set: mean relative humidity of 90.2%, mean temperature of 25.8 °C and 7.8 hours of sunshine per day. Maturity was assigned by reference class. Blister blight images were entered as young leaves and all other images as mature leaves. Two symptom conditions were run on the same images. In the first, no symptoms were reported. In the second, each image was given the symptoms that the ontology stores for its reference disease. The second condition therefore uses knowledge of the correct class and is reported as an upper bound, not as an estimate of field accuracy. Within each condition, an ablation set the weight of one evidence source to zero and left the other weights unchanged. Following Section 3.9, the results are interpreted as a scenario analysis.

@ Table 4.6. Accuracy, macro-F1 and paired change against the CNN on 462 images
| Configuration | No symptoms: accuracy | No symptoms: macro F1 | No symptoms: corrected / introduced errors | Reference symptoms: accuracy | Reference symptoms: macro F1 | Reference symptoms: corrected / introduced errors |
| CNN only | 84.4% | 0.838 | – | 84.4% | 0.838 | – |
| Hybrid without environmental evidence | 85.5% | 0.847 | 5 / 0 | 92.2% | 0.923 | 36 / 0 |
| Hybrid without maturity evidence | 86.4% | 0.859 | 18 / 9 | 93.3% | 0.929 | 42 / 1 |
| Hybrid without symptom evidence | 87.0% | 0.866 | 20 / 8 | 87.2% | 0.869 | 21 / 8 |
| Hybrid, all evidence | 87.0% | 0.866 | 20 / 8 | 93.7% | 0.934 | 44 / 1 |

Corrected errors are images that the CNN misclassified and the hybrid configuration classified correctly. Introduced errors are the reverse. Significance was assessed with an exact McNemar test on these discordant images.

With no symptoms reported, the hybrid system changed the CNN's leading class for 35 images. It corrected 20 CNN errors and introduced 8, and the remaining 7 changes replaced one incorrect class with another. The net gain was 12 images, or 2.6 percentage points (p = 0.036). Removing the symptom component had no effect in this condition because no symptoms were supplied. Removing the maturity component left 18 corrections and 9 new errors (p = 0.12). Removing the environmental component left 5 corrections and no new errors (p = 0.063). Because maturity was assigned from the reference class, the hybrid result without maturity evidence (86.4%) is the more conservative estimate of the contextual gain. Because all images shared one weather summary, the environmental component acted as a fixed preference for the diseases whose conditions were met, rather than as evidence specific to each image.

With reference symptoms supplied, the hybrid system corrected 44 CNN errors and introduced 1 (p < 0.001), reaching 93.7% accuracy. Symptom evidence made the largest contribution. Removing it reduced accuracy to 87.2%, whereas removing environmental or maturity evidence reduced accuracy by only 1.5 and 0.4 percentage points. The hybrid without symptom evidence scored 87.2% in this condition and 87.0% in the no-symptom condition. The difference arises because the Healthy early exit applies only when no symptoms are reported. When symptoms are supplied, a Healthy CNN prediction is set aside and the diseases are scored, even if the symptom weight is zero. The difference between 87.0% and 93.7% indicates how much the current weights can gain from complete and correct symptom reports. It does not measure how accurately growers would report symptoms.

@ Table 4.7. Per-class results with no symptoms reported
| Class | CNN precision | CNN recall | CNN F1 | Hybrid precision | Hybrid recall | Hybrid F1 | Images |
| Blister blight | 0.889 | 0.880 | 0.884 | 0.921 | 0.930 | 0.925 | 100 |
| Cercosporella leaf disease | 0.742 | 0.980 | 0.845 | 0.857 | 0.900 | 0.878 | 100 |
| Grey blight | 0.807 | 0.742 | 0.773 | 0.857 | 0.774 | 0.814 | 62 |
| Healthy | 0.915 | 0.860 | 0.887 | 0.915 | 0.860 | 0.887 | 100 |
| Red rust | 0.900 | 0.720 | 0.800 | 0.802 | 0.850 | 0.825 | 100 |
| Macro average | 0.851 | 0.836 | 0.838 | 0.870 | 0.863 | 0.866 | 462 |

! paired-confusion.png|Figure 4.2. Confusion matrices for CNN-only and hybrid diagnosis on the 462 paired images with no symptoms reported. Cells give the image count and the share of the reference class.|6.30

The largest change with no symptoms reported concerned red rust. The CNN classified 19 red rust images as Cercosporella leaf disease, and the hybrid system reduced this to 11, raising red rust recall from 0.720 to 0.850. Blister blight recall rose from 0.880 to 0.930. The gains were partly offset by new errors in the other direction. Cercosporella recall fell from 0.980 to 0.900 because seven Cercosporella images moved to red rust, and grey blight images classified as red rust rose from 7 to 10. Healthy results were unchanged because the Healthy early exit applied. Six blister blight and two grey blight images that the CNN classified as Healthy therefore remained Healthy.

@ Table 4.8. Per-class results of the hybrid system with reference symptoms supplied
| Class | Hybrid precision | Hybrid recall | Hybrid F1 | Change in F1 from CNN | Images |
| Blister blight | 0.935 | 1.000 | 0.966 | +0.082 | 100 |
| Cercosporella leaf disease | 0.942 | 0.980 | 0.961 | +0.116 | 100 |
| Grey blight | 0.963 | 0.839 | 0.897 | +0.123 | 62 |
| Healthy | 1.000 | 0.860 | 0.925 | +0.038 | 100 |
| Red rust | 0.874 | 0.970 | 0.919 | +0.119 | 100 |
| Macro average | 0.943 | 0.930 | 0.934 | +0.096 | 462 |

With reference symptoms, every class improved. Red rust recall rose from 0.720 to 0.970 as red rust images classified as Cercosporella fell from 19 to 3. All 100 blister blight images were classified correctly. All eight diseased images that the CNN had classified as Healthy were scored against the diseases, and seven were assigned their reference class. Healthy recall stayed at 0.860 because the 14 Healthy images that the CNN classified as diseased were given no symptoms and remained diseased predictions. Their precision rose to 1.000 because no diseased image was output as Healthy.

@ Table 4.9. Accuracy by diagnosis level for the hybrid system
| Level | No symptoms: images | No symptoms: accuracy | No symptoms: errors | Reference symptoms: images | Reference symptoms: accuracy | Reference symptoms: errors |
| Confirmed | 17 | 88.2% | 2 | 132 | 98.5% | 2 |
| Possible | 193 | 98.4% | 3 | 180 | 98.3% | 3 |
| Uncertain | 158 | 70.3% | 47 | 64 | 62.5% | 24 |
| Healthy (no fused level) | 94 | 91.5% | 8 | 86 | 100.0% | 0 |
| All images | 462 | 87.0% | 60 | 462 | 93.7% | 29 |

The diagnosis levels separated reliable from unreliable outputs in both conditions. With no symptoms reported, 47 of the 60 hybrid errors (78.3%) were labelled Uncertain, and Possible diagnoses were correct in 98.4% of cases. Only 17 images reached Confirmed. This follows from the weights in Section 3.7: without symptom support, a disease reaches 0.80 only if its CNN probability is at least 0.90 and it receives full environmental and maturity credit. With reference symptoms, 132 images reached Confirmed with 98.5% accuracy, and 24 of the 29 errors (82.8%) were labelled Uncertain.
