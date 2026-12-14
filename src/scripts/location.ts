// Ubicación: al pasar el cursor por una fila de los tiempos, el mapa enciende lo suyo (sus lugares o su vía) y
// atenúa lo demás; al pasar por un lugar del mapa, se enciende su fila. Con el dedo no hace falta: los nombres
// ya están escritos en el mapa.
export function initLocation() {
  const map = document.querySelector<HTMLElement>('[data-map]');
  if (!map) return;
  const rows = [...document.querySelectorAll<HTMLElement>('[data-dest-row]')];
  const marks = [...map.querySelectorAll<HTMLElement>('[data-dest]')];
  const vias = [...map.querySelectorAll<SVGElement>('[data-via]')];
  // Las universidades no están en el mapa: su fila se enciende, pero el mapa no se atenúa por nada.
  const drawn = new Set([...marks.map((m) => m.dataset.dest), ...vias.map((v) => v.dataset.via)]);
  const set = (dest: string | null) => {
    if (dest && drawn.has(dest)) map.dataset.active = dest;
    else delete map.dataset.active;
    for (const r of rows) r.dataset.on = String(r.dataset.destRow === dest);
    for (const m of marks) m.dataset.on = String(m.dataset.dest === dest);
    for (const v of vias) v.dataset.on = String(v.dataset.via === dest);
  };
  for (const el of [...rows, ...marks]) {
    const dest = el.dataset.destRow ?? el.dataset.dest ?? null;
    el.addEventListener('pointerenter', (e) => e.pointerType === 'mouse' && set(dest));
    el.addEventListener('pointerleave', (e) => e.pointerType === 'mouse' && set(null));
  }
}
