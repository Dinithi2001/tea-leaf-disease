from pathlib import Path

work = Path(__file__).resolve().parent
source = work.parent.joinpath("thesis.md").read_text(encoding="utf-8")

def replace(old, new):
    global source
    assert source.count(old) == 1, old
    source = source.replace(old, new)

replace("It explains the highest-ranked disease using the reported and retrieved evidence and displays management guidance with a verification notice when the score is below the confirmation threshold.", "It explains the highest-ranked disease in terms of weather, leaf maturity and reported symptoms. The interface displays management guidance for that candidate and advises users to verify diagnoses below the confirmation threshold before applying chemical treatments.")
replace("The research asks how image classification and agricultural domain knowledge can be combined to support accurate, explainable tea leaf disease diagnosis. It addresses three questions.", "The main research question is how tea leaf diseases can be identified accurately and reliably while providing clear explanations and management guidance. The study addresses three subquestions.")
replace("- Q1. How accurately", "- Q1.1. How accurately")
replace("- Q2. How can", "- Q1.2. How can")
replace("- Q3. How can", "- Q1.3. How can")
replace("The study measures image classification performance and verifies rule execution. The prototype's score categories describe levels of combined evidence for decision support.", "The study measures image classification performance and verifies rule execution. It also demonstrates how the same image can yield a different ranking when the context changes. The prototype's score categories describe levels of combined evidence for decision support.")
replace("reported 92.47% accuracy on the Tea Sickness Dataset under cross-validation.", "reported a mean accuracy of 92.47% over repeated experiments on the Tea Sickness Dataset.")
replace("The reviewed image models focus on visual recognition or lesion localisation.", "The reviewed tea image models focus on visual recognition or lesion localisation. The results reported in those studies address their particular image datasets and evaluation tasks.")
replace("TeaGuard combines image analysis and agricultural knowledge in a Streamlit application. The workflow is summarised in Table 3.1. A diagnosis starts when the user supplies a photograph, capture date, plantation, maturity and any symptoms observed.", "TeaGuard combines image analysis and agricultural knowledge in a Streamlit application. A diagnosis starts when the user supplies a photograph, capture date, plantation, maturity and any symptoms observed. Figure 3.1 shows where the two evidence paths meet. Table 3.1 identifies the outputs of the individual stages.\n\n! architecture.png|Figure 3.1. Image and contextual evidence paths in TeaGuard.|6.05")
replace("The ontology was authored in Protégé and stored as an OWL ontology in RDF/XML.", "The ontology was authored in Protégé using the Web Ontology Language (OWL) and stored in RDF/XML. The Semantic Web Rule Language (SWRL) was used to encode relationships between observations and disease support (Horrocks et al., 2004).")
replace("A diagnosis uses temporary LeafInstance individuals.", "An ontology class represents a kind of entity, such as a leaf-maturity stage. An individual represents a specific member of a class, such as the stored young-leaf fact that the application assigns to the case. A diagnosis uses temporary LeafInstance individuals.")
replace("It calculates the mean humidity and temperature and converts the total sunshine duration to average hours per day. The implementation chooses the archive endpoint when the start of the requested window is more than 90 days before the current date. The calendar month used for seasonal matching is the month of the photograph (Open-Meteo, n.d.).", "It averages the hourly humidity and temperature readings that are present, then converts summed sunshine seconds to hours and divides by 14. The three inputs are rounded to one decimal place before thresholding. The implementation chooses the historical archive endpoint when the start of the requested window is more than 90 days before the current date and uses the forecast endpoint for more recent dates. The weather request uses the Asia/Colombo time zone, and the month for seasonal matching comes from the photograph date (Open-Meteo, n.d.-a, n.d.-b).")
replace("The symptom query returns individual matched symptoms. Temporary leaf individuals are removed after each query, while the RDF/XML file remains unchanged.", "The symptom query returns individual matched symptoms. For example, a leaf case linked to the high-humidity, low-temperature and monsoon-month individuals satisfies the environmental part of the blister blight rule. TeaGuard checks the young-leaf requirement separately. Reporting a translucent spot gives one of the two blister blight symptom matches. Once a query finishes, the application removes the temporary leaf from the in-memory ontology.")
replace("Its value has no empirical calibration as a probability of correct diagnosis.", "The fused scores for the four diseases are calculated independently and need not sum to one. No empirical calibration was performed to map them to probabilities of a correct diagnosis.")
replace("## 3.8 Evaluation design", """## 3.8 Prototype interface
The web application accepts JPG, JPEG and PNG images. The sidebar collects the capture date, plantation location and leaf maturity, with an optional symptom checklist. The results page presents the weather summary and the five CNN probabilities. For diseased predictions, it adds the ranked disease candidates, their individual evidence scores, a plain-language explanation and ordered management steps. If weather retrieval fails, the web application reports the error and stops that run before image inference. The software components are listed in Appendix C.

## 3.9 Evaluation design""")
replace("Report accuracy, corrected and newly introduced errors, incorrect results flagged as Uncertain and accuracy within each diagnosis level. The class-balanced subset should be identified as such in the results. A comparison run that uses shared or assumed weather should be reported as a scenario analysis.", "Report paired accuracy and the number of predictions that change from incorrect to correct or from correct to incorrect. Summarise errors flagged as Uncertain and report the number of cases and proportion correct at each diagnosis level. Report Healthy outputs separately because the early-exit branch assigns them no fused level. State that the 100-image subset is class-balanced. If weather must be supplied from a common or assumed observation, interpret the resulting comparison as a scenario analysis.")
replace("Macro averaging gives equal weight to the five classes. Table 4.1 reports the results from the original held-out evaluation.", "Macro averaging gives equal weight to the five classes. Precision is the fraction of predictions for a class that were correct. Recall is the fraction of reference images of that class that were correctly predicted. F1 is the harmonic mean of precision and recall. Table 4.1 reports the results from the original held-out evaluation.")
replace("All 113 healthy test images were correctly classified.", """@ Table 4.2. CNN confusion matrix on the 516 held-out images
| Reference class | Blister blight | Cercosporella | Grey blight | Healthy | Red rust |
| Blister blight | 105 | 2 | 0 | 7 | 1 |
| Cercosporella leaf disease | 0 | 96 | 4 | 0 | 0 |
| Grey blight | 3 | 7 | 76 | 3 | 3 |
| Healthy | 0 | 0 | 0 | 113 | 0 |
| Red rust | 0 | 10 | 6 | 1 | 79 |

Columns give the predicted class. The diagonal gives the correctly classified counts. The matrix was reconstructed from the thesis draft's reported class metrics and error counts.

All 113 healthy test images were correctly classified.""")
replace("@ Table 4.2. CNN accuracy by capture condition", "@ Table 4.3. CNN accuracy by capture condition")
replace("@ Table 4.3. Deterministic checks on the current ontology implementation", "@ Table 4.4. Deterministic checks on the current ontology implementation")
replace("@ Table 4.4. Scores from two controlled context scenarios using one model output", "@ Table 4.5. Scores from two controlled context scenarios using one model output")
replace("The clinical or agricultural validity of the thresholds and treatment guidance requires field assessment and expert review.", "The agricultural validity of the thresholds and management guidance requires field assessment and expert review.")
replace("The packaged test photograph was processed by the saved MobileNetV2 model.", "The saved MobileNetV2 model was run on the test photograph included with the application (Figure 4.1).")
replace("For the mature-leaf scenario, grey blight received maturity credit", "! test_leaf.jpg|Figure 4.1. Application sample photograph used for the controlled context scenarios.|2.20\n\nFor the mature-leaf scenario, grey blight received maturity credit")
replace("The effect of fusion on diagnostic accuracy remains to be measured using paired test cases with reference labels and independently recorded context.", "A paired evaluation with reference disease labels and independently recorded context is needed to determine whether fusion improves diagnostic accuracy.")
replace("The selected gardens, device and collection period limit the coverage of the test set.", "The selected gardens, device and collection period limit the coverage of the test set. The natural and white-background comparisons also use different sets of images, so the observed differences cannot isolate the effect of changing the background.")
replace("Verification of the current implementation found agreement", "The findings answer the subquestions at three levels. For Q1.1, the test set quantifies image recognition performance in the study sample. For Q1.2, the application translates weather, maturity and symptoms into rule evidence for each disease. For Q1.3, the system presents reasons for its leading candidate, together with an evidence level and management guidance.\n\nVerification of the current implementation found agreement")
replace("% Jearanaiwongkul", "% Horrocks, I., Patel-Schneider, P. F., Boley, H., Tabet, S., Grosof, B., & Dean, M. (2004). SWRL: A Semantic Web Rule Language combining OWL and RuleML. World Wide Web Consortium. https://www.w3.org/submissions/SWRL/\n% Jearanaiwongkul")
replace("% Open-Meteo. (n.d.). Historical weather API. https://open-meteo.com/en/docs/historical-weather-api", "% Open-Meteo. (n.d.-a). Historical weather API. https://open-meteo.com/en/docs/historical-weather-api\n% Open-Meteo. (n.d.-b). Weather forecast API. https://open-meteo.com/en/docs")
replace("(Advisory Circular No. DM4, Serial No. 07/24).", "(Advisory Circular No. DM 4, Serial No. 07/24). https://tri.lk/wp-content/uploads/2026/06/Advisory_Circular_DM4e_2024.pdf")
replace("The four environmental rules require all listed conditions in their encoded bodies. The application checks the weather conditions and maturity in separate queries as described in Section 3.6. Each maturity stage in the table represents one rule. Each listed symptom in Table 3.3 represents one symptom rule.", "Every rule has a LeafInstance atom and observations attached through hasCondition, hasMaturity or hasSymptom. Its head links the leaf with a disease via environmentallySupported, maturitySupported or symptomSupported. Table B.1 lists the complete rule inventory. The application separates the environmental and maturity evidence during evaluation as described in Section 3.6.")
replace("""| Disease | Environmental rule body beyond LeafInstance | Maturity rules | Symptom rules | Total |
| Blister blight | HighHumidity, LowTemperature, MonsoonSeason, YoungLeaf | YoungLeaf | 2 | 4 |
| Cercosporella leaf disease | HeavyMist | MatureLeaf | 3 | 5 |
| Grey blight | HighHumidity, PlantStress | MatureLeaf | 3 | 5 |
| Red rust | BrightSunshine, HighTemperature, YoungLeaf | YoungLeaf and MatureLeaf as two rules | 4 | 7 |
| Total | 4 environmental rules | 5 maturity rules | 12 | 21 |""", """| No. | Evidence | Required observations | Disease supported |
| 1 | Environment | HighHumidity, LowTemperature, MonsoonSeason, YoungLeaf | Blister blight |
| 2 | Environment | HeavyMist | Cercosporella |
| 3 | Environment | HighHumidity, PlantStress | Grey blight |
| 4 | Environment | BrightSunshine, HighTemperature, YoungLeaf | Red rust |
| 5 | Maturity | YoungLeaf | Blister blight |
| 6 | Maturity | MatureLeaf | Cercosporella |
| 7 | Maturity | MatureLeaf | Grey blight |
| 8 | Maturity | YoungLeaf | Red rust |
| 9 | Maturity | MatureLeaf | Red rust |
| 10 | Symptom | TranslucentSpot | Blister blight |
| 11 | Symptom | WhitePowderyProtrusion | Blister blight |
| 12 | Symptom | SmallGreySpotBlackMargin | Cercosporella |
| 13 | Symptom | DiffuseSpotSpread | Cercosporella |
| 14 | Symptom | Defoliation | Cercosporella |
| 15 | Symptom | ConcentricRingPatch | Grey blight |
| 16 | Symptom | GreySilveredCenter | Grey blight |
| 17 | Symptom | BlackFruitingBodyDots | Grey blight |
| 18 | Symptom | RustySpot | Red rust |
| 19 | Symptom | ReddishHairySpot | Red rust |
| 20 | Symptom | StemDieback | Red rust |
| 21 | Symptom | YellowPatchVariegation | Red rust |""")
replace("The Handbook on Tea provides the underlying management guidance described in the original study materials (TRI, 2019).", "The Handbook on Tea provides management guidance used when building the ontology (TRI, 2019). The application can be started with the command streamlit run app.py after the packages in requirements.txt are installed. The weather service requires an internet connection.")
source = source.replace("288 x 288", "288 × 288").replace("7 humidity values x 6 temperatures x 5 sunshine values x 12 months", "7 humidity values × 6 temperatures × 5 sunshine values × 12 months").replace("condition flags x three", "condition flags × three")
work.joinpath("final-thesis.md").write_text(source, encoding="utf-8")
