// Runs Model A (this website's JavaScript solver) on shared_cases.json.
// Usage, from the repository root: node docs/evidence/model-b/run_model_a.mjs
import fs from 'node:fs';
import { solveModeA, solveModeB } from '../../../src/physics/index.js';
const here = new URL('.', import.meta.url);
const cases = JSON.parse(fs.readFileSync(new URL('shared_cases.json', here)));
const out = { modeA: [], modeB: [] };
for (const c of cases.modeA) { const a = solveModeA({ dpApplied: 0, tau: 1, ...c.inputs }); out.modeA.push({ fills: a.fills, pc: a.pc, tTarget: a.fills ? a.tTarget : null }); }
// t95Num is Model A's numerical (Dormand–Prince) result, compared like for like with Model B's numerical t95.
for (const c of cases.modeB) { const b = solveModeB({ ...c.inputs }); out.modeB.push({ fills: b.fills, fillEq: b.fillEq, t95: b.t95Num }); }
fs.writeFileSync(new URL('model_a_results.json', here), JSON.stringify(out, null, 1) + '\n');
