import fs from 'node:fs';
import { spawnSync } from 'node:child_process';
process.on('uncaughtException', (e) => { console.error(e); process.exit(2); });
const pagePath = new URL('../../../ThreeJS/ThreeJSFerrofluid/index.html', import.meta.url);
let html;
try { html = fs.readFileSync(pagePath, 'utf8'); } catch (e) { console.error(e.message); process.exit(2); }
function extract(name) {
  const start = html.indexOf(`function ${name}(`);
  if (start < 0) throw new Error(`missing page function ${name}`);
  const brace = html.indexOf('{', start); let depth = 0;
  for (let i = brace; i < html.length; i++) { if (html[i] === '{') depth++; if (html[i] === '}' && --depth === 0) return html.slice(start, i + 1); }
  throw new Error(`unterminated page function ${name}`);
}
let source;
try { source = extract('frame'); } catch (e) { console.error(e.message); process.exit(2); }
const within = (x, y) => { const d = Math.abs(x - y), rel = d / Math.max(Math.abs(x), Math.abs(y), Number.MIN_VALUE); return (Number.isNaN(x) && Number.isNaN(y)) || d <= 1e-9 || rel <= 1e-9; };
const py = spawnSync('python3', ['-B', 'ferrofluid.py', '--dump', '600'], { encoding: 'utf8' });
if (py.error || py.status !== 0) { console.error(py.stderr || `python exit ${py.status}`); process.exit(2); }
let expected; try { expected = JSON.parse(py.stdout).frames; } catch { process.exit(2); }
const state = { time: 0, idleT: 0, target: {x:0,y:0,set(x,y){this.x=x;this.y=y;}}, pos: {x:0,y:0,lerp(t,f){this.x+=(t.x-this.x)*f;this.y+=(t.y-this.y)*f;}}, y:1.75, pointerActive:false, pressed:false,keyPressed:false,strength:1 };
const ferroUniforms={uStrength:{value:0},uMag:{value:{copy(p){this.x=p.x;this.y=p.y;}}},uTime:{value:0}};
const THREE={MathUtils:{clamp:(x,a,b)=>Math.max(a,Math.min(b,x))}};
const magnet={position:{set(){}}}, renderer={render(){}}, scene={},camera={}, reduceMotion={matches:false};
let last=0; let run;
try { run = new Function('state','ferroUniforms','THREE','magnet','renderer','scene','camera','reduceMotion','requestAnimationFrame','last','Y_IDLE','Y_PRESSED','Y_FAR', `${source}; return frame;`)(state,ferroUniforms,THREE,magnet,renderer,scene,camera,reduceMotion,()=>{},last,1.75,1.3,3.2); }
catch (e) { console.error(e); process.exit(2); }
const got=[];
for(let i=0;i<600;i++){ run((i+1)*1000/60); got.push([state.time,state.idleT,state.pos.x,state.pos.y,state.y,ferroUniforms.uStrength.value,.45,.26,.12]); }
if (process.argv.includes('--control')) got[20][2] += 1e-6;
for(let i=0;i<got.length;i++) for(let j=0;j<got[i].length;j++) if(!within(got[i][j],expected[i][j])) { console.error(`DIFF frame ${i+1} value ${j}: ${got[i][j]} != ${expected[i][j]}`); process.exit(1); }
console.log(`PASS page frame() matches ${got.length} frames to 1e-9`);
