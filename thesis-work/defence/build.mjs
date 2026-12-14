import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const dir = path.dirname(fileURLToPath(import.meta.url));
const qa = path.join(dir, "qa");
const output = path.join(dir, "output");
const { Presentation, PresentationFile } = await import(pathToFileURL(process.env.TEA_ARTIFACT_ENTRY).href);
const presentation = Presentation.create({slideSize:{width:1280,height:720}});
const C={bg:"#F8F8F1",ink:"#142B25",muted:"#45625A",deep:"#12382C",green:"#226748",mint:"#DEECDF",lime:"#D6EA91",gray:"#DDE5DB",white:"#FFFFFF",warm:"#F0E5CE",amber:"#774B12"};
const noLine={style:"solid",fill:"none",width:0};
const timings=[35,65,65,90,100,85,95,75,70,90,115,85,105,80,45];
let elapsed=0;
const stamp=t=>String(Math.floor(t/60)).padStart(2,"0")+":"+String(t%60).padStart(2,"0");
function box(s,x,y,w,h,color,name="Rectangle"){
  return s.shapes.add({name,geometry:"rect",position:{left:x,top:y,width:w,height:h},fill:color,line:noLine});
}
function txt(s,t,x,y,w,h,o={}){
  const sh=s.shapes.add({name:o.name??"Text",geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:noLine});
  sh.text=t;
  sh.text.style={typeface:"Arial",fontSize:(o.size??20)+"pt",bold:o.bold??false,color:o.color??C.ink,
    alignment:o.align??"left",verticalAlignment:o.valign??"middle",wrap:o.wrap??"none",autoFit:"none",insets:0};
  return sh;
}
function line(s,x,y,w,color=C.gray){return box(s,x,y,w,1,color,"Divider");}
function notes(s,script,src){
  const n=presentation.slides.items.length;
  const seconds=timings[n-1];
  const cue=seconds===undefined?"Backup slide. Use during questions.":stamp(elapsed)+"–"+stamp(elapsed+seconds)+"  ("+seconds+" seconds)";
  if(seconds!==undefined)elapsed+=seconds;
  s.speakerNotes.text=[cue,"",script,"","Source: Final thesis (draft (7).pdf), "+src+"."].join("\n");
}
function base(title,sub,section=""){
  const s=presentation.slides.add();
  s.background.fill=C.bg;
  if(section)txt(s,section,72,37,1120,27,{size:12,bold:true,color:C.green});
  txt(s,title,72,77,1136,61,{size:32,bold:true,name:"Title"});
  if(sub)txt(s,sub,72,145,1136,32,{size:16,color:C.muted,name:"Subtitle"});
  const n=presentation.slides.items.length;
  line(s,72,662,1136);
  txt(s,"TeaGuard  /  CSC4046 Research Project",72,670,560,24,{size:10,color:C.muted});
  txt(s,String(n).padStart(2,"0"),1132,670,76,24,{size:10,color:C.muted,align:"right"});
  return s;
}
function para(s,t,x,y,w,h,o={}){return txt(s,t,x,y,w,h,{wrap:"square",valign:"top",...o});}
function label(s,t,x,y,w=400){return txt(s,t,x,y,w,29,{size:16,bold:true,color:C.green,name:"Panel heading"});}
function metric(s,value,description,x,y,w){
  txt(s,value,x,y,w,76,{size:46,bold:true,color:C.deep});
  para(s,description,x,y+80,w,65,{size:17,color:C.muted});
}
function striped(s,rows,x,y,width,cols,options={}){
  const rowH=options.rowH??55;
  const format=options.numeric??[];
  rows.forEach((row,i)=>{
    const yy=y+i*rowH;
    if(i===0)box(s,x,yy,width,rowH,C.deep,"Table header band");
    else if(i%2===0)box(s,x,yy,width,rowH,"#EDF2E9","Table row band");
    let xx=x;
    row.forEach((item,j)=>{
      const w=cols[j]*width;
      txt(s,String(item),xx+14,yy+3,w-28,rowH-6,{size:i===0?14:17,bold:i===0||j===0,align:format.includes(j)?"right":"left",color:i===0?C.white:C.ink});
      xx+=w;
    });
    if(i>0)line(s,x,yy+rowH-1,width);
  });
}
async function photo(s,file,x,y,w,h,alt){
  const b=await fs.readFile(path.join(qa,file));
  s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:"image/jpeg",alt,fit:"cover",
    position:{left:x,top:y,width:w,height:h}});
}
function point(s,head,text,x,y,w){
  label(s,head,x,y,w);
  para(s,text,x,y+38,w,110,{size:19});
}
function arrow(s,x,y){
  txt(s,"→",x,y,48,54,{size:28,bold:true,color:C.green,align:"center"});
}
function block(s,head,body,x,y,w,h=104,bg=C.mint){
  box(s,x,y,w,h,bg,head+" background");
  txt(s,head,x+15,y+8,w-30,31,{size:17,bold:true,name:"Panel heading"});
  para(s,body,x+15,y+48,w-30,h-47,{size:15,color:C.muted});
}

