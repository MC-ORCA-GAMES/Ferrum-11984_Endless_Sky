const {JSDOM, VirtualConsole} = require('jsdom');
const ES = require('eventsource');
const EventSourceCls = ES.EventSource || ES;
const base = process.argv[2];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = [], errors = [];
const ok = (c, m) => { out.push((c ? "  [ok] " : "  [FEHLER] ") + m); if (!c) errors.push(m); };
(async () => {
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => errors.push('JS-Fehler: ' + (e.detail && e.detail.stack || e.message)));
  vc.on('error', (...a) => errors.push('console.error: ' + a.join(' ')));
  const html = await (await fetch(base)).text();
  const dom = new JSDOM(html, {url: base, runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w){
      w.HTMLCanvasElement.prototype.getContext = () => new Proxy({}, {
        get: (t, k) => (k === 'createLinearGradient' || k === 'createRadialGradient') ? () => ({addColorStop(){}}) : () => {},
        set: () => true });
      w.fetch = (u, o) => fetch(new URL(u, base), o);
      w.EventSource = class extends EventSourceCls { constructor(u){ super(new URL(u, base).href); } };
      if (!w.matchMedia) w.matchMedia = () => ({matches: false});
      w.navigator.clipboard = {writeText: async () => {}};
    }});
  const w = dom.window, d = w.document, $ = s => d.querySelector(s), txt = s => ($(s) ? $(s).textContent.trim() : "<fehlt>");
  const click = s => { const e = $(s); if (!e) throw new Error("kein Element " + s); e.dispatchEvent(new w.MouseEvent('click', {bubbles: true})); };
  await sleep(2500);
  out.push("Start: Kopf=" + txt('#headline') + " | main=" + txt('#t-main') + " / " + txt('#s-main'));
  ok(txt('#t-main') === "INSTALLIEREN", "Hauptknopf heisst INSTALLIEREN");
  ok(/Teile|MB|laden/.test(txt('#s-main')), "Unterzeile zeigt Downloadgroesse: " + txt('#s-main'));
  ok($('#b-start').disabled, "STARTEN ist gesperrt (nichts installiert)");
  ok($('#b-verify').disabled, "PRUEFEN ist gesperrt");
  ok(/online/.test(txt('#c-server b')), "Chip SERVER: " + txt('#c-server b'));
  ok(/headline/.test('headline') && txt('#headline').length > 5, "Ueberschrift getippt: " + txt('#headline'));
  ok(!$('#drop') , "kein Zip-Ablegen-Feld im Spieler-Fenster");
  // Dialog
  click('#b-main'); await sleep(400);
  ok($('#card').classList.contains('on'), "Dialog INSTALLIEREN geoeffnet: " + txt('#ctitle'));
  ok(/Ordner/.test(txt('#cbody')) && /Download/.test(txt('#cbody')), "Dialog nennt Ordner und Download");
  const btns = [...d.querySelectorAll('#cfoot button')];
  ok(btns.length === 2, "Dialog hat 2 Knoepfe: " + btns.map(b => b.textContent.trim()).join(' / '));
  btns[0].click(); await sleep(200);
  ok(!$('#card').classList.contains('on'), "ABBRECHEN schliesst den Dialog");
  // Installieren
  click('#b-main'); await sleep(300);
  [...d.querySelectorAll('#cfoot button')][1].click();
  await sleep(400);
  ok(txt('#ttitle').length > 0 && !$('#steps').classList.contains('off'), "Aufgabenansicht aktiv: " + txt('#ttitle'));
  let tries = 0; while (!/FERTIG|FEHLER/.test(txt('#ttitle')) && tries++ < 120) await sleep(500);
  ok(/FERTIG/.test(txt('#ttitle')), "Installation fertig: " + txt('#ttitle') + " / " + txt('#tstage'));
  ok(d.querySelectorAll('#log div').length > 3, "Protokoll hat " + d.querySelectorAll('#log div').length + " Zeilen");
  const tb = [...d.querySelectorAll('#tbtns button')].map(b => b.textContent.trim());
  ok(tb.includes('ZURÜCK') && tb.includes('SPIEL STARTEN') && !tb.some(t => /EXE/.test(t)), "Knoepfe nach Fertig: " + tb.join(' / '));
  [...d.querySelectorAll('#tbtns button')].find(b => /ZURÜCK/.test(b.textContent)).click();
  await sleep(1200);
  ok(!$('#b-start').disabled, "STARTEN ist jetzt frei");
  ok(txt('#t-main') === "AKTUELL", "Hauptknopf heisst AKTUELL: " + txt('#t-main'));
  ok(!$('#b-verify').disabled, "PRUEFEN ist frei");
  ok(/installiert/.test(txt('#c-game b')), "Chip SPIEL: " + txt('#c-game b'));
  // Pruefen
  click('#b-verify'); await sleep(300);
  tries = 0; while (!/FERTIG|FEHLER/.test(txt('#ttitle')) && tries++ < 60) await sleep(500);
  ok(/FERTIG/.test(txt('#ttitle')), "PRUEFEN fertig: " + txt('#ttitle'));
  [...d.querySelectorAll('#tbtns button')].find(b => /ZURÜCK/.test(b.textContent)).click(); await sleep(800);
  // Schalter
  const before = $('#sw-check').classList.contains('on'); click('#sw-check'); await sleep(400);
  ok($('#sw-check').classList.contains('on') !== before, "Schalter 'Updates suchen' schaltet um");
  click('#sw-close'); await sleep(300);
  // Spiel starten
  click('#b-start'); await sleep(3500);
  ok(/VIEL SPASS|STARTET/.test(txt('#headline')) || $('#gone').classList.contains('on') , "Spielstart gemeldet: " + txt('#headline'));
  // Entfernen-Dialog
  click('[data-act="uninstall"]'); await sleep(400);
  ok($('#card').classList.contains('on') && /ENTFERNEN/.test(txt('#ctitle')), "Dialog ENTFERNEN: " + txt('#ctitle'));
  console.log(out.join("\n"));
  console.log(errors.length ? "\n" + errors.length + " PROBLEME:\n - " + errors.join("\n - ") : "\nUI OK, keine JS-Fehler");
  process.exit(errors.length ? 1 : 0);
})().catch(e => { console.log(out.join("\n")); console.log("ABBRUCH: " + e.stack); process.exit(2); });
