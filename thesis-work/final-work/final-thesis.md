# Abstract
Tea leaf diseases can affect leaf quality and yield, and visually similar symptoms can make diagnosis difficult from a photograph. This study developed TeaGuard, a decision-support prototype for four tea leaf diseases in Hedigalla, Sri Lanka. A MobileNetV2 classifier was trained on 3,390 smartphone images of blister blight, red rust, grey blight, Cercosporella leaf disease and healthy leaves. An OWL ontology with 21 Semantic Web Rule Language (SWRL) rules represents associations between diseases, weather, leaf maturity and visible symptoms. The prototype checks these associations with SPARQL and combines the resulting evidence with the classifier probabilities to rank the four diseases. It explains the highest-ranked disease in terms of weather, leaf maturity and reported symptoms. The interface displays management guidance for that candidate and advises users to verify diagnoses below the confirmation threshold before applying chemical treatments.

The classifier correctly classified 469 of 516 held-out images, giving 90.89% accuracy and a macro-F1 score of 0.905. Accuracy was 91.1% for field images and 90.5% for images photographed against a white background. A separate verification of the current ontology implementation found agreement with expected outputs across 7,388 deterministic cases and checks. Two controlled runs with one model output illustrated how different contextual inputs could retain or change the highest-ranked disease. A paired evaluation with reference disease labels and independently recorded context is needed to determine whether fusion improves diagnostic accuracy.

Keywords. Tea leaf disease, MobileNetV2, ontology, SWRL, SPARQL, neuro-symbolic decision support.

# 1. Introduction
## 1.1 Background
Tea (Camellia sinensis) is an important agricultural crop in Sri Lanka. Managing leaf diseases requires recognising symptoms early enough to make appropriate field decisions. Symptoms can vary with disease stage, and different diseases may produce visually similar spots or lesions. The Handbook on Tea documents disease characteristics and management practices relevant to Sri Lanka (Tea Research Institute of Sri Lanka [TRI], 2019).

Deep learning offers a way to classify tea leaf images consistently after training on labelled examples. Prior work has investigated CNN classifiers and object detectors for this task (Datta & Gupta, 2023; Heng et al., 2024; Xue et al., 2023). A photograph provides evidence about leaf appearance. Other observations, including recent weather, leaf maturity and the symptoms a grower reports, can help assess the plausibility of a candidate disease. These observations can be represented as explicit rules and used to explain individual diagnoses.

## 1.2 Problem definition and objectives
The main research question is how tea leaf diseases can be identified accurately and reliably while providing clear explanations and management guidance. The study addresses three subquestions.

- Q1.1. How accurately can an image classifier distinguish the four selected diseases and healthy leaves on held-out photographs from the study area?
- Q1.2. How can agricultural knowledge about weather, leaf maturity and symptoms be represented and checked against observations for an individual leaf?
- Q1.3. How can the image and rule evidence be combined and presented with explanations and management guidance?

The objectives were to build and document a labelled image dataset, train and evaluate a deep learning classifier, construct an ontology of disease knowledge, and integrate both components into a web application. A further evaluation objective is to measure whether the combined ranking improves predictions on labelled cases with suitable contextual observations.

## 1.3 Scope and contribution
The image dataset covers blister blight, red rust, grey blight, Cercosporella leaf disease and healthy leaves from four tea gardens in Hedigalla, Kalutara District. TeaGuard accepts a leaf photograph, its date, a plantation location, leaf maturity and optional reported symptoms. The weather interface offers six configured locations. The CNN evaluation represents images from Hedigalla. Geographic transfer to the other locations requires external testing.

TeaGuard uses the ontology to rank candidates, explain the leading result and retrieve ordered management guidance. The study evaluates the classifier, verifies software rule execution and demonstrates how context can change the ranking.

# 2. Related Research
## 2.1 Image-based tea disease classification and detection
Datta and Gupta (2023) used a deep CNN to distinguish tea leaf categories and reported 96.56% classification accuracy. Heng et al. (2024) combined hybrid pooling with a weighted random forest and reported a mean accuracy of 92.47% over repeated experiments on the Tea Sickness Dataset. These studies show that visible disease patterns can be learned from images. Their class sets, dataset composition and test procedures differ from those of the present study, so their reported percentages cannot establish a performance ranking across studies.

Object detection studies address a related task by locating affected regions. For example, YOLO-Tea extends YOLOv5 for tea disease and pest detection (Xue et al., 2023). TDS-YOLO investigates fine-grained segmentation of tea disease regions (Xie et al., 2026). Detection and segmentation metrics describe spatial agreement as well as recognition. This thesis evaluates whole-image classification, with one reference class per image.

