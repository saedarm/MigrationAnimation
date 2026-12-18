// Find the Python of the skill's speech venv (made by the skill's scripts/setup_tts.sh) on any OS,
// and, when run directly, run a Python script with it:
//   node scripts/py.mjs scripts/asr_check.py . --lang en      (= npm run asr -- --lang en)
// FMS_TTS_PYTHON overrides the location.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

export function venvPython() {
  if (process.env.FMS_TTS_PYTHON) return process.env.FMS_TTS_PYTHON;
  const v = path.join(os.homedir(), ".cache", "family-migration-story", "venv");
  for (const p of [path.join(v, "bin", "python"), path.join(v, "Scripts", "python.exe")]) if (fs.existsSync(p)) return p;
  throw new Error(`no speech venv at ${v}: run the skill's setup_tts.sh first (bash setup_tts.sh)`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  execFileSync(venvPython(), ["-I", ...process.argv.slice(2)], { stdio: "inherit" });
}
