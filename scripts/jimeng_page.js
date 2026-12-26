// Helpers for the 即梦 page (即梦 / Jimeng web app). Paste into javascript_tool after every navigation; they are lost on reload.
// Upload: `find` the input "cc files", fill it with file_upload, click 「+」, then ccTile(), wait 4 s, close the panel.
const i = document.createElement('input'); i.type = 'file'; i.multiple = true; i.id = 'cc-files'; i.setAttribute('aria-label', 'cc files');
i.style.cssText = 'position:fixed;bottom:0;left:0;opacity:0.01;width:20px;height:10px;z-index:99999'; document.body.appendChild(i);
window.showOpenFilePicker = async () => [...document.getElementById('cc-files').files].map(f => ({kind: 'file', name: f.name, getFile: async () => f}));
window.ccTile = (label = '上传素材') => { const e = [...document.querySelectorAll('*')].find(e => !e.children.length && e.textContent.trim() === label && e.getBoundingClientRect().width > 0); e.click(); return label; };
// Replace the whole prompt. Click in the prompt box first: the page has two editors. Throws if the text did not arrive whole.
window.ccPaste = async t => {
  const e = [...document.querySelectorAll('.tiptap')].find(x => x.classList.contains('ProseMirror-focused')) || document.querySelector('.tiptap'); e.focus();
  const s = getSelection(), r = document.createRange(); r.selectNodeContents(e); s.removeAllRanges(); s.addRange(r); await new Promise(r => setTimeout(r, 250));
  const d = new DataTransfer(); d.setData('text/plain', t); e.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true}));
  await new Promise(r => setTimeout(r, 1200)); const n = x => x.replace(/\s/g, ''), q = n(e.innerText);
  if (n(t).length !== q.length) throw new Error(`${n(t).length} sent, ${q.length} in the box`); return [q.length, q.slice(0, 30), q.slice(-20)]; };
// Contact sheet of the finished clip on top of the page, before any download: await ccSheet([0.2, 0.6, ...], columns, cell width, [x, y, w, h] crop). Then screenshot.
window.ccSheet = async (times, cols, w, crop = [0, 0, 720, 1280]) => {
  let c = document.getElementById('cc-sheet'); if (!c) { c = document.createElement('canvas'); c.id = 'cc-sheet'; c.style.cssText = 'position:fixed;left:230px;top:0;z-index:99999;background:#000'; document.body.appendChild(c); }
  if (!window.ccV) { const src = [...document.querySelectorAll('video')].find(v => v.duration > 4), v = document.createElement('video'); v.muted = true; v.src = src.currentSrc || src.src;
    await new Promise((r, j) => { v.onloadeddata = r; v.onerror = () => j(new Error('load')); v.load(); }); window.ccV = v; }
  const v = window.ccV, [sx, sy, sw, sh] = crop, h = Math.round(w*sh/sw); c.width = cols*w; c.height = Math.ceil(times.length/cols)*h; const x = c.getContext('2d');
  for (let k = 0; k < times.length; k++) { v.currentTime = times[k]; await new Promise(r => { v.onseeked = r; }); await new Promise(r => setTimeout(r, 60));
    const X = (k%cols)*w, Y = Math.floor(k/cols)*h; x.drawImage(v, sx, sy, sw, sh, X, Y, w, h); x.fillStyle = 'yellow'; x.font = '12px sans-serif'; x.fillText(times[k].toFixed(1), X+4, Y+14); }
  return [c.width, c.height]; };
'ready';
