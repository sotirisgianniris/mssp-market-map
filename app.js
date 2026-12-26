(async () => {
  const data = await fetch('./data.json').then(r => r.json());
  const $ = id => document.getElementById(id);
  const fmt = n => Number(n).toLocaleString('en-US');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const human = s => (s || 'Not available').replace(/_/g, ' ').replace(/\bsocaas\b/i, 'SOC as a service').replace(/\bmssp\b/i, 'MSSP');
  const countryName = (() => { try { const dn = new Intl.DisplayNames(['en'], { type: 'region' }); return c => (c && c.length === 2 ? dn.of(c) : c || 'Not available'); } catch { return c => c || 'Not available'; } })();

  const bars = (el, items, { max, value = x => x[1], lab = x => x[0], note = () => '' } = {}) => {
    const m = max || Math.max(1, ...items.map(value));
    el.innerHTML = items.map(x => `<li><div class="bar-row"><span>${esc(lab(x))}</span><span class="bar-track"><span class="bar-fill" style="width:${(value(x) / m) * 100}%"></span></span><span class="bar-val">${fmt(value(x))}</span><span class="bar-n">${note(x)}</span></div></li>`).join('');
  };

  // Funnel
  const stages = [['directory listings scraped', 20256], ['unique companies after merge', 8732], ['passed the MSSP gate', 1544], ['bullseye (pure play)', 554], ['buying-committee contacts', 2422]];
  bars($('funnel'), stages, { max: 20256, note: x => x[1] === 1544 ? '17.7% pass' : '' });

  // Sources (from the shipped build report)
  const sources = [['Clutch: cybersecurity', 984, 209], ['global MSP directory', 1454, 246], ['CREST marketplace', 174, 100], ['MSSP providers directory', 62, 49], ['French security directory', 6, 4], ['Australian cyber atlas', 5, 4], ['machine-generated search', 6102, 976]];
  bars($('sources'), sources.map(s => [s[0], Math.round((s[2] / s[1]) * 100), s]).sort((a, b) => b[1] - a[1]), { max: 100, note: x => `${fmt(x[2][2])} of ${fmt(x[2][1])}` });
  $('sources').querySelectorAll('.bar-val').forEach(v => { v.textContent += '%'; });

  // Roles
  const roleLabel = { economic_buyer: 'economic buyer', technical_evaluator: 'technical evaluator', finance_procurement: 'finance / procurement', end_user: 'end user' };
  bars($('roles'), data.roles.map(([k, v]) => [roleLabel[k] || k, v]), { note: x => `${Math.round((x[1] / data.people) * 100)}%` });

  // Aggregate counts by country and by core service.
  bars($('by-country'), data.countryCounts.slice(0, 8).map(([c, v]) => [countryName(c), v]));
  bars($('by-core'), data.coreCounts.slice(0, 8).map(([c, v]) => [human(c), v]));
  $('note').textContent = `${fmt(data.total)} companies · ${fmt(data.bullseye)} bullseye`;
})();