## 2.2 Explanation and ontology-based diagnosis
Visual explanation methods can highlight the image regions that contribute to a model output. Raval and Chaki (2024) applied an explainability method to an ensemble for leaf disease detection. TeaGuard addresses a complementary question by identifying which reported symptoms, maturity stages and weather conditions agree with a disease rule. Its explanation describes the contextual evidence entering the ranking.

An ontology represents concepts and relationships in a form that applications can query. RiceMan uses separate ontologies for rice disease identification and treatment recommendations (Jearanaiwongkul et al., 2021). Alharbi et al. (2024) used an ontology and evidence-based explanations in a decision-support system for date palm. These studies illustrate how explicit knowledge can connect observations to disease and management information.

## 2.3 Neuro-symbolic approaches
Neuro-symbolic systems can incorporate domain concepts at different stages. Ghannam et al. (2026) used ontology-derived concepts to guide training in a date palm disease system. Singh et al. (2026) examined rule-aware explanations for rice disease classification. TeaGuard uses decision-level fusion, in which the image classifier and the rule checks each produce evidence before ranking. This architecture keeps the individual contributions visible and allows the same image probabilities to be evaluated under different context.

## 2.4 Weather as contextual evidence
De Weille (1960) documented the role of sunshine, humidity and temperature in blister blight and described a delay between infection and visible symptoms. Weather records can therefore provide information about conditions compatible with disease development. The conditions at the leaf surface and the timing of infection can differ from the averages retrieved for a location. For this reason, TeaGuard treats weather match as supporting evidence and retains a score when weather support is incomplete. The numeric thresholds are prototype knowledge rules that require local calibration and field validation.

## 2.5 Research gap
The reviewed tea image models focus on visual recognition or lesion localisation. The results reported in those studies address their particular image datasets and evaluation tasks. The reviewed agricultural ontologies make domain reasoning explicit, and the neuro-symbolic studies demonstrate ways to combine learned and structured information in other crops. This study investigates how an image classifier can use weather, leaf maturity and user-reported symptoms during diagnosis of four tea diseases in Sri Lanka. It evaluates the classifier and the software rule checks separately, and defines a paired design for measuring the effect of adding the knowledge layer.

# 3. Methodology
## 3.1 System architecture
TeaGuard combines image analysis and agricultural knowledge in a Streamlit application. A diagnosis starts when the user supplies a photograph, capture date, plantation, maturity and any symptoms observed. Figure 3.1 shows where the two evidence paths meet. Table 3.1 identifies the outputs of the individual stages.

! architecture.png|Figure 3.1. Image and contextual evidence paths in TeaGuard.|6.05

@ Table 3.1. From user inputs to diagnostic output
| Stage | Input | Output |
| Weather retrieval | Site coordinates and capture date | Prior 14-day humidity, temperature and sunshine summaries |
| Image classification | Uploaded RGB photo | Five MobileNetV2 class probabilities |
| Healthy decision | Five probabilities | Healthy output if its probability strictly exceeds every disease probability |
| Context evaluation | Weather, capture month, maturity and symptoms | Three rule-based evidence scores per disease |
| Evidence fusion | CNN probabilities and rule scores | Ranked diseases and a diagnostic level |
| Explanation and guidance | Highest-ranked disease and its evidence | Matched and unmet conditions, reported symptoms and ordered guidance |

## 3.2 Dataset
### 3.2.1 Image collection and labelling
The author collected the images with a Redmi A5 smartphone in four tea gardens in Hedigalla between 21 June and 15 September 2026. Field images show leaves on the plant under natural light. White-background images show detached leaves and provide clearer examples of visible symptoms. Labelling was informed by a local tea research assistant, a tea specialist, and consultation with the Tea Research Institute of Sri Lanka. The Handbook on Tea and public datasets were used as visual references. The training, validation and test sets contain locally collected images.

@ Table 3.2. Cleaned dataset by class and capture condition
| Class | Field | White background | Total |
| Blister blight | 559 | 192 | 751 |
| Cercosporella leaf disease | 354 | 300 | 654 |
| Grey blight | 270 | 333 | 603 |
| Healthy | 530 | 212 | 742 |
| Red rust | 440 | 200 | 640 |
| Total | 2,153 | 1,237 | 3,390 |

### 3.2.2 Cleaning and splitting
The raw collection contained 3,503 images. The cleaning process applied EXIF orientation, converted images to RGB and reduced the longest side to at most 640 pixels. Exact duplicates were identified with an MD5 hash of the processed pixels. Removing 113 duplicate images from the Healthy class left 3,390 images. The draft's collection records report no corrupted files or cross-label exact duplicates.

