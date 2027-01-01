import { t, locale, setText, initLanguage, localizeValidation } from './i18n.js';
const $ = (id) => document.getElementById(id);
const structureDefaults = { structureEnabled: false, frontSparRatio: .20, rearSparRatio: .65, ribSpacingM: .5, sparThicknessM: .005, ribThicknessM: .005 };
const defaults = { semiSpanM: 5, rootChordM: 1.8, tipChordM: 0.9, thicknessRatio: .12, uniformLoadNPerM: 1000, youngModulusPa: 70e9, secondMomentM4: 8e-5, intervals: 100, ...structureDefaults, structureEnabled: true };
const inputNames = ['semiSpanM', 'rootChordM', 'tipChordM', 'thicknessPercent', 'uniformLoadNPerM', 'youngModulusGPa', 'secondMomentM4', 'frontSparPercent', 'rearSparPercent', 'ribSpacingM', 'sparThicknessMm', 'ribThicknessMm'];
const conversions = { youngModulusGPa: ['youngModulusPa', 1e9], thicknessPercent: ['thicknessRatio', .01], frontSparPercent: ['frontSparRatio', .01], rearSparPercent: ['rearSparRatio', .01], sparThicknessMm: ['sparThicknessM', .001], ribThicknessMm: ['ribThicknessM', .001] };
const inputForApi = Object.fromEntries(Object.entries(conversions).map(([field, [api]]) => [api, field]));
const supportedParameters = values => ({ thicknessRatio: .12, ...structureDefaults, ...values });
const validParameters = values => Object.keys(defaults).filter(k => k !== 'structureEnabled').every(k => Number.isFinite(values[k])) && typeof values.structureEnabled === 'boolean';
const form = $('analysis-form');
let result = null;
let parameters = null;
let dirty = true;
let controller;
const format = (value, digits = 2) => new Intl.NumberFormat(locale(), { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(value);
const compact = (value) => Math.abs(value) !== 0 && (Math.abs(value) < .001 || Math.abs(value) >= 1e5) ? value.toExponential(1) : new Intl.NumberFormat(locale(), { maximumFractionDigits: 2 }).format(value);

function readInputs() {
  const values = Object.fromEntries(inputNames.map(name => [name, $(name).valueAsNumber]));
  if (!Object.values(values).every(Number.isFinite)) throw new Error('Enter a finite number in every field.');
  return { ...Object.fromEntries(inputNames.map(name => { const [api, scale] = conversions[name] || [name, 1]; return [api, values[name] * scale]; })), structureEnabled: $('structureEnabled').checked, intervals: 100 };
}

function fillInputs(values) {
  values = supportedParameters(values);
  for (const name of inputNames) {
    const [api, scale] = conversions[name] || [name, 1];
    const value = values[api] / scale;
    if (!Number.isFinite(value)) throw new Error('The project contains missing or invalid parameters.');
    $(name).value = String(value);
  }
  $('structureEnabled').checked = values.structureEnabled;
}

function setDirty() {
  dirty = true;
  $('results').classList.add('is-dirty');
  setText('calculation-state', 'Parameters changed · recalculate to update');
  $('calculation-state').classList.add('dirty');
  $('export-json').disabled = $('export-csv').disabled = true;
}

function clearErrors() {
  $('form-error').hidden = true;
  for (const name of inputNames) $(name).removeAttribute('aria-invalid');
}

async function analyze() {
  clearErrors();
  localizeValidation(form);
  if (!form.reportValidity()) return;
  let request;
  try { request = readInputs(); } catch (error) { showError(error.message); return; }
  controller?.abort();
  const active = new AbortController();
  controller = active;
  const timeout = setTimeout(() => active.abort(), 12000);
  $('analyze-button').disabled = true;
  for (const name of [...inputNames, 'structureEnabled', 'reset-button', 'import-button']) $(name).disabled = true;
  setText('analyze-button', 'Calculating…');
  $('results').setAttribute('aria-busy', 'true');
  setText('calculation-state', 'Calculating with the Java API…');
  try {
    const response = await fetch('/api/analyze', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(request), signal: active.signal });
    const data = await response.json();
    if (!response.ok) {
      for (const field of Object.keys(data.errors || {})) $(inputForApi[field] || field)?.setAttribute('aria-invalid', 'true');
      throw new Error(data.message || 'The server could not analyze these values.');
    }
    result = data;
    parameters = request;
    dirty = false;
    $('results').classList.remove('is-dirty');
    $('calculation-state').classList.remove('dirty');
    setText('calculation-state', '{count} stations · analysis complete', {count: data.sections.length});
    setText('api-status', 'Java API connected');
    $('api-status').className = 'api-status connected';
    $('export-json').disabled = $('export-csv').disabled = false;
    $('station').disabled = false;
    render();
    try { localStorage.setItem('airframe.parameters.v1', JSON.stringify(request)); } catch { /* Optional local persistence. */ }
  } catch (error) {
    if (controller !== active) return;
    showError(error.name === 'AbortError' ? 'The API did not respond in time. Check that the Java server is running.' : error.message);
    setText('calculation-state', 'Analysis not updated');
    if (error instanceof TypeError || error.name === 'AbortError') {
      setText('api-status', 'Java API unavailable');
      $('api-status').className = 'api-status offline';
    }
    setDirty();
    setText('calculation-state', 'Analysis failed · previous results are not current');
  } finally {
    clearTimeout(timeout);
    if (controller === active) {
      $('analyze-button').disabled = false;
      for (const name of [...inputNames, 'structureEnabled', 'reset-button', 'import-button']) $(name).disabled = false;
      setText('analyze-button', 'Analyze wing');
      $('results').setAttribute('aria-busy', 'false');
    }
  }
}

function showError(message) { setText('form-error', message); $('form-error').hidden = false; }

function render() {
  const { summary, geometry } = result;
  $('root-shear').textContent = format(summary.rootShearN / 1000);
  $('root-moment').textContent = format(summary.rootMomentNm / 1000);
  $('tip-deflection').textContent = format(summary.tipDeflectionM * 1000);
  $('wing-area').textContent = format(geometry.areaM2);
  setText('aspect-ratio', 'Aspect ratio {value}', {value: format(geometry.aspectRatio)});
  $('full-span').textContent = `${format(geometry.fullSpanM)} ${t('m')}`;
  $('taper-ratio').textContent = format(geometry.taperRatio, 3);
  const structure = result.structure;
  structure?.parameters.enabled
    ? setText('structure-summary', 'NX structure: 4 spar webs · {count} ribs · actual pitch {pitch} m. Geometry only; I remains prescribed.', {count: structure.ribStationsM.length, pitch: format(structure.actualRibPitchM, 3)})
    : setText('structure-summary', 'NX structure disabled · Wing envelope only');
  if (!result.airfoil) throw new Error('Rebuild and restart the Java application to enable airfoil geometry.');
  const profile = result.airfoil;
  $('airfoil-label').textContent = `NACA 00xx · t/c = ${format(profile.thicknessRatio * 100)}%`;
  $('airfoil-view').innerHTML = `<line x1="60" x2="700" y1="90" y2="90" stroke="#b2c5cf" stroke-dasharray="4 4"/><path d="${profile.contour.map((p, i) => `${i ? 'L' : 'M'}${60 + p.xOverChord * 640},${90 - p.zOverChord * 640}`).join(' ')}Z" fill="#d5eeea" stroke="#168c73" stroke-width="2"/>`;
  renderStation();
}

function renderStation() {
  if (!result) return;
  const fraction = Number($('station').value) / 100;
  const index = Math.round(fraction * (result.sections.length - 1));
  const section = result.sections[index];
  $('station-position').textContent = `x = ${format(section.positionM)} ${t('m')} / ${format(result.beam.semiSpanM)} ${t('m')}`;
  $('station').setAttribute('aria-valuetext', t('{value} metres from the root', {value: format(section.positionM)}));
  $('station-shear').textContent = `${format(section.shearN / 1000)} ${t('kN')}`;
  $('station-moment').textContent = `${format(section.bendingMomentNm / 1000)} ${t('kN·m')}`;
  $('station-deflection').textContent = `${format(section.deflectionM * 1000)} ${t('mm')}`;
  drawPlanform(fraction);
  drawPlot('shear-plot', 'shearN', .001, '#248e96', index);
  drawPlot('moment-plot', 'bendingMomentNm', .001, '#6477b8', index);
  drawPlot('deflection-plot', 'deflectionM', 1000, '#168c73', index);
}

function drawPlanform(fraction) {
  const g = result.geometry;
  const scale = Math.min(628 / g.fullSpanM, 120 / Math.max(g.rootChordM, g.tipChordM));
  const semiSpan = g.semiSpanM * scale;
  const left = 380 - semiSpan, right = 380 + semiSpan;
  const rootHeight = g.rootChordM * scale;
  const tipHeight = g.tipChordM * scale;
  const tipOffset = .25 * (rootHeight - tipHeight);
  const rootLead = 45 - Math.min(0, tipOffset), tipLead = rootLead + tipOffset;
  let ribs = '';
  if (result.structure?.parameters.enabled) {
    for (const station of result.structure.ribStationsM) {
      const f = Math.abs(station) / g.semiSpanM;
      const x = 380 + station / g.semiSpanM * semiSpan;
      ribs += `<line x1="${x}" y1="${rootLead + f*tipOffset}" x2="${x}" y2="${rootLead + f*tipOffset + rootHeight + f * (tipHeight - rootHeight)}" stroke="#5d9fa1" stroke-opacity=".7"/>`;
    }
    for (const ratio of [result.structure.parameters.frontSparRatio, result.structure.parameters.rearSparRatio]) {
      ribs += `<path d="M${left} ${tipLead + tipHeight*ratio}L380 ${rootLead + rootHeight*ratio}L${right} ${tipLead + tipHeight*ratio}" fill="none" stroke="#bf8035" stroke-width="2"/>`;
    }
  }
  const stationX = 380 + semiSpan * fraction;
  const stationHeight = rootHeight + fraction * (tipHeight - rootHeight);
  const svg = $('planform');
  svg.setAttribute('aria-label', t('Symmetric trapezoidal wing, full span {span} metres, selected station {station} metres from root. Quarter-chord sweep zero degrees. Planform display only.', {span: format(g.fullSpanM), station: format(fraction*g.semiSpanM)}));
  svg.innerHTML = `<defs><linearGradient id="wing-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8e3df" stop-opacity=".65"/><stop offset="1" stop-color="#dcefeb" stop-opacity=".55"/></linearGradient></defs>
    <path d="M${left} ${tipLead}L380 ${rootLead} ${right} ${tipLead}V${tipLead + tipHeight}L380 ${rootLead + rootHeight} ${left} ${tipLead + tipHeight}Z" fill="url(#wing-fill)" stroke="#298e91" stroke-width="1.8"/>
    <line x1="${left}" x2="${right}" y1="${rootLead + .25*rootHeight}" y2="${rootLead + .25*rootHeight}" stroke="#6279a6" stroke-dasharray="5 5"/><title>${t('Quarter-chord sweep: 0 degrees')}</title>${ribs}<line x1="380" x2="380" y1="31" y2="${rootLead + 14 + rootHeight}" stroke="#315c6b" stroke-dasharray="4 4"/>
    <text x="380" y="23" text-anchor="middle" fill="#587684" font-size="12">${t('ROOT / FIXED SUPPORT')}</text>
    <line x1="${stationX}" x2="${stationX}" y1="${rootLead + fraction*tipOffset - 3}" y2="${rootLead + fraction*tipOffset + stationHeight + 3}" stroke="#087e83" stroke-width="3"/>
    <circle cx="${stationX}" cy="${rootLead + fraction*tipOffset}" r="4" fill="#087e83" stroke="white" stroke-width="2"/>
    <line x1="${left}" x2="${right}" y1="201" y2="201" stroke="#b2c5cf"/>
    <path d="M${left} 196v10M${right} 196v10" stroke="#a8bfca"/>
    <rect x="313" y="190" width="134" height="23" rx="4" fill="#f8fafb"/>
    <text x="380" y="206" text-anchor="middle" fill="#597984" font-size="13">${t('{value} m full span', {value: format(g.fullSpanM)})}</text>`;
}

function drawPlot(id, key, factor, color, index) {
  const values = result.sections.map(s => s[key] * factor);
  let low = Math.min(0, ...values), high = Math.max(0, ...values);
  if (low === high) { low = -1; high = 1; }
  else { const padding = (high - low) * .1; low -= padding; high += padding; }
  const x = v => 49 + v / result.beam.semiSpanM * 293;
  const y = v => 24 + (high - v) / (high - low) * 144;
  const points = result.sections.map((s, i) => `${x(s.positionM)},${y(values[i])}`);
  const selected = result.sections[index];
  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const value = low + (high - low) * i / 4;
    grid += `<line x1="49" x2="342" y1="${y(value)}" y2="${y(value)}" stroke="#e9eff2"/><text x="41" y="${y(value) + 4}" text-anchor="end" font-size="11" fill="#8296a1">${compact(value)}</text>`;
  }
  for (let i = 0; i <= 2; i++) {
    const position = result.beam.semiSpanM * i / 2;
    grid += `<text x="${x(position)}" y="190" text-anchor="middle" font-size="11" fill="#8296a1">${compact(position)}</text>`;
  }
  $(id).innerHTML = `${grid}<text x="342" y="205" text-anchor="end" font-size="10" fill="#8ba0aa">${t('x / m')}</text>
    <path d="M${x(0)},${y(0)} L${points.join(' L')} L${x(result.beam.semiSpanM)},${y(0)}Z" fill="${color}" fill-opacity=".07"/>
    <line x1="49" x2="342" y1="${y(0)}" y2="${y(0)}" stroke="#bccdd5"/>
    <polyline points="${points.join(' ')}" fill="none" stroke="${color}" stroke-width="2.3" stroke-linejoin="round"/>
    <line x1="${x(selected.positionM)}" x2="${x(selected.positionM)}" y1="24" y2="168" stroke="${color}" stroke-dasharray="3 4" opacity=".55"/>
    <circle cx="${x(selected.positionM)}" cy="${y(values[index])}" r="4" fill="${color}" stroke="white" stroke-width="2"/>`;
}

