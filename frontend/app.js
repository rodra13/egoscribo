const I18N = {
  es: {
    subtitle: 'Escribe rap. Análisis de sílabas y rimas en tiempo real.',
    placeholder: 'Escribe tu letra aquí…\n\nUsa [Estrofa], [Estribillo] o [Puente] para marcar secciones.',
    hint: 'Las terminaciones subrayadas riman entre sí dentro de la misma estrofa. Los números de la izquierda son las sílabas de cada verso. Haz clic en una figura para ir a su verso.',
    footer: '© 2026 ErgoScribo · Licencia MIT · Hecho con ❤ entre 🇪🇸 y 🇳🇿 por ',
    lang: 'Idioma', syllables: 'sílabas', exportLabel: 'Exportar:', notice: '',
    title: 'Título', save: 'Guardar', open: 'Abrir', del: 'Borrar', new: 'Nuevo',
    saved: 'Guardado ✓', confirmDelete: '¿Borrar esta canción?', untitled: 'sin-titulo',
    rimas: 'Rimas', figuras: 'Figuras', rimasPara: 'Rimas para', noRimas: 'Sin rimas en el diccionario',
    noFiguras: 'Sin figuras detectadas', consonante: 'Consonante', asonante: 'Asonante',
    loadAudio: 'Cargar audio', play: 'Reproducir', pause: 'Pausa', repeat: 'Repetir',
    back30: 'Retroceder 30 segundos', audioTooBig: 'Audio demasiado grande (máx 20 MB)',
    figClick: 'clic para ir al verso',
    beats4: '4 tiempos', beats8: '8 tiempos', beats16: '16 tiempos',
    beatsTitle: 'Tiempos por compás', bpmTitle: 'BPM de la instrumental',
    tapTitle: 'TAP al ritmo para calcular el BPM', barInfoTitle: 'Compás actual',
    notas: '📓 Notas', notasTitle: 'Bloc de notas', nuevaCarpeta: '📁 Nueva carpeta',
    nuevaNota: '📄 Nueva nota', importar: '📥 Importar', cerrar: 'Cerrar',
    noNotas: 'Sin notas todavía', nombreCarpeta: 'Nombre de la carpeta',
    nombreNota: 'Nombre de la nota', borrarNota: 'Borrar nota', borrarCarpeta: 'Borrar carpeta',
    tildes: 'Sugerencias gramaticales', sinTildes: 'Sin sugerencias', aplicarTilde: 'Aplicar sugerencia', exportarZip: '⬇️ Exportar .zip', renombrar: 'Renombrar', nuevaVersion: 'disponible',
    beats4: '4 tiempos', beats8: '8 tiempos', beats16: '16 tiempos',
    beatsTitle: 'Tiempos por compás', bpmTitle: 'BPM de la instrumental',
    tapTitle: 'TAP al ritmo para calcular el BPM', barInfoTitle: 'Compás actual'
  },
  en: {
    subtitle: 'Write rap lyrics. Real-time syllable and rhyme analysis.',
    placeholder: 'Write your lyrics here…\n\nUse [Verse], [Chorus] or [Bridge] to mark sections.',
    hint: 'Underlined endings rhyme with each other within the same stanza. The numbers on the left are the syllable count of each line. Click a figure to jump to its line.',
    footer: '© 2026 ErgoScribo · MIT License · Made with ❤ between 🇪🇸 and 🇳🇿 by ',
    lang: 'Language', syllables: 'syllables', exportLabel: 'Export:',
    notice: '',
    title: 'Title', save: 'Save', open: 'Open', del: 'Delete', new: 'New',
    saved: 'Saved ✓', confirmDelete: 'Delete this song?', untitled: 'untitled',
    rimas: 'Rhymes', figuras: 'Literary devices', rimasPara: 'Rhymes for', noRimas: 'No rhymes in the dictionary',
    noFiguras: 'No literary devices detected', consonante: 'Consonant', asonante: 'Assonant',
    loadAudio: 'Load audio', play: 'Play', pause: 'Pause', repeat: 'Repeat',
    back30: 'Rewind 30 seconds', audioTooBig: 'Audio too big (max 20 MB)',
    figClick: 'click to jump to the line',
    beats4: '4 beats', beats8: '8 beats', beats16: '16 beats',
    beatsTitle: 'Beats per bar', bpmTitle: 'Instrumental BPM',
    tapTitle: 'Tap along to calculate the BPM', barInfoTitle: 'Current bar',
    notas: '📓 Notes', notasTitle: 'Notebook', nuevaCarpeta: '📁 New folder',
    nuevaNota: '📄 New note', importar: '📥 Import', cerrar: 'Close',
    noNotas: 'No notes yet', nombreCarpeta: 'Folder name',
    nombreNota: 'Note name', borrarNota: 'Delete note', borrarCarpeta: 'Delete folder',
    tildes: 'Grammar suggestions', sinTildes: 'No suggestions', aplicarTilde: 'Apply suggestion', exportarZip: '⬇️ Export .zip', renombrar: 'Rename', nuevaVersion: 'available',
    beats4: '4 beats', beats8: '8 beats', beats16: '16 beats',
    beatsTitle: 'Beats per bar', bpmTitle: 'Instrumental BPM',
    tapTitle: 'Tap along to calculate the BPM', barInfoTitle: 'Current bar'
  }
};
const PALETA = ['#f28b82','#81c995','#8ab4f8','#fdd663','#d7aefb','#78d9ec','#ffb3c6','#a8e6a3','#f4b183','#c6a7ff'];
const els = {
  lang: document.getElementById('lang'), langLabel: document.getElementById('lang-label'),
  subtitle: document.getElementById('subtitle'), version: document.getElementById('version'), notice: document.getElementById('notice'),
  exportLabel: document.getElementById('export-label'), editor: document.getElementById('editor'),
  gutter: document.getElementById('gutter'), backdrop: document.getElementById('backdrop'),
  hint: document.getElementById('hint'), footer: document.getElementById('footer'),
  titulo: document.getElementById('titulo'),
  estado: document.getElementById('estado'), btnSave: document.getElementById('btn-guardar'),
  btnNotas: document.getElementById('btn-notas'), btnNew: document.getElementById('btn-nuevo'), rimasTitle: document.getElementById('rimas-title'),
  figurasTitle: document.getElementById('figuras-title'), rimasContent: document.getElementById('rimas-content'),
  figurasContent: document.getElementById('figuras-content'),
  btnAudio: document.getElementById('btn-audio'), audioFile: document.getElementById('audio-file'),
  btnPlay: document.getElementById('btn-play'), iconPlay: document.getElementById('icon-play'),
  iconPause: document.getElementById('icon-pause'), btnBack: document.getElementById('btn-back'),
  btnRepeat: document.getElementById('btn-repeat'), audioName: document.getElementById('audio-name'),
  audioTime: document.getElementById('audio-time'), audioSeek: document.getElementById('audio-seek'),
  audio: document.getElementById('audio'),
  bpm: document.getElementById('bpm'), beats: document.getElementById('beats'),
  btnTap: document.getElementById('btn-tap'), barInfo: document.getElementById('bar-info'),
  cajas: document.getElementById('cajas'),
  notasModal: document.getElementById('notas-modal'), notasTitle: document.getElementById('notas-title'),
  btnNotasCerrar: document.getElementById('btn-notas-cerrar'),
  btnCarpeta: document.getElementById('btn-carpeta'), btnNota: document.getElementById('btn-nota'),
  btnImportar: document.getElementById('btn-importar'), importMd: document.getElementById('import-md'),
  notasTree: document.getElementById('notas-tree'),
  tildesTitle: document.getElementById('tildes-title'), tildesContent: document.getElementById('tildes-content'),
  btnExportar: document.getElementById('btn-exportar')
};
let currentLang = localStorage.getItem('ergoscribo.lang') || 'es';
let timer = null; let diccionario = null; let analisisActual = null; let audioUrl = null; let tapTimes = [];
let cajas = { beats: null, windowStart: null, cells: [], labels: [] };
let notaActual = null;
const MAX_AUDIO = 20 * 1024 * 1024;
function t(key) { return I18N[currentLang][key]; }
function applyLang() {
  document.documentElement.lang = currentLang === 'en' ? 'en-GB' : 'es';
  els.lang.value = currentLang; els.langLabel.textContent = t('lang');
  els.subtitle.textContent = t('subtitle'); els.notice.textContent = t('notice');
  els.exportLabel.textContent = t('exportLabel'); els.editor.placeholder = t('placeholder');
  els.hint.textContent = t('hint'); els.footer.innerHTML = escapeHtml(t('footer')) + '<a href="https://github.com/rodra13" target="_blank" rel="noopener">Rodra</a>';
  els.titulo.placeholder = t('title'); els.btnSave.textContent = t('save');
  els.btnNew.textContent = t('new');
  els.rimasTitle.textContent = t('rimas'); els.figurasTitle.textContent = t('figuras');
  els.btnAudio.title = t('loadAudio'); els.btnAudio.setAttribute('aria-label', t('loadAudio'));
  els.btnBack.title = t('back30'); els.btnBack.setAttribute('aria-label', t('back30'));
  els.btnRepeat.title = t('repeat'); els.btnRepeat.setAttribute('aria-label', t('repeat'));
  els.beats.options[0].textContent = t('beats4');
  els.beats.options[1].textContent = t('beats8');
  els.beats.options[2].textContent = t('beats16');
  els.beats.title = t('beatsTitle');
  els.bpm.title = t('bpmTitle');
  els.btnTap.title = t('tapTitle');
  els.barInfo.title = t('barInfoTitle');
  els.btnNotas.textContent = t('notas');
  els.notasTitle.textContent = t('notasTitle');
  els.btnNotasCerrar.setAttribute('aria-label', t('cerrar'));
  els.btnCarpeta.textContent = t('nuevaCarpeta');
  els.btnNota.textContent = t('nuevaNota');
  els.btnImportar.textContent = t('importar');
  els.tildesTitle.textContent = t('tildes');
  els.btnExportar.textContent = t('exportarZip');
  els.beats.options[0].textContent = t('beats4');
  els.beats.options[1].textContent = t('beats8');
  els.beats.options[2].textContent = t('beats16');
  els.beats.title = t('beatsTitle');
  els.bpm.title = t('bpmTitle');
  els.btnTap.title = t('tapTitle');
  els.barInfo.title = t('barInfoTitle');
  actualizarBotonPlay();
  actualizarRimas(); renderFiguras(analisisActual ? analisisActual.figuras : []);
}
function actualizarBotonPlay() {
  const playing = !els.audio.paused;
  els.iconPlay.hidden = playing;
  els.iconPause.hidden = !playing;
  els.btnPlay.classList.toggle('active', playing);
  els.btnPlay.title = playing ? t('pause') : t('play');
  els.btnPlay.setAttribute('aria-label', playing ? t('pause') : t('play'));
}
els.lang.addEventListener('change', () => { currentLang = els.lang.value; localStorage.setItem('ergoscribo.lang', currentLang); applyLang(); loadDictionary(); analyze(); });
function escapeHtml(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
function hexToRgba(hex, a) { const r = parseInt(hex.slice(1,3),16), g = parseInt(hex.slice(3,5),16), b = parseInt(hex.slice(5,7),16); return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')'; }
function loadDictionary() { fetch('/api/rimas_diccionario?idioma=' + encodeURIComponent(currentLang)).then(r => r.json()).then(d => { diccionario = d; actualizarRimas(); }).catch(() => {}); }
function analyze() {
  const texto = els.editor.value;
  fetch('/api/analizar_editor', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto: texto, idioma: currentLang }) })
    .then(r => r.json()).then(data => { if (texto === els.editor.value) render(data); }).catch(() => {});
}
function render(data) {
  analisisActual = data;
  const textLines = els.editor.value.split('\n'); const lines = data.lineas || [];
  const gparts = [];
  for (let i = 0; i < lines.length; i++) { const s = lines[i].silabas; if (s == null) gparts.push('<div class="gline"></div>'); else gparts.push('<div class="gline" title="' + s + ' ' + t('syllables') + '">' + s + '</div>'); }
  els.gutter.innerHTML = gparts.join('');
  const bparts = [];
  for (let i = 0; i < lines.length; i++) {
    if (i > 0) bparts.push('\n');
    const line = textLines[i] || ''; const info = lines[i];
    if (!info.palabras || info.palabras.length === 0) { bparts.push(escapeHtml(line)); continue; }
    let pos = 0;
    for (const w of info.palabras) {
      bparts.push(escapeHtml(line.slice(pos, w.inicio))); bparts.push(escapeHtml(line.slice(w.inicio, w.inicio_tonica)));
      const tail = escapeHtml(line.slice(w.inicio_tonica, w.fin));
      if (w.grupo >= 0) { const color = PALETA[w.grupo % PALETA.length]; bparts.push('<span class="rhyme" style="background:' + hexToRgba(color, 0.22) + ';text-decoration-color:' + color + '">' + tail + '</span>'); }
      else { bparts.push(tail); }
      pos = w.fin;
    }
    bparts.push(escapeHtml(line.slice(pos)));
  }
  els.backdrop.innerHTML = bparts.join(''); syncScroll();
  renderFiguras(data.figuras || []); renderTildes(data.tildes || []); actualizarRimas();
}
function irAVerso(lineIdx) {
  const lineas = els.editor.value.split('\n');
  let start = 0;
  for (let i = 0; i < lineIdx; i++) start += (lineas[i] || '').length + 1;
  const len = (lineas[lineIdx] || '').length;
  els.editor.focus();
  els.editor.setSelectionRange(start, start + len);
}
function renderFiguras(figuras) {
  els.figurasContent.textContent = '';
  if (!figuras || figuras.length === 0) { const p = document.createElement('p'); p.className = 'empty'; p.textContent = t('noFiguras'); els.figurasContent.appendChild(p); return; }
  const textLines = els.editor.value.split('\n');
  for (const f of figuras) {
    const div = document.createElement('div'); div.className = 'fig'; div.title = f.definicion + ' (' + t('figClick') + ')';
    div.addEventListener('click', () => irAVerso(f.versos[0]));
    const nombre = document.createElement('div'); nombre.className = 'nombre'; nombre.textContent = f.figura;
    const detalle = document.createElement('div'); detalle.className = 'detalle'; detalle.textContent = f.detalle;
    const verso = document.createElement('div'); verso.className = 'verso'; verso.textContent = '“' + ((textLines[f.versos[0]] || '').trim()) + '”';
    div.append(nombre, detalle, verso); els.figurasContent.appendChild(div);
  }
}
function renderTildes(tildes) {
  els.tildesContent.textContent = '';
  if (!tildes || tildes.length === 0) { const p = document.createElement('p'); p.className = 'empty'; p.textContent = t('sinTildes'); els.tildesContent.appendChild(p); return; }
  for (const s of tildes) {
    const div = document.createElement('div'); div.className = 'tilde'; div.title = t('aplicarTilde');
    const mal = document.createElement('span'); mal.className = 'mal'; mal.textContent = s.palabra;
    const flecha = document.createElement('span'); flecha.className = 'flecha'; flecha.textContent = ' → ';
    const bien = document.createElement('span'); bien.className = 'bien'; bien.textContent = s.sugerencia;
    div.append(mal, flecha, bien);
    div.addEventListener('click', () => aplicarTilde(s.inicio, s.fin, s.sugerencia));
    els.tildesContent.appendChild(div);
  }
}
function aplicarTilde(inicio, fin, sugerencia) {
  const antes = els.editor.value.slice(0, inicio);
  const despues = els.editor.value.slice(fin);
  els.editor.value = antes + sugerencia + despues;
  const pos = inicio + sugerencia.length;
  els.editor.focus();
  els.editor.setSelectionRange(pos, pos);
  analyze();
}
function actualizarRimas() {
  if (!diccionario || !analisisActual) return;
  els.rimasContent.textContent = '';
  const idx = lineaActual(); const info = analisisActual.lineas[idx];
  if (!info || !info.ultima) return;
  const wordEl = document.createElement('div'); wordEl.id = 'rimas-word'; wordEl.textContent = t('rimasPara') + ' «' + info.ultima + '»'; els.rimasContent.appendChild(wordEl);
  const cons = (diccionario.consonante[info.clave_cons] || []).filter(w => w !== info.ultima);
  if (cons.length === 0) { const p = document.createElement('p'); p.className = 'empty'; p.textContent = t('noRimas'); els.rimasContent.appendChild(p); return; }
  els.rimasContent.appendChild(grupoRima(t('consonante'), cons));
}
function grupoRima(label, words) {
  const g = document.createElement('div'); g.className = 'rima-group';
  const l = document.createElement('div'); l.className = 'label'; l.textContent = label; g.appendChild(l);
  for (const w of words.slice(0, 24)) { const chip = document.createElement('span'); chip.className = 'rima-chip'; chip.textContent = w; g.appendChild(chip); }
  return g;
}
function lineaActual() { const pos = els.editor.selectionStart; return els.editor.value.slice(0, pos).split('\n').length - 1; }
function syncScroll() { els.backdrop.scrollTop = els.editor.scrollTop; els.backdrop.scrollLeft = els.editor.scrollLeft; els.gutter.scrollTop = els.editor.scrollTop; }
function cargarArbol() {
  fetch('/api/tree').then(r => r.json()).then(data => renderArbol(data.tree || [])).catch(() => {});
}
function nodoDOM(n, base) {
  const div = document.createElement('div');
  if (n.type === 'folder') {
    const folderPath = base ? base + '/' + n.name : n.name;
    const head = document.createElement('div'); head.className = 'tree-item folder';
    const toggle = document.createElement('span'); toggle.className = 'tree-toggle'; toggle.textContent = '▸';
    const icono = document.createElement('span'); icono.className = 'tree-icon'; icono.textContent = '📁';
    const name = document.createElement('span'); name.className = 'tree-name'; name.textContent = n.name;
    const edit = document.createElement('button'); edit.className = 'tree-edit'; edit.textContent = '✏️'; edit.title = t('renombrar');
    const del = document.createElement('button'); del.className = 'tree-del'; del.textContent = '🗑'; del.title = t('borrarCarpeta');
    head.append(toggle, icono, name, edit, del);
    const kids = document.createElement('div'); kids.className = 'tree-children'; kids.hidden = true;
    head.addEventListener('click', () => { kids.hidden = !kids.hidden; toggle.textContent = kids.hidden ? '▸' : '▾'; });
    edit.addEventListener('click', (e) => { e.stopPropagation(); renameCarpeta(folderPath); });
    del.addEventListener('click', (e) => { e.stopPropagation(); if (confirm(t('confirmDelete'))) fetch('/api/folders?path=' + encodeURIComponent(folderPath), { method: 'DELETE' }).then(cargarArbol); });
    head.addEventListener('dragover', (e) => { e.preventDefault(); head.classList.add('drop'); });
    head.addEventListener('dragleave', () => head.classList.remove('drop'));
    head.addEventListener('drop', (e) => { e.preventDefault(); head.classList.remove('drop'); const from = e.dataTransfer.getData('text/plain'); if (from) moverNota(from, folderPath); });
    for (const c of (n.children || [])) kids.appendChild(nodoDOM(c, folderPath));
    div.append(head, kids);
  } else {
    const head = document.createElement('div'); head.className = 'tree-item note';
    head.draggable = true;
    const icono = document.createElement('span'); icono.className = 'tree-icon'; icono.textContent = '📄';
    const name = document.createElement('span'); name.className = 'tree-name'; name.textContent = n.name;
    const edit = document.createElement('button'); edit.className = 'tree-edit'; edit.textContent = '✏️'; edit.title = t('renombrar');
    const del = document.createElement('button'); del.className = 'tree-del'; del.textContent = '🗑'; del.title = t('borrarNota');
    head.append(icono, name, edit, del);
    head.addEventListener('click', () => abrirNota(n.path));
    head.addEventListener('dragstart', (e) => { e.dataTransfer.setData('text/plain', n.path); e.dataTransfer.effectAllowed = 'move'; });
    edit.addEventListener('click', (e) => { e.stopPropagation(); renameNota(n.path); });
    del.addEventListener('click', (e) => { e.stopPropagation(); if (confirm(t('confirmDelete'))) fetch('/api/notes?path=' + encodeURIComponent(n.path), { method: 'DELETE' }).then(cargarArbol); });
    div.append(head);
  }
  return div;
}
function moverNota(from, folderPath) {
  const nombre = from.split('/').pop();
  const to = folderPath ? folderPath + '/' + nombre : nombre;
  if (from === to) return;
  fetch('/api/notes/move', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ de: from, a: to }) }).then(cargarArbol);
}
function renameNota(path) {
  const actual = path.split('/').pop().replace(/\.md$/i, '');
  const nuevo = prompt(t('renombrar'), actual);
  if (!nuevo || nuevo === actual) return;
  const padre = path.split('/').slice(0, -1).join('/');
  const destino = (padre ? padre + '/' : '') + nuevo + '.md';
  fetch('/api/notes/move', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ de: path, a: destino }) }).then(cargarArbol);
}
function renameCarpeta(folderPath) {
  const segs = folderPath.split('/');
  const actual = segs[segs.length - 1];
  const nuevo = prompt(t('renombrar'), actual);
  if (!nuevo || nuevo === actual) return;
  const padre = segs.slice(0, -1).join('/');
  const destino = (padre ? padre + '/' : '') + nuevo;
  fetch('/api/folders/rename', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ de: folderPath, a: destino }) }).then(cargarArbol);
}
function renderArbol(nodos) {
  els.notasTree.textContent = '';
  if (!nodos.length) { const p = document.createElement('p'); p.className = 'empty'; p.textContent = t('noNotas'); els.notasTree.appendChild(p); return; }
  for (const n of nodos) els.notasTree.appendChild(nodoDOM(n, ''));
}
function abrirNotas() { els.notasModal.hidden = false; cargarArbol(); }
function cerrarNotas() { els.notasModal.hidden = true; }
function crearCarpeta() {
  const nombre = prompt(t('nombreCarpeta')); if (!nombre) return;
  fetch('/api/folders', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ path: nombre.trim() }) }).then(cargarArbol);
}
function crearNota() {
  const nombre = prompt(t('nombreNota')); if (!nombre) return;
  const path = nombre.trim().endsWith('.md') ? nombre.trim() : nombre.trim() + '.md';
  fetch('/api/notes', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ path: path, content: '' }) }).then(cargarArbol);
}
function abrirNota(path) {
  fetch('/api/notes?path=' + encodeURIComponent(path)).then(r => { if (!r.ok) throw new Error(); return r.json(); })
    .then(data => { els.editor.value = data.content || ''; els.titulo.value = data.name || ''; notaActual = data.path; analyze(); cerrarNotas(); }).catch(() => {});
}
function guardar() {
  let path = notaActual;
  if (!path) { const name = els.titulo.value.trim() || t('untitled'); path = name.endsWith('.md') ? name : name + '.md'; }
  fetch('/api/notes', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ path: path, content: els.editor.value }) })
    .then(r => r.json()).then(() => { notaActual = path; els.estado.textContent = t('saved'); setTimeout(() => { els.estado.textContent = ''; }, 2000); }).catch(() => {});
}
function nuevo() { els.editor.value = ''; els.titulo.value = ''; notaActual = null; analyze(); }
function importarMd() { els.importMd.click(); }
function togglePlay() { if (els.audio.paused) els.audio.play(); else els.audio.pause(); }
function retroceder30() { els.audio.currentTime = Math.max(0, els.audio.currentTime - 30); }
function toggleRepeat() {
  els.audio.loop = !els.audio.loop;
  els.btnRepeat.setAttribute('aria-pressed', String(els.audio.loop));
  els.btnRepeat.classList.toggle('active', els.audio.loop);
}
function fmtTiempo(s) { s = Math.floor(s || 0); const m = Math.floor(s / 60), sec = s % 60; return m + ':' + (sec < 10 ? '0' : '') + sec; }
function calcularBarra() {
  if (!els.audio.duration) { els.barInfo.textContent = ''; return; }
  const bpm = parseFloat(els.bpm.value) || 90;
  const beats = parseInt(els.beats.value, 10) || 4;
  const seg = els.audio.currentTime || 0;
  const total = seg * bpm / 60;
  const bar = Math.floor(total / beats) + 1;
  const beat = Math.floor(total % beats) + 1;
  els.barInfo.textContent = 'Compás ' + bar + ' · ' + beat + '/' + beats;
}
function renderCajas() {
  const start = cajas.windowStart || 1;
  const beats = cajas.beats || 4;
  els.cajas.textContent = '';
  cajas.cells = []; cajas.labels = [];
  for (let b = 0; b < 8; b++) {
    const num = start + b;
    const caja = document.createElement('div');
    caja.className = 'caja';
    caja.addEventListener('click', () => saltarACompas(num));
    const lab = document.createElement('span');
    lab.className = 'caja-label'; lab.textContent = num;
    const fila = document.createElement('div');
    fila.className = 'beats';
    for (let t = 1; t <= beats; t++) {
      const cell = document.createElement('span');
      cell.className = 'beat'; cell.dataset.bar = num; cell.dataset.beat = t;
      fila.appendChild(cell); cajas.cells.push(cell);
    }
    caja.append(lab, fila); cajas.labels.push(lab); els.cajas.appendChild(caja);
  }
}
function updateCajas() {
  const bpm = parseFloat(els.bpm.value) || 90;
  const beats = parseInt(els.beats.value, 10) || 4;
  const hasAudio = els.audio.duration > 0;
  const seg = hasAudio ? els.audio.currentTime : 0;
  const total = seg * bpm / 60;
  const bar = Math.floor(total / beats) + 1;
  const beat = Math.floor(total % beats) + 1;
  const windowStart = Math.floor((bar - 1) / 8) * 8 + 1;
  if (beats !== cajas.beats || windowStart !== cajas.windowStart) {
    cajas.beats = beats; cajas.windowStart = windowStart; renderCajas();
  }
  for (const c of cajas.cells) {
    c.classList.toggle('activo', hasAudio && Number(c.dataset.bar) === bar && Number(c.dataset.beat) === beat);
  }
  for (const l of cajas.labels) {
    l.classList.toggle('actual', hasAudio && Number(l.textContent) === bar);
  }
}
function saltarACompas(num) {
  if (!els.audio.duration) return;
  const bpm = parseFloat(els.bpm.value) || 90;
  const beats = parseInt(els.beats.value, 10) || 4;
  els.audio.currentTime = Math.min(els.audio.duration, (num - 1) * beats * 60 / bpm);
  updateCajas();
}