The data were split into 2,370 training, 504 validation and 516 test images. The split was stratified by class and capture condition and used seed 42. Near-duplicate and burst photographs were grouped using a difference hash with Hamming distance at most 6 and a 60-second capture-time window. The reported procedure produced 854 groups, with a maximum of 12 images in a group, and kept each group in one partition. Garden and individual-leaf identifiers were unavailable. Images of the same physical leaf may therefore occur in different partitions even when the detected groups remain separate.

### 3.2.3 Image preparation and augmentation
The training pipeline used 288 × 288 RGB image inputs. The training records describe aspect-ratio-preserving centre crops. The deployed loader resizes the uploaded image directly to the model input dimensions using Keras. This difference can change the apparent shape or relative size of symptoms in non-square images. The model receives pixel values in the range 0–255 and includes the rescaling used by its pretrained backbone.

Training augmentation included random flips, rotation, zoom, translation, contrast and brightness adjustments, Gaussian noise and replacement of white backgrounds with textured alternatives. Background replacement was applied with probability 0.5 to eligible images to reduce reliance on backdrop cues. Validation and test images were held apart from training augmentation.

## 3.3 CNN model and training
MobileNetV2 uses depthwise convolutions and inverted residual blocks in a compact architecture (Sandler et al., 2018). It was initialised with ImageNet weights. The classification head used global average pooling, dropout at 0.30, a 128-unit ReLU layer, dropout at 0.20, and a five-unit softmax output layer. Training first froze the backbone for up to 25 epochs and then fine-tuned its last 100 layers for up to 15 epochs. Further settings appear in Appendix A.

The saved class order is read during inference and translated to the disease identifiers used in the ontology. When the Healthy probability strictly exceeds all four disease probabilities, the system returns a healthy result and bypasses contextual scoring. The website fetches weather before running the CNN because the weather summary also appears on the Healthy results screen.

## 3.4 Ontology development
The ontology was authored in Protégé using the Web Ontology Language (OWL) and stored in RDF/XML. The Semantic Web Rule Language (SWRL) was used to encode relationships between observations and disease support (Horrocks et al., 2004). Development was guided by competency questions about which conditions, stages and symptoms support each disease and which management steps should be displayed. Sources include chapter 14 of the Handbook on Tea, literature on tea disease management and consultation with tea specialists (De Weille, 1960; Pandey et al., 2021, 2024; TRI, 2019, 2024). The current ontology contains 37 classes, 50 individuals and 21 SWRL rules as enumerated by Owlready2.

An ontology class represents a kind of entity, such as a leaf-maturity stage. An individual represents a specific member of a class, such as the stored young-leaf fact that the application assigns to the case. A diagnosis uses temporary LeafInstance individuals. The properties hasCondition, hasMaturity and hasSymptom link them to instances of environmental conditions, stages and symptoms. Rule heads use environmentallySupported, maturitySupported and symptomSupported to associate evidence with disease individuals. The hasTreatment relation links each disease to guidance records ordered by stepOrder.

@ Table 3.3. Evidence checked by the application's SPARQL queries
| Disease | Environmental conditions | Eligible maturity | Symptoms |
| Blister blight | High humidity, low temperature, monsoon month | Young | Translucent spot, white powdery protrusion |
| Cercosporella leaf disease | Heavy mist | Mature | Small grey spots with black margins, diffuse spot spread, defoliation |
| Grey blight | High humidity, plant stress | Mature | Concentric ring patch, grey centre, black fruiting-body dots |
| Red rust | Bright sunshine, high temperature | Young or mature | Rusty spot, reddish hairy spot, stem dieback, yellow patch variegation |

## 3.5 Contextual weather and thresholding
The photo date determines a 14-day window that ends one day before capture. The application queries Open-Meteo for hourly relative humidity, air temperature and sunshine duration at fixed coordinates for Hedigalla, Nuwara Eliya, Kandy, Ratnapura, Badulla or Galle. It averages the hourly humidity and temperature readings that are present, then converts summed sunshine seconds to hours and divides by 14. The three inputs are rounded to one decimal place before thresholding. The implementation chooses the historical archive endpoint when the start of the requested window is more than 90 days before the current date and uses the forecast endpoint for more recent dates. The weather request uses the Asia/Colombo time zone, and the month for seasonal matching comes from the photograph date (Open-Meteo, n.d.-a, n.d.-b).

