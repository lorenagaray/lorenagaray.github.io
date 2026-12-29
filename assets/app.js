// Mensaje de WhatsApp: arma el texto con el proyecto, el lote (si lo escribieron)
// y el origen de la visita (?o=volante en el QR del volante).
(function () {
  let origen = new URLSearchParams(location.search).get('o');
  try {
    if (origen) sessionStorage.setItem('origen', origen);
    else origen = sessionStorage.getItem('origen');
  } catch (e) {}
  const etiqueta = !origen ? '' : origen.startsWith('volante')
    ? ' (Vi el volante' + (origen.length > 8 ? ' ' + origen.slice(8).replace(/-/g, ' ') : '') + ')'
    : ' (' + origen + ')';

  const ctas = document.querySelectorAll('a[data-msg]');
  const campoLote = document.querySelector('[data-lote]');

  function actualizar() {
    const lote = campoLote ? campoLote.value.trim() : '';
    ctas.forEach(a => {
      let texto = a.dataset.msg;
      if (lote) texto += ' ' + (campoLote.dataset.prefijo || 'Consulto por:') + ' ' + lote + '.';
      texto += etiqueta;
      a.href = a.href.split('?text=')[0] + '?text=' + encodeURIComponent(texto);
    });
  }
  if (campoLote) campoLote.addEventListener('input', actualizar);
  actualizar();
})();

// Catálogo: filtro por departamento (zonas y proyectos) y orden por cuota.
(function () {
  const chips = document.querySelectorAll('.chip');
  const listas = document.querySelectorAll('[data-filtrable]');
  if (!chips.length) return;
  const proyectos = document.querySelector('[data-catalogo]');
  const original = proyectos ? Array.from(proyectos.children) : [];
  const vacio = document.querySelector('.vacio');
  const orden = document.getElementById('orden');

  function aplicar() {
    const depto = document.querySelector('.chip.activo')?.dataset.depto || '';
    listas.forEach(l => Array.from(l.children).forEach(t => { t.hidden = !!depto && t.dataset.depto !== depto; }));
    if (proyectos) {
      if (vacio) vacio.hidden = original.some(t => !t.hidden);
      const lista = orden && orden.value === 'cuota'
        ? original.slice().sort((a, b) => (+a.dataset.cuota || Infinity) - (+b.dataset.cuota || Infinity))
        : original;
      lista.forEach(t => proyectos.appendChild(t));
    }
  }
  chips.forEach(c => c.addEventListener('click', () => {
    chips.forEach(x => { x.classList.toggle('activo', x === c); x.setAttribute('aria-pressed', x === c); });
    aplicar();
  }));
  if (orden) orden.addEventListener('change', aplicar);
})();