function tapTempo() {
  const now = performance.now();
  tapTimes.push(now);
  if (tapTimes.length > 8) tapTimes.shift();
  if (tapTimes.length >= 3) {
    const ints = [];
    for (let i = 1; i < tapTimes.length; i++) ints.push(tapTimes[i] - tapTimes[i-1]);
    const avg = ints.reduce((a,b) => a+b, 0) / ints.length;
    if (avg > 0) { const bpm = Math.round(60000 / avg); els.bpm.value = Math.min(220, Math.max(40, bpm)); calcularBarra(); updateCajas(); }
  }
}
function actualizarTiempo() {
  const d = els.audio.duration || 0; const c = els.audio.currentTime || 0;
  if (d > 0 && !els.audioSeek.disabled) { els.audioSeek.max = d; els.audioSeek.value = c; }
  const pct = d > 0 ? (c / d) * 100 : 0;
  els.audioSeek.style.background = 'linear-gradient(to right, var(--acento) ' + pct + '%, var(--borde) ' + pct + '%)';
  els.audioTime.textContent = fmtTiempo(c) + ' / ' + fmtTiempo(d);
  calcularBarra();
  updateCajas();
}
els.btnAudio.addEventListener('click', () => els.audioFile.click());
els.audioFile.addEventListener('change', (e) => {
  const file = e.target.files[0]; if (!file) return;
  if (file.size > MAX_AUDIO) { els.audioName.textContent = t('audioTooBig'); return; }
  if (audioUrl) URL.revokeObjectURL(audioUrl);
  audioUrl = URL.createObjectURL(file);
  els.audio.src = audioUrl;
  const nombre = file.name.replace(/\.[^.]*$/, '');
  els.audioName.textContent = nombre.length > 24 ? nombre.slice(0, 24) + '…' : nombre;
  els.btnPlay.disabled = false; els.btnBack.disabled = false; els.btnRepeat.disabled = false; els.audioSeek.disabled = false;
  els.audioTime.textContent = '0:00 / 0:00';
});
els.btnPlay.addEventListener('click', togglePlay);
els.btnBack.addEventListener('click', retroceder30);
els.btnRepeat.addEventListener('click', toggleRepeat);
els.audioSeek.addEventListener('input', () => { els.audio.currentTime = parseFloat(els.audioSeek.value); });
els.audio.addEventListener('timeupdate', actualizarTiempo);
els.audio.addEventListener('loadedmetadata', actualizarTiempo);
els.audio.addEventListener('play', actualizarBotonPlay);
els.audio.addEventListener('pause', actualizarBotonPlay);
els.bpm.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); calcularBarra(); updateCajas(); els.bpm.blur(); } });
els.beats.addEventListener('change', () => { calcularBarra(); updateCajas(); });
els.btnTap.addEventListener('click', tapTempo);
els.editor.addEventListener('scroll', () => { requestAnimationFrame(syncScroll); });
els.editor.addEventListener('click', actualizarRimas);
els.editor.addEventListener('keyup', actualizarRimas);
els.editor.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => { localStorage.setItem('ergoscribo.draft', els.editor.value); analyze(); }, 90); });
els.btnSave.addEventListener('click', guardar); els.btnNotas.addEventListener('click', abrirNotas); els.btnNew.addEventListener('click', nuevo);
els.btnNotasCerrar.addEventListener('click', cerrarNotas);
els.btnCarpeta.addEventListener('click', crearCarpeta);
els.btnNota.addEventListener('click', crearNota);
els.btnImportar.addEventListener('click', importarMd);
els.btnExportar.addEventListener('click', () => { window.location.href = '/api/notes/export'; });
els.importMd.addEventListener('change', (e) => {
  const file = e.target.files[0]; if (!file) return;
  const reader = new FileReader();
  reader.onload = () => { els.editor.value = String(reader.result || ''); els.titulo.value = file.name.replace(/\.md$/i, ''); notaActual = null; analyze(); cerrarNotas(); };
  reader.readAsText(file);
});
function nombreArchivo(ext) { return 'ergoscribo.' + ext; }
document.getElementById('btn-md').addEventListener('click', () => exportar.markdown(els.editor.value, nombreArchivo('md')));
document.getElementById('btn-pdf').addEventListener('click', () => exportar.pdf(els.editor.value));
document.getElementById('btn-txt').addEventListener('click', () => exportar.txt(els.editor.value, nombreArchivo('txt')));
document.getElementById('btn-docx').addEventListener('click', () => exportar.docx(els.editor.value, nombreArchivo('docx')));
function cargarVersion() {
  fetch('/api/version').then(r => r.json()).then(d => {
    const actual = d.current || '';
    els.version.textContent = 'v' + actual;
    fetch('https://api.github.com/repos/rodra13/ergoscribo/tags').then(r => r.json()).then(tags => {
      if (!tags || !tags.length) return;
      const latest = String(tags[0].name || '').replace(/^v/, '');
      if (latest && actual && latest !== actual) {
        const a = document.createElement('a');
        a.href = 'https://github.com/rodra13/ergoscribo/releases';
        a.target = '_blank'; a.rel = 'noopener';
        a.textContent = ' · v' + latest + ' ' + t('nuevaVersion');
        els.version.appendChild(a);
      }
    }).catch(() => {});
  }).catch(() => {});
}
(function init() {
  const draft = localStorage.getItem('ergoscribo.draft'); if (draft) els.editor.value = draft;
  applyLang(); loadDictionary(); analyze(); updateCajas(); cargarVersion();
})();