@ Table 3.4. Threshold definitions read from the ontology
| Condition | Activation criterion |
| High humidity | Mean relative humidity ≥ 80% |
| Heavy mist | Mean relative humidity ≥ 95%, used as a proxy |
| Low temperature | Mean temperature < 25 °C |
| High temperature | Mean temperature ≥ 25 °C |
| Bright sunshine | Mean sunshine duration ≥ 6 hours per day |
| Monsoon season | May–July or September–December |
| Prolonged leaf wetness | ≥ 8 hours in ontology. Weather input unavailable |
| Plant stress | No operational threshold or user input in the prototype |

## 3.6 Rule evaluation using SPARQL
Eleven SPARQL queries read rule requirements and supporting metadata, test case facts and retrieve guidance. The evaluation queries traverse the RDF list of SWRL body atoms. For the environmental and maturity checks, nested FILTER NOT EXISTS expressions look for any required class whose corresponding fact is missing. A disease is returned when at least one relevant rule has all of its requirements in that evidence category satisfied (Harris & Seaborne, 2013).

The application checks each evidence category separately. The original environmental SWRL rules for blister blight and red rust include a YoungLeaf atom. The environmental SPARQL query projects those rules onto their environmental atoms. Leaf maturity is evaluated through its own query, so the application can award environmental support independently of maturity. The symptom query returns individual matched symptoms. For example, a leaf case linked to the high-humidity, low-temperature and monsoon-month individuals satisfies the environmental part of the blister blight rule. TeaGuard checks the young-leaf requirement separately. Reporting a translucent spot gives one of the two blister blight symptom matches. Once a query finishes, the application removes the temporary leaf from the in-memory ontology.

## 3.7 Evidence fusion and diagnostic levels
For disease d, the classifier contributes its probability P(d). The environmental score E(d) equals the fraction of required environmental conditions met. A complete match gives 1. The symptom score S(d) is the number of matching symptoms divided by the number stored for that disease. The maturity score M(d) is 1 when any maturity rule for the disease fires and 0 otherwise. Symptoms left unchecked contribute zero support and may have been unobserved or unreported.

= F(d) = 0.50 P(d) + 0.20 E(d) + 0.15 S(d) + 0.15 M(d)

The system ranks the four diseases by F(d). The weights and category boundaries were set by design judgment. The fused score is a weighted measure of evidence. The fused scores for the four diseases are calculated independently and need not sum to one. No empirical calibration was performed to map them to probabilities of a correct diagnosis.

@ Table 3.5. Diagnostic level for the highest-ranked disease
| Level | Fused score | Interpretation in TeaGuard |
| Confirmed | ≥ 0.80 | Highest evidence category. Shows ordered management guidance |
| Possible | ≥ 0.60 and < 0.80 | Shows evidence shortfall and guidance with a verification notice |
| Uncertain | < 0.60 | Recommends professional inspection and shows guidance with a verification notice |

The explanation identifies weather conditions met or unmet, compares the chosen maturity with the disease's rules, and lists matched and unreported symptoms. When available, an incubation note helps interpret a weather mismatch. The current ontology records 8–10 days to the first visible blister blight symptom and 18–21 days to a mature sporulating blister. Guidance below the Confirmed level is accompanied by an instruction to verify the diagnosis before using chemical treatments. Confirmed is the software's label for an evidence threshold.

## 3.8 Prototype interface
The web application accepts JPG, JPEG and PNG images. The sidebar collects the capture date, plantation location and leaf maturity, with an optional symptom checklist. The results page presents the weather summary and the five CNN probabilities. For diseased predictions, it adds the ranked disease candidates, their individual evidence scores, a plain-language explanation and ordered management steps. If weather retrieval fails, the web application reports the error and stops that run before image inference. The software components are listed in Appendix C.

## 3.9 Evaluation design
The image evaluation used the 516 held-out images and reported accuracy, per-class precision, recall, F1-score and macro averages. Accuracy was also computed for natural and white backgrounds. The rule evaluation used expected outputs derived independently from the documented rule requirements. It checked weather boundaries and month membership, environmental and maturity support, symptom associations, metadata queries and temporary leaf cleanup.

The proposed evaluation of fusion requires paired comparisons on the same labelled images. A feasible first experiment would sample 20 images per class from the held-out test set. Capture dates and garden locations should be recovered from records if reliable. Another assessor should record maturity and symptoms without seeing the reference or predicted class. Each CNN-only prediction should be compared with the hybrid top class and level. Report paired accuracy and the number of predictions that change from incorrect to correct or from correct to incorrect. Summarise errors flagged as Uncertain and report the number of cases and proportion correct at each diagnosis level. Report Healthy outputs separately because the early-exit branch assigns them no fused level. State that the 100-image subset is class-balanced. If weather must be supplied from a common or assumed observation, interpret the resulting comparison as a scenario analysis.