{
 const s=presentation.slides.add();s.background.fill=C.deep;
 await photo(s,"cover.jpg",740,0,540,720,"Tea leaf from the study's labelled image collection");
 box(s,0,0,740,720,C.deep,"Cover text field");
 box(s,70,96,76,6,C.lime,"Accent");
 txt(s,"UNIVERSITY OF RUHUNA",70,113,625,30,{size:13,bold:true,color:C.lime});
 para(s,"Integrating Ontology with\nDeep Learning for\nKnowledge-Based Tea Leaf\nDisease Prediction",70,175,645,254,{size:35,bold:true,color:C.white,name:"Title"});
 txt(s,"P.H.D Madushika   SC/2021/12397",70,481,640,38,{size:19,bold:true,color:C.white});
 txt(s,"Supervisor  Prof. (Mrs) W.A. Indika",70,530,640,35,{size:16,color:"#E0EEE1"});
 txt(s,"CSC4046 Research Project",70,591,640,31,{size:14,color:"#E0EEE1"});
 notes(s,"Good morning. I am P.H.D Madushika, and this is my final-year research project supervised by Professor W.A. Indika. I developed TeaGuard, a prototype that combines a leaf photograph with agricultural knowledge. The question I wanted to answer was whether those additional clues could improve the diagnosis and make its reasoning easier to inspect. I will explain how the system works, then show where it helped and where it introduced errors.","cover and Abstract; cover photograph from the project Healthy image folder");
}
{
 const s=base("A leaf photo captures only part of the evidence","Visually similar symptoms make image-only diagnosis difficult","Research problem");
 para(s,"How can tea leaf diseases be identified accurately and reliably?",72,212,675,167,{size:35,bold:true,color:C.deep});
 point(s,"What a photo provides","Colour, lesion shape and other visible patterns.",802,213,390);
 point(s,"What context adds","Recent weather, season, leaf maturity and reported symptoms.",802,370,390);
 box(s,72,510,1115,88,C.mint);
 para(s,"TeaGuard checks the image prediction against tea disease knowledge and explains the leading diagnosis.",94,523,1050,68,{size:21,bold:true});
 notes(s,"Tea leaf diseases reduce the yield and quality of leaves. The same field image can suggest more than one disease, especially when lesions look similar or the photograph was taken under uneven lighting. An image classifier gives a score for each label. A grower may also know how mature the leaf is, and the capture date and location provide recent weather context. My project brings those sources together. It also translates matched and missing rule evidence into an explanation, which helps the user see why the final ranking changed.","§§1.1–1.3");
}
{
 const s=base("The research addresses three questions","","Research gap");
 const rows=[
 ["Q1","Image classification","Can a CNN distinguish four diseases and healthy leaves?"],
 ["Q2","Knowledge-based validation","Can tea disease rules improve the ranking on the same images?"],
 ["Q3","Explainable output","Can the system explain the leading result and show treatment guidance?"]];
 rows.forEach((r,i)=>{const y=203+i*115;txt(s,r[0],72,y,75,43,{size:25,bold:true,color:C.green});txt(s,r[1],163,y,425,44,{size:23,bold:true});para(s,r[2],620,y+6,563,60,{size:19});line(s,72,y+78,1115);});
 para(s,"Related work informs the image model and rule design. This study tests their combination with weather and maturity in tea.",72,568,1102,64,{size:17,color:C.muted});
 notes(s,"The first question is about visual recognition under practical conditions. The second is about representing tea disease knowledge and checking whether it changes the prediction in the right direction. The third is about communicating the result to a grower, including advice about verification. Related research includes CNNs and object detection for tea images, and ontology-based diagnosis and rule-aware approaches in other crops. The gap I focused on was evaluating weather and leaf maturity as explicit evidence when ranking tea leaf diseases.","§1.2 and Chapter 2");
}
{
 const s=base("3,572 photographs from four tea gardens","Hedigalla, Kalutara District, field and white-background photos","Dataset");
 const imgs=[["Blister_Blight","Blister blight"],["Red_Rust","Red rust"],["Grey_Blight","Grey blight"],["Cercosporella","Cercosporella"],["Healthy","Healthy"]];
 for(let i=0;i<imgs.length;i++){const x=72+i*229;await photo(s,imgs[i][0]+".jpg",x,208,211,172,imgs[i][1]+" sample from the project collection");txt(s,imgs[i][1],x,389,211,32,{size:16,bold:true});}
 metric(s,"2,497","Training images",72,461,310);metric(s,"530","Validation images",456,461,300);metric(s,"545","Held-out test images",837,461,320);
 notes(s,"I collected the development dataset using a smartphone in four tea gardens in Hedigalla. The five classes were blister blight, red rust, grey blight, Cercosporella leaf disease, and healthy leaves. The dataset includes leaves photographed on the plant and detached leaves photographed against a white background. The project used locally collected photos, and external images were consulted only as visual references. The split was stratified, and related photos were grouped to reduce near-duplicate leakage. I resized model inputs to 288 by 288 pixels and applied augmentation only during training. The images on this slide illustrate the class labels using the project's separate image collection.","§§3.2–3.3, Table 3.1 and project test_images folders");
}
{
 const s=base("How TeaGuard ranks possible diagnoses","MobileNetV2 supplies image scores and the ontology supplies context","System design");
 block(s,"Leaf photograph","288 × 288 RGB input",72,227,244);
 arrow(s,327,249);
 block(s,"MobileNetV2","Five class probabilities",384,227,301);
 block(s,"Capture context","Date, location, maturity and optional symptoms",72,378,244,110);
 arrow(s,327,400);
 block(s,"Ontology + SPARQL","Weather, season, maturity and symptom evidence",384,378,301,110);
 box(s,685,278,54,2,C.green);
 box(s,685,429,54,2,C.green);
 box(s,738,278,2,153,C.green);
 arrow(s,739,323);
 block(s,"Ranked diagnosis","Leading class, decision level, evidence and guidance",798,286,389,145,C.warm);
 para(s,"For a top Healthy prediction with no reported symptoms, TeaGuard returns the healthy result directly.",72,550,1100,59,{size:18,color:C.muted});
 notes(s,"On the upper path, MobileNetV2 takes a 288-by-288 RGB image and returns probabilities for four diseases and Healthy. I used ImageNet transfer learning and trained a five-class head. On the lower path, the system takes the capture date and location, retrieves the previous fourteen days of weather, and combines the resulting conditions with leaf maturity and any selected symptoms. SPARQL provides support scores for the disease candidates. TeaGuard then ranks the candidates and displays the leading diagnosis with its level, matched and missing evidence, and guidance. Healthy image predictions with no reported symptoms take the direct branch. This shortcut also matters when we interpret the evaluation.","§§3.1, 3.3, 3.5–3.9");
}
{
 const s=base("Tea disease knowledge encoded as rules","OWL concepts and relationships with SWRL rules","Ontology");
 metric(s,"21","SWRL rules",72,218,340);
 para(s,"Developed in Protégé using the Handbook on Tea, published sources and expert input.",72,379,440,128,{size:21});
 box(s,608,220,578,295,C.mint,"Example rule background");
 label(s,"Example environmental rule",632,243,520);
 txt(s,"Red rust",632,285,500,55,{size:28,bold:true});
 para(s,"Temperature ≥ 25 °C\nSunshine ≥ 6 hours per day",632,362,510,100,{size:21});
 para(s,"SPARQL evaluates rule evidence for each diagnosis.",72,571,1095,57,{size:18,color:C.muted});
 notes(s,"The ontology stores diseases, symptoms, environmental conditions, maturity stages, and management guidance. I built it in Protégé using the Handbook on Tea, other sources, and expert input. SWRL expresses the domain rules. This example shows two environmental conditions encoded for red rust. When the fourteen-day mean reaches twenty-five degrees Celsius and average sunshine reaches six hours per day, the environmental component receives full support. The weather threshold is evidence of favourable conditions in the model. It does not establish that the leaf has red rust. At runtime the Python application uses SPARQL to evaluate the encoded rule evidence.","§§3.4–3.6, Tables 3.4–3.5 and §4.1.2");
}
{
 const s=base("How the final disease score is calculated","The weights and decision thresholds were selected by design judgement","Evidence fusion");
 const w=[["0.50","× CNN probability"],["0.20","× Weather and season"],["0.15","× Symptom match"],["0.15","× Maturity match"]];
 w.forEach((p,i)=>{const x=72+i*290;metric(s,p[0],p[1],x,216,277);if(i<3)txt(s,"+",x+240,230,32,54,{size:24,color:C.green});});
 line(s,72,378,1115);
 striped(s,[["Decision level","Fused score","Guidance"],["Confirmed","≥ 0.80","Show treatment guidance"],["Possible","0.60 to < 0.80","Show guidance with verification notice"],["Uncertain","< 0.60","Recommend professional inspection"]],72,407,1115,[.25,.23,.52],{rowH:49});
 notes(s,"The score is a weighted sum. The image model receives half the total weight. The environmental component accounts for weather and season. Maturity is a match to a rule, and the symptom component measures how many of the expected symptoms are reported. With no user-reported symptoms, that component contributes zero. The system can give partial environmental support if only some conditions hold. The top score determines a decision level. These levels are thresholds on a heuristic evidence score. They are not calibrated probabilities. Possible and uncertain results show a verification notice with the treatment guidance, and uncertain results additionally recommend professional inspection.","§§3.7–3.8 and Table 3.6");
}
{
 const s=base("Two image sets answer different questions","","Evaluation design");
 point(s,"545 held-out images","How accurately does MobileNetV2 classify images from the original development dataset?",72,219,478);
 point(s,"462 independently collected images","How does adding context change predictions on the same images?",647,219,498);
 line(s,72,376,1115);
 label(s,"Paired test on the 462 images",72,400,1000);
 para(s,"Compare CNN-only and CNN + weather, season and maturity. Repeat with symptoms assigned from the reference class as a separate scenario.",72,453,1085,110,{size:24});
 notes(s,"The held-out split measures the classifier within the original collection. The second set consists of 462 images collected in Hedigalla on 8 December and kept out of training and tuning. The same 462 images go through the CNN baseline and the hybrid configuration, so every prediction has a paired comparison. The main evaluation uses no symptom input. The additional symptom-assisted run assigns symptoms from the reference class, so it illustrates an optimistic scenario. To assess the primary comparison, I counted errors corrected and new errors introduced and applied an exact McNemar test to the discordant outcomes.","§3.10 and §4.1.3");
}
{
 const s=base("The CNN achieved 91.56% on held-out images","Original data split, 545 images","Classifier performance");
 metric(s,"91.56%","Accuracy (499 of 545)",73,214,374);
 metric(s,"0.912","Macro-F1 across five classes",73,373,375);
 striped(s,[["Class","F1-score"],["Healthy","0.958"],["Blister blight","0.946"],["Cercosporella","0.917"],["Red rust","0.897"],["Grey blight","0.841"]],550,217,637,[.72,.28],{rowH:54,numeric:[1]});
 notes(s,"The CNN classified 499 out of 545 images correctly on the held-out test split. Macro-F1 is the average of the five per-class F1-scores, so each class has an equal contribution. Healthy and blister blight gave the strongest F1 results. Grey blight was the hardest class in this split. These numbers describe the original dataset split. The paired experiment uses a different, independently collected set, where the image-only baseline was lower. The gain from contextual evidence is measured within that second set.","§4.1.1 and Table 4.1");
}
{
 const s=base("The ontology passed three kinds of checks","","Ontology validation");
 const checks=[["Logical consistency","HermiT","No unsatisfiable classes after the modelling correction"],
 ["Competency questions","6 of 6","Expected answers returned"],
 ["SPARQL implementation","8,161","Test cases and checks with no mismatches"]];
 checks.forEach((row,i)=>{let y=209+i*130;label(s,row[0],72,y,360);txt(s,row[1],445,y-13,230,58,{size:30,bold:true,color:C.deep});para(s,row[2],717,y-1,466,75,{size:19});line(s,72,y+84,1115);});
 notes(s,"I checked the ontology separately from image classification. HermiT first exposed an inconsistency in the domain of hasTreatment. The Healthy individual had guidance, but the original domain implied that it was also a Disease. I widened the domain to allow Disease or HealthLabel. HermiT then found no unsatisfiable classes. The ontology also answered all six competency questions as expected. Finally, the test script compared 8,161 weather, maturity, symptom, and implementation cases and checks with expected results and found no mismatches. These checks verify the modelling and rule implementation. The paired image evaluation addresses diagnostic performance.","§4.1.2, Table 4.3 and Appendix H");
}
{
 const s=base("Adding context raised accuracy to 87.0%","Paired evaluation on 462 images, No symptoms entered","Main result");
 const chartX=360,track=498;
 [[84.4,"CNN only",C.muted],[87.0,"CNN + context",C.green]].forEach((row,i)=>{
   const y=245+i*100;txt(s,row[1],72,y,235,43,{size:19,bold:true});
   box(s,chartX,y+6,track,34,C.gray,"100% scale");
   box(s,chartX,y+6,track*row[0]/100,34,row[2],"Accuracy "+row[0]);
   txt(s,row[0].toFixed(1)+"%",chartX+track+20,y-2,123,47,{size:24,bold:true});
 });
 txt(s,"0%",chartX,385,70,23,{size:11,color:C.muted});
 txt(s,"100%",chartX+track-55,385,55,23,{size:11,color:C.muted,align:"right"});
 metric(s,"+2.6 pp","Accuracy gain",72,451,330);
 metric(s,"0.866","Macro-F1, up from 0.838",452,451,340);
 metric(s,"p = 0.036","Exact McNemar test",830,451,360);
 notes(s,"This is the main comparison. Both bars use exactly the same 462 images. Weather, season and maturity were available to the hybrid system and no symptoms were entered. Accuracy increased from 84.4 percent to 87.0 percent, which is 2.6 percentage points. Macro-F1 rose from 0.838 to 0.866. There were 72 CNN errors and 60 hybrid errors. More importantly, 20 CNN errors were corrected and eight images that the CNN initially classified correctly became errors. The exact McNemar test compares those paired changes and gave p equal to 0.036. That p-value applies to the paired difference in correctness for this test set. The next slide shows where the gains and losses came from.","§4.1.3 and Table 4.4");
}
{
 const s=base("Context corrected 20 errors and introduced 8","The same rules can help one disease and hurt another","Error analysis");
 point(s,"Where it helped","Red rust recall rose from 72% to 85%. TeaGuard corrected 20 CNN errors overall.",72,211,502);
 point(s,"Where it hurt","All 8 new errors were Cercosporella leaves. Its recall fell from 98% to 90%.",651,211,508);
 box(s,72,394,1115,95,C.mint,"Error flag callout");
 txt(s,"47 of 60 remaining errors carried an Uncertain label",94,414,1054,53,{size:24,bold:true});
 para(s,"With label-derived symptoms, accuracy reached 93.7% and 24 of 29 errors were labelled Uncertain. This was an optimistic scenario.",72,524,1110,85,{size:19,color:C.muted});
 notes(s,"Red rust recall improved by thirteen percentage points, and Cercosporella precision improved because fewer images from other classes were assigned to it. At the same time, all eight newly introduced errors were Cercosporella leaves. The December conditions favoured red rust and grey blight over Cercosporella. Red rust also received maturity support at both selectable stages, which reduced how well this rule distinguished classes. The uncertainty label covered 47 out of 60 errors in the run without symptoms. The 93.7 percent result used symptoms assigned from known disease labels. It shows what symptom information might contribute under favourable assumptions. Real-world performance still requires independently observed symptoms.","§4.1.3, Tables 4.5–4.6 and §5.1");
}
{
 const s=base("A red rust case shows how the ranking changed","Reference label, Red rust","Prototype walkthrough");
 striped(s,[["Candidate","Image probability","Fused score"],["Cercosporella","52.4%","0.412"],["Red rust","30.0%","0.500"]],72,219,1115,[.40,.30,.30],{rowH:61,numeric:[1,2]});
 point(s,"Evidence behind the change","25.8 °C and 7.8 hours of sunshine per day supported red rust. Both candidates matched mature leaves.",72,433,533);
 point(s,"What the user saw","Red rust ranked first as Uncertain. TeaGuard advised verification and professional inspection.",651,433,536);
 notes(s,"This example is a red rust leaf in the independent test set. The image model gave Cercosporella the highest probability at 52.4 percent and red rust 30.0 percent. The user selected a mature leaf. During the fourteen days before capture, average temperature was 25.8 degrees and sunshine was 7.8 hours per day, so the red rust environmental conditions were satisfied. The 90.2 percent humidity fell below the 95 percent threshold used as a proxy for Cercosporella's heavy mist condition. Maturity supported both diseases. The fused score became 0.500 for red rust and 0.412 for Cercosporella, reversing the order. Because 0.500 falls below 0.60, the user saw Uncertain. If the four example red rust symptoms were selected, the score increased to 0.650 and the label became Possible. This is a worked demonstration of why both ranking and decision level matter.","§4.1.4 and Figure 4.5");
}
{
 const s=base("What the evaluation can establish","","Discussion and future work");
 striped(s,[["Study limitation","Next step"],["One site and date in the paired test","Collect test images across sites, dates and seasons"],["Maturity assigned from collection records","Record maturity and symptoms for each leaf in the field"],["Fixed weights and threshold values","Tune on development data and test independently"],["Some rules apply to most leaves in a group","Test rule discrimination across conditions"]],72,210,1115,[.45,.55],{rowH:69});
 para(s,"Field validation should test both diagnostic accuracy and how growers use the explanations.",72,589,1095,50,{size:18,color:C.muted});
 notes(s,"The independent set was independently collected from training, but it used one site and one day. The weather values were therefore shared by every image. The result shows that context can help in these conditions, and also shows why a broadly satisfied rule can shift too many rankings in one direction. Maturity was assigned from collection information, and symptoms in the extra experiment came from the reference labels. The most important follow-up is to collect cases prospectively across sites and seasons with independent observations for each leaf. I would then tune weights and thresholds on separate development data and test them on new cases before assessing how growers use the explanations.","§§5.3–5.4 and §6.2");
}
{
 const s=presentation.slides.add();s.background.fill=C.deep;
 txt(s,"Conclusion",72,59,1120,55,{size:32,bold:true,color:C.lime,name:"Title"});
 para(s,"TeaGuard combines an image classifier with field evidence and explains the leading diagnosis.",72,174,1060,155,{size:36,bold:true,color:C.white});
 txt(s,"84.4% to 87.0% accuracy on 462 independently collected images",72,377,1120,66,{size:24,bold:true,color:C.lime});
 txt(s,"Thank you. Questions welcome.",72,560,1094,62,{size:25,color:C.white});
 notes(s,"To conclude, I built a working system that combines MobileNetV2 with tea disease knowledge and explains the highest-ranked diagnosis. On the independent test set, adding weather, season and maturity improved accuracy from 84.4 to 87.0 percent. The system also identified many of its errors as uncertain. The next step is a broader field evaluation with independently observed maturity and symptoms. Thank you. I welcome your questions.","§6.1 and Table 4.4");
}
{
 const s=base("Which evidence contributed to the gain?","Same 462 images, No symptoms entered","Backup");
 striped(s,[["Configuration","Accuracy","Macro-F1","Fixed / new errors","McNemar p"],["CNN only","84.4%","0.838","–","–"],["Without weather or season","85.5%","0.847","5 / 0","0.063"],["Without maturity","86.4%","0.859","18 / 9","0.122"],["With all available context","87.0%","0.866","20 / 8","0.036"]],72,214,1115,[.34,.13,.13,.22,.18],{rowH:58,numeric:[1,2,3,4]});
 para(s,"The largest drop occurred when weather and season evidence was removed.",72,547,1100,64,{size:19,color:C.muted});
 notes(s,"The ablations remove one source from the contextual configuration without symptoms. The exact McNemar p-values compare each configuration to CNN-only. These results reflect the one-day test cohort.","Table 4.4");
}
{
 const s=base("Where the Uncertain label captured errors","Full system on 462 images, No symptoms entered","Backup");
 striped(s,[["Decision level","Images","Correct","Errors"],["Confirmed","17","88.2%","2"],["Possible","193","98.4%","3"],["Uncertain","158","70.3%","47"],["Healthy","94","91.5%","8"],["All images","462","87.0%","60"]],72,211,1115,[.39,.19,.23,.19],{rowH:54,numeric:[1,2,3]});
 para(s,"Decision levels use fixed score thresholds. Confirmed covered only 17 cases in this run.",72,563,1091,63,{size:17,color:C.muted});
 notes(s,"The Confirmed and Possible groups had different sizes and different sample compositions. These figures do not establish calibration for the decision levels. Forty-seven of the sixty errors fell into the Uncertain group.","Table 4.6");
}
{
 const s=base("Selected environmental conditions in the rules","","Backup");
 striped(s,[["Condition","Threshold used in TeaGuard"],["High humidity","Mean relative humidity ≥ 80%"],["Heavy mist","Mean relative humidity ≥ 95% (proxy)"],["High temperature","Mean temperature ≥ 25 °C"],["Bright sunshine","Average sunshine ≥ 6 hours per day"]],72,212,1115,[.43,.57],{rowH:62});
 para(s,"TeaGuard uses the 14 days before image capture and evaluates season separately from the weather averages.",72,560,1115,60,{size:17,color:C.muted});
 notes(s,"These are operational prototype rules. Heavy mist is approximated with a high-humidity threshold. The thresholds should be evaluated across conditions and calibrated before wider field use.","Tables 3.4–3.5 and §3.6");
}
if(elapsed!==1200)throw new Error("Timing mismatch");
const pp=await PresentationFile.exportPptx(presentation);
await pp.save(path.join(qa,"candidate.pptx"));
for(const [i,s] of presentation.slides.items.entries()){
  const target=path.join(qa,"slide-"+String(i+1).padStart(2,"0")+".png");
  const png=await presentation.export({slide:s,format:"png",scale:0.78});
  await fs.writeFile(target,new Uint8Array(await png.arrayBuffer()));
}
console.log("Exported "+presentation.slides.items.length+" slides with "+elapsed+" seconds of planned main delivery");