function download(name, content, type) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = document.createElement('a'); link.href = url; link.download = name; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

form.addEventListener('submit', event => { event.preventDefault(); analyze(); });
for (const name of inputNames) $(name).addEventListener('input', () => { clearErrors(); localizeValidation(form); setDirty(); });
$('structureEnabled').addEventListener('change', () => { clearErrors(); setDirty(); });
$('station').addEventListener('input', renderStation);
$('reset-button').addEventListener('click', () => { fillInputs(defaults); $('station').value = '50'; setDirty(); analyze(); });
$('export-json').addEventListener('click', () => {
  if (!result || dirty) return;
  download('airframe-project.json', JSON.stringify({ type: 'airframe-project', schemaVersion: 1, units: 'SI', parameters, result }, null, 2), 'application/json');
});
$('export-csv').addEventListener('click', () => {
  if (!result || dirty) return;
  const rows = result.sections.map(s => [s.positionM, s.shearN, s.bendingMomentNm, s.deflectionM].join(','));
  download('wing-response.csv', 'x_m,shear_N,bending_moment_Nm,deflection_m\n' + rows.join('\n') + '\n', 'text/csv;charset=utf-8');
});
$('import-button').addEventListener('click', () => $('import-file').click());
$('import-file').addEventListener('change', async event => {
  const file = event.target.files[0]; if (!file) return;
  try {
    if (file.size > 128 * 1024) throw new Error('Choose a project JSON file smaller than 128 KB.');
    let project;
    try { project = JSON.parse(await file.text()); } catch { throw new Error('The file is not valid JSON.'); }
    if (project.type !== 'airframe-project' || project.schemaVersion !== 1 || project.units !== 'SI' || !project.parameters) throw new Error('This is not a supported Airframe project file (schema 1, SI units).');
    const p = supportedParameters(project.parameters);
    if (!validParameters(p)) throw new Error('The project contains missing or invalid parameters.');
    fillInputs(p); setDirty(); await analyze();
  } catch (error) { showError(error.message); }
  finally { event.target.value = ''; }
});

try {
  const saved = JSON.parse(localStorage.getItem('airframe.parameters.v1'));
  if (saved) {
    const p = supportedParameters(saved);
    if (validParameters(p)) fillInputs(p);
  }
} catch { fillInputs(defaults); }
initLanguage(() => { localizeValidation(form); if (result?.airfoil) render(); });
analyze();