# 4. Results
## 4.1 Held-out image classification
The MobileNetV2 classifier correctly predicted 469 of 516 test images, yielding 90.89% accuracy. Macro precision, recall and F1 were 0.911, 0.904 and 0.905, respectively. Macro averaging gives equal weight to the five classes. Precision is the fraction of predictions for a class that were correct. Recall is the fraction of reference images of that class that were correctly predicted. F1 is the harmonic mean of precision and recall. Table 4.1 reports the results from the original held-out evaluation.

@ Table 4.1. Per-class CNN results on the held-out test set
| Class | Precision | Recall | F1-score | Test images |
| Blister blight | 0.972 | 0.913 | 0.942 | 115 |
| Cercosporella leaf disease | 0.835 | 0.960 | 0.893 | 100 |
| Grey blight | 0.884 | 0.826 | 0.854 | 92 |
| Healthy | 0.911 | 1.000 | 0.954 | 113 |
| Red rust | 0.952 | 0.823 | 0.883 | 96 |
| Macro average | 0.911 | 0.904 | 0.905 | 516 |

Healthy leaves and blister blight had the highest F1-scores. Grey blight had the lowest F1-score (0.854), and red rust had the lowest recall (0.823). Ten red rust, seven grey blight and two blister blight images were classified as Cercosporella leaf disease. Six red rust images were classified as grey blight. These errors identify disease pairs that could be prioritised in the paired evaluation.

@ Table 4.2. CNN confusion matrix on the 516 held-out images
| Reference class | Blister blight | Cercosporella | Grey blight | Healthy | Red rust |
| Blister blight | 105 | 2 | 0 | 7 | 1 |
| Cercosporella leaf disease | 0 | 96 | 4 | 0 | 0 |
| Grey blight | 3 | 7 | 76 | 3 | 3 |
| Healthy | 0 | 0 | 0 | 113 | 0 |
| Red rust | 0 | 10 | 6 | 1 | 79 |

Columns give the predicted class. The diagonal gives the correctly classified counts. The matrix was reconstructed from the thesis draft's reported class metrics and error counts.

All 113 healthy test images were correctly classified. Eleven of the 403 diseased images, or 2.7%, were predicted as Healthy: seven blister blight, three grey blight and one red rust. Contextual scoring is bypassed for these cases under the current design.

@ Table 4.3. CNN accuracy by capture condition
| Class | Field correct / total | Field accuracy | White correct / total | White accuracy |
| Blister blight | 77 / 85 | 90.6% | 28 / 30 | 93.3% |
| Cercosporella leaf disease | 52 / 55 | 94.5% | 44 / 45 | 97.8% |
| Grey blight | 32 / 41 | 78.0% | 44 / 51 | 86.3% |
| Healthy | 80 / 80 | 100.0% | 33 / 33 | 100.0% |
| Red rust | 57 / 66 | 86.4% | 22 / 30 | 73.3% |
| Overall | 298 / 327 | 91.1% | 171 / 189 | 90.5% |

Overall accuracy differed by 0.6 percentage points between capture conditions. Grey blight performed better on white backgrounds in this sample, whereas red rust performed better on field images. The class-by-background groups were small, and capture condition was associated with differences such as attached versus detached leaves.

## 4.2 Verification of the current ontology implementation
The current RDF/XML ontology and SPARQL module were checked against expected values defined separately from the query outputs. All 7,388 cases and checks agreed with the expected results. This verification evaluated the transformation of inputs into evidence and the query implementation.

@ Table 4.4. Deterministic checks on the current ontology implementation
| Test group | Coverage | Cases or checks |
| Weather thresholds and season | 7 humidity values × 6 temperatures × 5 sunshine values × 12 months | 2,520 |
| Environmental and maturity inference | All subsets of eight condition flags × three maturity states, including no stage, with temporary leaf cleanup checked | 768 |
| Symptom matches | All subsets of the 12 symptom classes | 4,096 |
| Metadata retrieval | Environmental requirements, maturity requirements, disease symptoms and treatment-step counts by class | 4 |
| Total | No mismatches observed | 7,388 |

The environmental and maturity checks supplied graph facts directly, including flags such as plant stress that cannot be obtained from the current weather inputs. This tests how the queries behave when those facts are asserted. The weather checks tested only the measured inputs and calendar month. Agreement in these tests establishes software behaviour under the specified rules. The agricultural validity of the thresholds and management guidance requires field assessment and expert review.

