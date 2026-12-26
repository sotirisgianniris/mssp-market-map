// Market map globe: monochrome halftone land, one point per country sized by qualified
// providers, arcs from Athens to the largest markets. Drag to rotate, hover for counts.
(async () => {
  const canvas = document.getElementById('globe');
  if (!canvas || !window.d3 || !window.topojson) return;
  const tip = document.getElementById('globe-tip');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const [data, world] = await Promise.all([
    fetch('./data.json').then(r => r.json()),
    fetch('https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json').then(r => r.json())
  ]);
  const land = topojson.feature(world, world.objects.land);
  // Approximate country centroids [lon, lat].
  const C = {GB:[-2,54],DE:[10.4,51.2],FR:[2.3,46.6],IT:[12.5,42.8],AE:[54.3,24],ES:[-3.7,40.3],NL:[5.3,52.2],CH:[8.2,46.8],PL:[19.4,52],IE:[-8,53.2],SE:[16,62],ZA:[24.7,-29],BE:[4.5,50.6],SA:[45,24],IL:[34.9,31.4],CZ:[15.5,49.8],NO:[9,61],GR:[22.6,39.3],AT:[14.5,47.6],FI:[26,63],RO:[25,45.9],PT:[-8.2,39.6],DK:[9.5,56],UA:[31.2,49],NG:[8,9.5],SK:[19.5,48.7],TR:[35,39],HU:[19.5,47.2],KE:[37.9,0.2],BG:[25.3,42.7],EE:[25.5,58.7],EG:[30.8,26.8],LT:[23.9,55.3],RU:[37.6,55.8],LU:[6.1,49.8],LV:[24.6,56.9],RS:[20.9,44],JO:[36.2,31],ET:[39.5,9],KW:[47.5,29.3],HR:[15.9,45.1],SI:[14.8,46.1],IQ:[43.7,33.2],IR:[53.7,32.4],GH:[-1,7.9],AL:[20,41.1],AO:[17.9,-11.2],AD:[1.5,42.5],QA:[51.2,25.3],JE:[-2.1,49.2],MA:[-7.1,31.8],MU:[57.6,-20.3],SN:[-14.5,14.5],CY:[33.4,35.1],DZ:[2.6,28],BY:[28,53.7],LI:[9.55,47.15],LR:[-9.4,6.4],RW:[29.9,-2],ZW:[29.2,-19],GN:[-10.9,10.4],BA:[17.8,44.2],NA:[17,-22.6],BJ:[2.3,9.3],ME:[19.3,42.7],IM:[-4.5,54.2],OM:[57.5,21.5],TZ:[34.9,-6.4],LB:[35.9,33.9],RE:[55.5,-21.1],TN:[9.5,33.9]};
  const counts = new Map(data.countryCounts);
  const points = [...counts].filter(([k]) => C[k]).map(([k, n]) => ({ k, n, ll: C[k] })).sort((a, b) => b.n - a.n);
  const name = (() => { try { const dn = new Intl.DisplayNames(['en'], { type: 'region' }); return c => dn.of(c); } catch { return c => c; } })();
  const ATHENS = [23.73, 37.98];
  const arcs = points.slice(0, 14).map(p => d3.geoInterpolate(ATHENS, p.ll));

  // Halftone land: test a lat/lon grid once, in chunks so the page stays responsive.
  const dots = [];
  const STEP = 2.2;
  await new Promise(resolve => {
    let lat = -58;
    const chunk = () => {
      const end = performance.now() + 12;
      while (lat <= 80 && performance.now() < end) {
        const lonStep = STEP / Math.max(0.35, Math.cos((lat * Math.PI) / 180));
        for (let lon = -180; lon < 180; lon += lonStep) if (d3.geoContains(land, [lon, lat])) dots.push([lon, lat]);
        lat += STEP;
      }
      lat <= 80 ? setTimeout(chunk, 0) : resolve();
    };
    chunk();
  });

  const ctx = canvas.getContext('2d');
  const projection = d3.geoOrthographic().clipAngle(90);
  let rot = [-18, -30], size = 0, dpr = 1, dragging = null, hover = null;
  const resize = () => {
    const r = canvas.getBoundingClientRect();
    size = Math.min(r.width, r.height); dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = r.width * dpr; canvas.height = r.height * dpr;
    projection.translate([r.width / 2, r.height / 2]).scale(size / 2 - 6);
  };
  resize();
  addEventListener('resize', resize);
  const visible = ll => d3.geoDistance(ll, [-rot[0], -rot[1]]) < Math.PI / 2;
  const path = d3.geoPath(projection, ctx);
  const graticule = d3.geoGraticule10();

  function draw(t) {
    projection.rotate(rot);
    const w = canvas.width / dpr, h = canvas.height / dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    const [cx, cy] = projection.translate(), r = projection.scale();
    // glow + sphere
    const g = ctx.createRadialGradient(cx, cy, r * 0.6, cx, cy, r * 1.15);
    g.addColorStop(0, 'rgba(199,199,199,0)'); g.addColorStop(0.85, 'rgba(199,199,199,.10)'); g.addColorStop(1, 'rgba(199,199,199,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r * 1.15, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#040404'; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(199,199,199,.35)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.beginPath(); path(graticule); ctx.strokeStyle = 'rgba(236,236,236,.06)'; ctx.stroke();
    // land dots
    ctx.fillStyle = 'rgba(208,208,208,.42)';
    for (const ll of dots) {
      if (!visible(ll)) continue;
      const [x, y] = projection(ll);
      ctx.fillRect(x - 0.9, y - 0.9, 1.8, 1.8);
    }
    // arcs from Athens
    ctx.lineWidth = 1.1;
    arcs.forEach((interp, i) => {
      ctx.beginPath();
      let pen = false;
      const head = ((t / 2600 + i * 0.13) % 1);
      for (let s = 0; s <= 1.0001; s += 0.04) {
        const ll = interp(s);
        if (!visible(ll)) { pen = false; continue; }
        const [x, y] = projection(ll);
        const lift = Math.sin(s * Math.PI) * 0.12;
        const px = cx + (x - cx) * (1 + lift), py = cy + (y - cy) * (1 + lift);
        pen ? ctx.lineTo(px, py) : ctx.moveTo(px, py); pen = true;
      }
      ctx.strokeStyle = 'rgba(227,227,227,.28)'; ctx.stroke();
      const ll = interp(head);
      if (visible(ll)) {
        const [x, y] = projection(ll), lift = Math.sin(head * Math.PI) * 0.12;
        ctx.fillStyle = '#e3e3e3';
        ctx.beginPath(); ctx.arc(cx + (x - cx) * (1 + lift), cy + (y - cy) * (1 + lift), 1.6, 0, Math.PI * 2); ctx.fill();
      }
    });
    // country points
    for (const p of points) {
      if (!visible(p.ll)) { p.xy = null; continue; }
      const [x, y] = projection(p.ll); p.xy = [x, y];
      const rad = 1.6 + Math.sqrt(p.n) * 0.9, pulse = 1 + 0.25 * Math.sin(t / 600 + p.n);
      ctx.fillStyle = 'rgba(199,199,199,.16)'; ctx.beginPath(); ctx.arc(x, y, rad * 2.2 * pulse, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = p === hover ? '#f5f5f5' : '#c7c7c7'; ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill();
    }
    // Athens
    if (visible(ATHENS)) {
      const [x, y] = projection(ATHENS);
      ctx.strokeStyle = '#e3e3e3'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(x, y, 5 + 2 * Math.sin(t / 400), 0, Math.PI * 2); ctx.stroke();
    }
  }

  let last = performance.now();
  const loop = t => {
    const dt = t - last; last = t;
    if (!dragging && !reduced && !document.hidden) rot[0] += dt * 0.006;
    draw(t);
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);

  canvas.addEventListener('pointerdown', e => { dragging = { x: e.clientX, y: e.clientY, rot: [...rot] }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointerup', () => { dragging = null; });
  canvas.addEventListener('pointermove', e => {
    const r = canvas.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
    if (dragging) {
      rot = [dragging.rot[0] + (e.clientX - dragging.x) * 0.3, Math.max(-70, Math.min(70, dragging.rot[1] - (e.clientY - dragging.y) * 0.3))];
      return;
    }
    hover = points.find(p => p.xy && Math.hypot(p.xy[0] - mx, p.xy[1] - my) < 4 + Math.sqrt(p.n) * 0.9) || null;
    canvas.style.cursor = hover ? 'pointer' : 'grab';
    if (tip) {
      tip.hidden = !hover;
      if (hover) { tip.textContent = `${name(hover.k)} · ${hover.n.toLocaleString('en-US')} providers`; tip.style.left = `${mx + 14}px`; tip.style.top = `${my - 10}px`; }
    }
  });
  canvas.addEventListener('pointerleave', () => { hover = null; if (tip) tip.hidden = true; });
})();
