import path from "node:path";
import { fileURLToPath,pathToFileURL } from "node:url";
const dir=path.dirname(fileURLToPath(import.meta.url));
const skill=process.env.TEA_SLIDES_SKILL;
const tools=path.join(skill,"container_tools");
const {finalizePresentation}=await import(pathToFileURL(path.join(tools,"artifact_tool_utils.mjs")).href);
const result=await finalizePresentation({
  workspaceDir:dir,
  candidatePath:path.join(dir,"qa","candidate.pptx"),
  finalPath:path.join(dir,"output","TeaGuard_Thesis_Defence.pptx"),
  pythonExecutable:process.env.TEA_SLIDES_PYTHON,
  integrityValidatorPath:path.join(tools,"inspect_presentation_package_integrity.py"),
  layoutValidatorPath:path.join(tools,"inspect_presentation_layout_geometry.py"),
  layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry"],
  requiredNativeTableOwnerSlides:[],
  explicitTotalSlideCount:18,
  fontPolicy:{basis:"design",families:["Arial"]},
  verifyArtifactToolImport:true,
  receiptPath:path.join(dir,"qa","validation.json")
});
console.log(JSON.stringify(result));