## 4.3 Controlled demonstration of evidence fusion
The saved MobileNetV2 model was run on the test photograph included with the application (Figure 4.1). The highest CNN probability was grey blight (52.73%), followed by red rust (30.24%), Healthy (7.74%), blister blight (4.68%) and Cercosporella leaf disease (4.60%). The same image probabilities were used for two controlled runs of the application scoring functions. Both used example December weather of 88% humidity, 21 °C and 3 hours of sunshine per day.

@ Table 4.5. Scores from two controlled context scenarios using one model output
| Disease | CNN probability | Mature leaf, no symptoms | Young leaf, both blister blight symptoms |
| Blister blight | 4.68% | 22.34% | 52.34% |
| Cercosporella leaf disease | 4.60% | 17.30% | 2.30% |
| Grey blight | 52.73% | 51.37% | 36.37% |
| Red rust | 30.24% | 30.12% | 30.12% |
| Leading result | Grey blight | Grey blight, Uncertain | Blister blight, Uncertain |

! test_leaf.jpg|Figure 4.1. Application sample photograph used for the controlled context scenarios.|2.20

For the mature-leaf scenario, grey blight received maturity credit and half the environmental credit because high humidity met one of its two environmental requirements. In the young-leaf scenario, full environmental, symptom and maturity credit lifted blister blight to first place. Both leading scores fell below 0.60. The context values were deliberately assigned to demonstrate the scoring logic. They were not recorded from the photographed leaf, and the supplied example had no independently verified reference label in the project files.

## 4.4 Status of the paired accuracy comparison
The supplied materials contain the CNN's held-out evaluation and evidence of software operation. A comparison of CNN-only and hybrid accuracy requires paired cases with a reference diagnosis and recorded context. That comparison remains pending. The two controlled runs in Section 4.3 show that the rule layer can change a ranking and that a switched ranking can remain Uncertain. They cannot establish how often a switched result corrects an image error.

# 5. Discussion
## 5.1 Performance of the image classifier
The CNN achieved 90.89% accuracy within the study dataset. Similar overall performance for field and white-background images suggests that the model can distinguish the selected classes under both capture conditions in this sample. Per-class results are more informative for the conditions that produced errors. Grey blight was the weakest class by F1-score, and red rust had the lowest recall. The concentration of false Cercosporella predictions among other visually diseased leaves makes these cases useful for investigating whether contextual evidence resolves ambiguous images.

The selected gardens, device and collection period limit the coverage of the test set. The natural and white-background comparisons also use different sets of images, so the observed differences cannot isolate the effect of changing the background. Grouping near-duplicate images helps reduce leakage from repeated photographs. A garden-held-out evaluation with individual leaf identifiers would provide stronger evidence of generalisation. Differences in tasks, class definitions and test partitions also limit comparison with published classification, detection and segmentation results.

## 5.2 Behaviour of the knowledge layer
The rule layer makes it possible to inspect the evidence contributions that led to a ranking. The implementation checks agreed with documented expectations, including at numeric threshold boundaries and across all symptom subsets. These checks apply to the encoded rule semantics. Agricultural validity depends on the accuracy of source knowledge, the local relevance of the thresholds and the quality of user observations.

Grey blight's environmental rule illustrates how the choice of available inputs affects the score. The prototype has no measured plant-stress input. If high humidity is present, grey blight receives one-half of the environmental component, or 0.10 of the total score. It can still reach Confirmed with a CNN probability of at least 0.80 and full symptom and maturity support. Red rust receives maturity credit for either available stage, so the maturity component provides no discrimination between these stages for red rust.

With the current weights, a disease outside the CNN's top position has a CNN probability of at most 0.50. Its combined score can therefore reach at most 0.75, even with full contextual support. Any outright change from the CNN's leading diseased class will receive a Possible or Uncertain label under the current cut-offs. This property describes how the score behaves when image and contextual evidence favour different classes.

## 5.3 Limitations and practical implications
Weather values are summaries for fixed coordinates. They approximate recent plantation conditions and can smooth over brief events that may be relevant to infection. Visible symptoms may develop after the chosen 14-day interval. Heavy mist is represented by a humidity proxy, and plant stress and leaf wetness are unavailable from the current app inputs. Capture-date and site errors can also affect the context obtained by the application.

User-selected symptoms may reflect incomplete observations or differences in interpretation. Leaving a symptom unchecked contributes no support, whether the symptom is truly absent or simply unreported. The current software explains the leading candidate. Displaying the rule evidence for a close second candidate could help users understand ambiguous cases.

When the CNN classifies a leaf as Healthy, the prototype bypasses disease scoring. The 11 diseased images classified as Healthy in the held-out evaluation illustrate this constraint. A version that prompts for additional inspection in suspicious Healthy cases would need a new evaluation to quantify gains and false alarms.

