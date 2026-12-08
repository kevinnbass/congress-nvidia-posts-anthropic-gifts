() => {
  const chart = document.querySelector('.chart');
  const cr = chart.getBoundingClientRect();
  const rows = [...document.querySelectorAll('.row')];
  const W = rows[0].querySelector('.plot').clientWidth;
  const GAP = 16, PAD = 6;
  let S = 1e9;
  for (const row of rows) {
    const sh = +row.dataset.share, rf = row.dataset.ref ? +row.dataset.ref : 0;
    const lw = row.querySelector('.lab').offsetWidth;
    const need = Math.max(sh, rf);
    S = Math.min(S, (W - PAD - GAP - 4 - lw) / need);
  }
  const geo = {S: S, W: W, rows: [], refs: [], bad: []};
  for (const row of rows) {
    const sh = +row.dataset.share, rf = row.dataset.ref ? +row.dataset.ref : 0;
    const bar = row.querySelector('.bar'), lab = row.querySelector('.lab');
    bar.style.width = (sh * S) + 'px';
    const start = Math.max(sh * S, rf ? rf * S + 2 : 0) + GAP;
    lab.style.left = start + 'px';
  }
  for (const ch of ['senate', 'house']) {
    const crow = rows.find(r => r.dataset.key === ch);
    const coms = rows.filter(r => r.dataset.chamber === ch);
    const plot = crow.querySelector('.plot').getBoundingClientRect();
    const cbar = crow.querySelector('.bar').getBoundingClientRect();
    const last = coms[coms.length - 1].getBoundingClientRect();
    const x = plot.left - cr.left + (+crow.dataset.share) * S;
    const line = chart.querySelector(`.ref[data-ref-for="${ch}"]`);
    line.style.left = (x - 1.5) + 'px';
    line.style.top = (cbar.bottom - cr.top) + 'px';
    line.style.height = (last.bottom - 8 - cbar.bottom) + 'px';
  }
  for (const row of rows) {
    const plot = row.querySelector('.plot').getBoundingClientRect();
    const b = row.querySelector('.bar').getBoundingClientRect();
    const l = row.querySelector('.lab').getBoundingClientRect();
    const v = row.querySelectorAll('.v')[0].getBoundingClientRect();
    const n = row.querySelector('.name');
    const rr = row.getBoundingClientRect();
    geo.rows.push({key: row.dataset.key, share: +row.dataset.share, ref: row.dataset.ref ? +row.dataset.ref : null,
                   bar_left: b.left - plot.left, bar_width: b.width, label_left: l.left - plot.left, label_right: l.right - plot.left,
                   label_top: l.top, label_bottom: l.bottom, row_top: rr.top, row_bottom: rr.bottom, bar_top: b.top, bar_bottom: b.bottom});
    if (l.right > plot.right - 2) geo.bad.push('label runs past the plot: ' + row.dataset.key);
    if (l.right > v.left) geo.bad.push('label runs into the columns: ' + row.dataset.key);
    if (l.top < rr.top || l.bottom > rr.bottom) geo.bad.push('label taller than its row: ' + row.dataset.key);
    if (b.top < rr.top || b.bottom > rr.bottom) geo.bad.push('bar taller than its row: ' + row.dataset.key);
    if (n.scrollWidth > n.clientWidth + 1 || n.scrollHeight > rr.height) geo.bad.push('name overflows: ' + row.dataset.key);
    if (n.getBoundingClientRect().bottom > rr.bottom || n.getBoundingClientRect().top < rr.top) geo.bad.push('name outside its row: ' + row.dataset.key);
  }
  for (const line of chart.querySelectorAll('.ref')) {
    const lr = line.getBoundingClientRect();
    geo.refs.push({chamber: line.dataset.refFor, x_center_in_plot: lr.left + 1.5 - rows[0].querySelector('.plot').getBoundingClientRect().left,
                   top: lr.top, bottom: lr.bottom});
    for (const row of rows) {
      const l = row.querySelector('.lab').getBoundingClientRect();
      if (lr.right > l.left && lr.left < l.right && lr.bottom > l.top && lr.top < l.bottom) geo.bad.push('dashed line crosses a label: ' + row.dataset.key);
    }
  }
  const wrap = document.querySelector('.wrap');
  if (wrap.scrollHeight > wrap.clientHeight + 1 || wrap.scrollWidth > wrap.clientWidth + 1) geo.bad.push('page overflows');
  if (chart.scrollHeight > chart.clientHeight + 1) geo.bad.push('chart overflows down');
  for (const e of document.querySelectorAll('[data-el]')) {
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display === 'block') geo.bad.push('overflow across: ' + e.dataset.el);
    const r = e.getBoundingClientRect();
    if (r.right > 1500 - 40 || r.bottom > 1500 - 10 || r.left < 40 || r.top < 20) geo.bad.push('outside the margins: ' + e.dataset.el);
  }
  const rowsH = rows.map(r => r.getBoundingClientRect().height);
  geo.row_heights = rowsH;
  const foot = document.querySelector('footer').getBoundingClientRect();
  geo.foot_top = foot.top; geo.foot_bottom = foot.bottom; geo.chart_top = cr.top; geo.chart_bottom = cr.bottom;
  return geo;
}