The diagnosis levels are set by fixed weights and cut-offs. Their calibration and the usefulness of the explanations have not been evaluated with growers or tea research officers. Because guidance appears for all disease levels, the verification notice is an important part of how the interface communicates uncertainty. Disease-specific chemical guidance and its applicability should be reviewed by the Tea Research Institute or a qualified field officer before deployment.

# 6. Conclusion and Future Work
## 6.1 Conclusion
This study developed TeaGuard, a system that combines a MobileNetV2 image classifier with an OWL ontology for four tea leaf diseases in Hedigalla. The CNN correctly classified 469 of 516 held-out images, with 90.89% accuracy and a macro-F1 score of 0.905. The knowledge layer uses SPARQL to derive environmental, symptom and maturity evidence. It combines the evidence with the CNN probabilities and provides a ranked diagnosis, an explanation for the highest-ranked disease and management guidance.

The findings answer the subquestions at three levels. For Q1.1, the test set quantifies image recognition performance in the study sample. For Q1.2, the application translates weather, maturity and symptoms into rule evidence for each disease. For Q1.3, the system presents reasons for its leading candidate, together with an evidence level and management guidance.

Verification of the current implementation found agreement with expected outcomes in 7,388 cases and checks. The controlled scenarios showed how the same CNN output produced different diagnostic rankings when maturity and symptoms changed. The impact of that change on diagnostic accuracy remains an empirical question for a paired evaluation with labelled cases and reliable contextual records.

## 6.2 Future work
- Complete the paired evaluation and measure corrected errors, newly introduced errors, uncertainty flags and accuracy by diagnosis level. Review discordant cases with a tea disease specialist.
- Collect a separate field test set with garden and leaf identifiers, multiple devices and seasons, and broader coverage of Sri Lankan tea-growing areas.
- Record capture dates, observed symptoms, maturity and field conditions during collection. Evaluate alternative weather windows, including disease-specific windows where the evidence supports them.
- Compare training and deployment preprocessing on the same images. Investigate whether resizing alters small lesion patterns or changes model performance under deployment conditions.
- Compare fusion weights and cut-offs using a validation cohort, then evaluate a fixed configuration on held-out cases. Examine a symptom-aware review path for uncertain Healthy predictions.
- Assess the clarity of explanations and appropriateness of management guidance with growers and tea research officers. Evaluate Sinhala and Tamil interfaces.

# References
% Alharbi, A. F., Aslam, M. A., Asiry, K. A., Aljohani, N. R., & Glikman, Y. (2024). An ontology-based agriculture decision-support system with an evidence-based explanation model. Smart Agricultural Technology, 9, 100659. https://doi.org/10.1016/j.atech.2024.100659
% Datta, S., & Gupta, N. (2023). A novel approach for the detection of tea leaf disease using deep neural network. Procedia Computer Science, 218, 2273–2286. https://doi.org/10.1016/j.procs.2023.01.203
% De Weille, G. A. (1960). Blister blight (Exobasidium vexans) in tea and its relationship with environmental conditions. Netherlands Journal of Agricultural Science, 8(3), 183–210. https://doi.org/10.18174/njas.v8i3.17647
% Ghannam, N. E., Mancy, H., Fathy, A. M., & Mahareek, E. A. (2026). Ontology-enhanced deep learning for early detection of date palm diseases in smart farming systems. AgriEngineering, 8(1), 29. https://doi.org/10.3390/agriengineering8010029
% Harris, S., & Seaborne, A. (Eds.). (2013). SPARQL 1.1 Query Language. World Wide Web Consortium. https://www.w3.org/TR/sparql11-query/
% Heng, Q., Yu, S., & Zhang, Y. (2024). A new AI-based approach for automatic identification of tea leaf disease using deep neural network based on hybrid pooling. Heliyon, 10, e26465. https://doi.org/10.1016/j.heliyon.2024.e26465
% Horrocks, I., Patel-Schneider, P. F., Boley, H., Tabet, S., Grosof, B., & Dean, M. (2004). SWRL: A Semantic Web Rule Language combining OWL and RuleML. World Wide Web Consortium. https://www.w3.org/submissions/SWRL/
% Jearanaiwongkul, W., Anutariya, C., Racharak, T., & Andres, F. (2021). An ontology-based expert system for rice disease identification and control recommendation. Applied Sciences, 11(21), 10450. https://doi.org/10.3390/app112110450
% Open-Meteo. (n.d.-a). Historical weather API. https://open-meteo.com/en/docs/historical-weather-api
% Open-Meteo. (n.d.-b). Weather forecast API. https://open-meteo.com/en/docs
% Pandey, A. K., Hubbali, M., & Babu, A. (2024). Diseases of tea (Camellia sinensis) and their integrated management. In A. Bahadur & P. Dutta (Eds.), Diseases of commercial crops and their integrated management (Chapter 1). CRC Press. https://doi.org/10.4324/9781032627908
% Pandey, A. K., Sinniah, G. D., Babu, A., & Tanti, A. (2021). How the global tea industry copes with fungal diseases: Challenges and opportunities. Plant Disease, 105(7), 1868–1879. https://doi.org/10.1094/PDIS-09-20-1945-FE
% Raval, H., & Chaki, J. (2024). Ensemble transfer learning meets explainable AI: A deep learning approach for leaf disease detection. Ecological Informatics, 84, 102925. https://doi.org/10.1016/j.ecoinf.2024.102925
% Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, 4510–4520. https://doi.org/10.1109/CVPR.2018.00474
% Singh, C., Singh, A., & Dhelim, S. (2026). Neuro-symbolic AI for rice disease diagnosis with calibrated attention and rule-aware explanations. Information Processing in Agriculture. https://doi.org/10.1016/j.inpa.2026.02.006
% Tea Research Institute of Sri Lanka. (2019). Handbook on tea (Reprint), chapter 14.
% Tea Research Institute of Sri Lanka. (2024). Protection of tea from red rust disease in the low country (Advisory Circular No. DM 4, Serial No. 07/24). https://tri.lk/wp-content/uploads/2026/06/Advisory_Circular_DM4e_2024.pdf
% Xie, Q., Wang, T., Zu, W., Jusoh, Y. Y., & Jia, L. (2026). TDS-YOLO: A lightweight detection model for fine-grained segmentation of tea leaf diseases. Frontiers in Plant Science, 17, 1769143. https://doi.org/10.3389/fpls.2026.1769143
% Xue, Z., Xu, R., Bai, D., & Lin, H. (2023). YOLO-Tea: A tea disease detection model improved by YOLOv5. Forests, 14(2), 415. https://doi.org/10.3390/f14020415

# Appendices
## Appendix A. Model training configuration
@ Table A.1. Training settings
| Setting | Value |
| Backbone | MobileNetV2 with ImageNet weights |
| Input | 288 × 288 RGB, with scaling to −1 to 1 inside the saved model |
| Stage 1 | Frozen backbone, Adam, learning rate 0.001, up to 25 epochs |
| Stage 2 | Last 100 backbone layers fine-tuned, Adam, learning rate 0.00003, up to 15 epochs |
| Batch size | 16 |
| Loss and imbalance | Categorical cross-entropy with label smoothing of 0.1 and automatic class weights |
| Augmentation | Flips, rotation ±180°, zoom −25% to +10%, translation ±10%, contrast and brightness ±20%, Gaussian noise with σ = 4, white-background replacement probability 0.5 |
| Early stopping | Validation loss, patience 5, best weights restored |
| Random seed | 42 |
| Split | 2,370 training, 504 validation and 516 test images |

## Appendix B. SWRL rule inventory
Every rule has a LeafInstance atom and observations attached through hasCondition, hasMaturity or hasSymptom. Its head links the leaf with a disease via environmentallySupported, maturitySupported or symptomSupported. Table B.1 lists the complete rule inventory. The application separates the environmental and maturity evidence during evaluation as described in Section 3.6.

@ Table B.1. Rule inventory by disease and evidence type
| No. | Evidence | Required observations | Disease supported |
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
| 21 | Symptom | YellowPatchVariegation | Red rust |

## Appendix C. Implementation and guidance inventory
@ Table C.1. Main project components
| File | Responsibility |
| app.py | User inputs, weather summary, results, explanations and guidance |
| integration.py | Model inference, name mapping, rule evidence, fusion and diagnosis level |
| weather.py and locations.py | Weather retrieval, capture-date window and fixed site coordinates |
| ontology_queries.py and symptoms.py | SPARQL queries, temporary leaf facts and symptom overlap |
| ontology/research2.rdf | OWL classes, individuals, SWRL rules, thresholds and guidance |
| model/tea_model.h5 and associated JSON files | Saved CNN, model configuration and prediction class order |

The ontology stores 15 disease guidance steps: eight for blister blight, three for red rust, two for grey blight and two for Cercosporella leaf disease. It also stores one Healthy message. The query retrieves the disease steps in their recorded order. The Handbook on Tea provides management guidance used when building the ontology (TRI, 2019). The application can be started with the command streamlit run app.py after the packages in requirements.txt are installed. The weather service requires an internet connection.
