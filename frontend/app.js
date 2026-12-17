/* VenturePilot AI - frontend logic: wires the dashboard + pages to the FastAPI backend. */
(function () {
'use strict';
const DEV = location.protocol === 'file:' || (['localhost', '127.0.0.1'].includes(location.hostname) && location.port && location.port !== '8000');
const API = window.VP_API_BASE ? String(window.VP_API_BASE).replace(/\/$/, '') : (DEV ? 'http://localhost:8000' : '');
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const S = { token: localStorage.vp_token || '', user: null, cur: localStorage.vp_cur || '', sess: null, page: 'Dashboard',
  tab: 'overview', health: null, fb: null, sym: '$', driving: null, rec: [], roadmap: {}, slide: 0, poll: null, q: '', busy: false };
const ico = n => `<svg class="ic"><use href="#i-${n}"/></svg>`;
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const money = n => (S.sym || '$') + ' ' + Math.round(n || 0).toLocaleString();
const date = t => new Date(t * 1000).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
const SAMPLE = 'An AI-powered app that helps small shop owners in Pakistan manage inventory, sales and customer credit (udhaar) through WhatsApp.';

async function api(p, o = {}) {
  const h = { 'Content-Type': 'application/json' };
  const tk = S.fb ? await S.fb.getToken() : S.token; if (tk) h.Authorization = 'Bearer ' + tk;
  let r;
  try { r = await fetch(API + p, { ...o, headers: h, body: o.body && typeof o.body !== 'string' ? JSON.stringify(o.body) : o.body }); }
  catch (e) { throw new Error('Backend not reachable. Start it with: uvicorn app.main:app --reload'); }
  if (!r.ok) { let d = ''; try { d = (await r.json()).detail; } catch (e) {} throw new Error(typeof d === 'string' && d ? d : 'Request failed (' + r.status + ')'); }
  return r;
}
const jget = async p => (await api(p)).json(), jpost = async (p, b) => (await api(p, { method: 'POST', body: b || {} })).json();
function toast(m, bad) { const t = document.createElement('div'); t.className = 'tst' + (bad ? ' bad' : ''); t.textContent = m; $('#toast').append(t); setTimeout(() => t.remove(), 4500); }
async function pdf(sid) {
  try { const r = await api('/api/sessions/' + sid + '/report.pdf'); const u = URL.createObjectURL(await r.blob());
    const a = document.createElement('a'); a.href = u; a.download = 'venturepilot-' + sid + '.pdf'; a.click(); setTimeout(() => URL.revokeObjectURL(u), 4000);
  } catch (e) { toast(e.message, 1); }
}
const R = () => (S.sess && S.sess.result) || null;
const chipFor = st => ({ completed: ['Approved', 'ok'], awaiting_approval: ['Needs approval', 'warn'], running: ['Running', 'run'], queued: ['Queued', 'run'], failed: ['Failed', 'bad'] }[st] || [st, '']);

/* ---------- dashboard (the main reference screen) ---------- */
const MAP = { validation: ['validation'], market: ['market'], competitors: ['competitors'], business_model: ['business_model'], financials: ['financials', 'strategy'], pitch: ['pitch'] };
function setAgents(prog) {
  $$('.ag').forEach(el => {
    const ks = MAP[el.dataset.ag], ps = ks.map(k => (prog && prog[k] ? prog[k].pct : 0));
    const pct = Math.round(ps.reduce((a, b) => a + b, 0) / ps.length);
    $('.bar i', el).style.width = pct + '%'; $('.pc', el).textContent = pct + '%';
    el.classList.toggle('run', ks.some(k => prog && prog[k] && prog[k].status === 'running'));
  });
}
function renderRecent() {
  const box = $('#recent');
  if (!S.rec.length) { box.innerHTML = '<div class="empty">No reports yet. Click "Start Strategy Analysis" to create your first one.</div>'; return; }
  box.innerHTML = S.rec.slice(0, 3).map((r, i) => {
    const [lb, cl] = chipFor(r.status);
    const act = r.status === 'completed' ? `<button class="btn" data-pdf="${r.id}">Download</button>` : `<span class="tag2 ${cl === 'ok' ? '' : 'run'}" data-open="${r.id}">${lb}</span>`;
    return `<div class="rep" data-open="${r.id}"><span class="rico" style="--c:${['#ef4444', '#3b82f6', '#10b981'][i % 3]}">${ico('file')}</span><div><b>${esc(r.title.slice(0, 26))} - Strategy Report</b><small>${date(r.created)} • ${r.success_potential != null ? r.success_potential + '% potential' : lb}</small></div>${act}</div>`;
  }).join('');
}
function countTo(el, to, dec) {
  if (!el) return; const from = parseFloat(el.dataset.v || 0) || 0; el.dataset.v = to; const t0 = performance.now();
  (function f(t) { const k = Math.min(1, (t - t0) / 900), e = 1 - Math.pow(1 - k, 3); el.textContent = (from + (to - from) * e).toFixed(dec || 0); if (k < 1) requestAnimationFrame(f); })(t0);
}
function spark(id, vals, col, real) {
  const el = $(id); if (!el) return; const mx = Math.max(...vals), mn = Math.min(...vals), n = vals.length, g = id.slice(1) + 'g';
  const d = vals.map((v, i) => (i ? 'L' : 'M') + (i * 100 / (n - 1)).toFixed(1) + ' ' + (34 - (mx === mn ? 14 : (v - mn) / (mx - mn) * 28)).toFixed(1)).join('');
  el.style.opacity = real ? 1 : .45;
  el.innerHTML = `<defs><linearGradient id="${g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".5"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient></defs><path d="${d}L100 40L0 40Z" fill="url(#${g})"/><path d="${d}" fill="none" stroke="${col}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>`;
}
function drawTrend(size, growth) {
  const box = $('#trend'); if (!box) return; const W = 480, H = 132, P = 20, now = new Date(), g = Math.max(.01, growth / 100);
  const mons = [0, 1, 2, 3, 4, 5].map(i => new Date(now.getFullYear(), now.getMonth() - 5 + i, 1).toLocaleString('en', { month: 'short' }));
  const vals = mons.map((_, i) => size / Math.pow(1 + g, (5 - i) / 12)), mn = Math.min(...vals), mx = Math.max(...vals);
  const pts = vals.map((v, i) => [P + (W - 2 * P) * i / 5, 12 + (H - 40) * (1 - (v - mn) / ((mx - mn) || 1))]);
  const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('');
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}"><path d="${d}L${pts[5][0]} ${H - 28}L${pts[0][0]} ${H - 28}Z" fill="url(#ar)"/><path class="ln" d="${d}" fill="none" stroke="#4fc3ff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 0 6px #38bdf8)"/>
    ${pts.map((q, i) => `<circle class="dot" data-i="${i}" cx="${q[0]}" cy="${q[1]}" r="4"/>`).join('')}${mons.map((m, i) => `<text x="${pts[i][0]}" y="${H - 6}" text-anchor="middle" font-size="11.5" fill="#9b98c8">${m}</text>`).join('')}</svg><div class="tip"></div>`;
  const tip = $('.tip', box), svg = $('svg', box);
  $$('.dot', box).forEach(c => { c.onmouseenter = () => { const i = +c.dataset.i; tip.style.left = pts[i][0] / W * 100 + '%'; tip.style.top = pts[i][1] / H * 100 + '%'; tip.textContent = mons[i] + ': $' + vals[i].toFixed(2) + 'B'; tip.style.opacity = 1; }; c.onmouseleave = () => { tip.style.opacity = 0; }; });
}
async function refreshDash() {
  try {
    const d = await jget('/api/dashboard');
    countTo($('#k-total'), d.total_ideas); countTo($('#k-market'), d.market_opportunity_usd_billion, 1); countTo($('#k-succ'), d.success_potential);
    $('#k-inv').textContent = d.investor_interest; $('#ring-fg').style.strokeDashoffset = 163.4 * (1 - d.success_potential / 100);
    S.rec = d.recent; renderRecent();
    const rc = d.recent.slice().reverse(), real = rc.length > 1;
    spark('#sp1', real ? rc.map((_, i) => i + 1) : [1, 1.6, 1.4, 2.4, 3, 2.8, 4.6], '#a78bfa', real);
    spark('#sp2', real ? rc.map(r => r.market_size_usd_billion || 0) : [2, 2.6, 2.3, 3.4, 4, 3.8, 5.6], '#38bdf8', real);
    const pots = rc.map(r => r.success_potential || 0), dec = [22, 30, 38, 52, 68, 86];
    const top = pots.length ? Math.max(...pots) : 100; $$('#mb i').forEach((el, i) => el.style.setProperty('--h', (pots.length > 2 ? (pots[i] != null ? pots[i] : 8) : Math.round(dec[i] * top / 100)) + '%'));
    const aw = d.recent.filter(r => r.status === 'awaiting_approval').length, b = $('#bell-n'); b.textContent = aw; b.style.display = aw ? '' : 'none';
    const r = R(), keys = ['key_partners', 'key_activities', 'value_propositions', 'channels', 'key_resources', 'customer_segments'], cv = r && r.strategy && r.strategy.canvas;
    $$('.bmc .pv').forEach((el, i) => { el.textContent = cv ? ((cv[keys[i]] || [])[0] || '') : ''; });
    if (r && r.market) { $('#k-mt').textContent = r.market.market_size_usd_billion; $('#k-mg').textContent = r.market.growth_rate_pct; $('#mt-sub').textContent = 'Total Market Size'; drawTrend(r.market.market_size_usd_billion, r.market.growth_rate_pct); }
    else if (!$('#trend').innerHTML) drawTrend(18.5, 12.5);
    requestAnimationFrame(fitDash);
  } catch (e) { if (!S.warned) { S.warned = 1; toast(e.message, 1); } }
}
async function loadSess(sid) { const s = await jget('/api/sessions/' + sid); S.sess = s; S.cur = sid; localStorage.vp_cur = sid; symOf(s); setAgents(s.progress); return s; }
function symOf(s) { const f = s && s.result && s.result.financials; S.sym = (f && f.currency_symbol) || '$'; }
const AGK = ['validation', 'market', 'competitors', 'business_model', 'financials', 'strategy', 'pitch'];
const nextAgent = prog => AGK.find(k => !prog || !prog[k] || prog[k].status !== 'done');
function ccText(t) { const el = $('#cc-sub'); if (el) el.textContent = t || 'Our 6 specialized agents working together for your success.'; }
/* One agent per request: works on serverless (Vercel) and gives genuinely live progress. */
async function drive(sid) {
  if (S.driving === sid) return; S.driving = sid;
  try {
    for (;;) {
      const prog = JSON.parse(JSON.stringify((S.sess && S.sess.progress) || {})), nx = nextAgent(prog);
      if (nx) { prog[nx] = { status: 'running', pct: 45 }; setAgents(prog); ccText((AG.find(a => a[0] === nx) || [0, nx])[1] + ' agent is working...'); }
      const s = await jpost('/api/sessions/' + sid + '/step');
      if (S.cur !== sid) break;
      S.sess = s; symOf(s); setAgents(s.progress);
      if (S.page === 'AI Agents') go('AI Agents');
      if (s.status === 'awaiting_approval') { ccText(); refreshDash(); toast('Analysis ready - review and approve'); go('Investor Pitch'); break; }
      if (s.status === 'completed') { ccText(); refreshDash(); break; }
      if (s.status === 'failed') { ccText('Stopped: ' + s.error); toast(s.error || 'An agent failed', 1); if (S.page === 'AI Agents') go('AI Agents'); break; }
    }
  } catch (e) { toast(e.message, 1); ccText(); } finally { S.driving = null; }
}
const track = sid => drive(sid);
async function startAnalysis(idea, provider, web) {
  try {
    const s = await jpost('/api/analyze', { idea, provider: provider || null, web_research: !!web });
    S.cur = s.id; localStorage.vp_cur = s.id; S.sess = s; symOf(s); setAgents(s.progress);
    closeModal(); go('Dashboard'); toast('Agents started - watch the Command Center'); drive(s.id); setTimeout(refreshDash, 800);
  } catch (e) { toast(e.message, 1); }
}
const PROV_LABEL = { openai: 'OpenAI (GPT)', groq: 'Groq (Llama)', mock: 'Test model' };
function provOptions() {
  const pv = (S.health && S.health.providers) || [], def = localStorage.vp_provider || (S.health && S.health.default_provider);
  if (!pv.length) return '<option value="">No API key configured</option>';
  return pv.map(p => `<option value="${p}" ${p === def ? 'selected' : ''}>${PROV_LABEL[p] || p}</option>`).join('');
}
const NO_KEY = 'No AI provider is configured yet. Add OPENAI_API_KEY or GROQ_API_KEY to your .env file and restart the backend.';
function openStart(preset) {
  $('#modal').innerHTML = `<div class="mbox"><h3>🚀 Start Strategy Analysis</h3><p>Describe your startup idea. 7 AI agents will research, plan and prepare an investor-ready strategy.</p>
  <textarea id="m-idea" rows="5" placeholder="e.g. ${esc(SAMPLE)}">${esc(preset || '')}</textarea>
  <div class="mrow"><label>Model <select id="m-prov">${provOptions()}</select></label><label><input type="checkbox" id="m-web" checked> Live web research</label></div><p id="m-note" class="mut" style="font-size:12px;margin:8px 0 0"></p>
  <div class="mrow" style="justify-content:flex-end"><button class="btn g" id="m-x">Cancel</button><button class="btn" id="m-go">Analyze →</button></div></div>`;
  $('#modal').style.display = 'grid'; $('#m-idea').focus();
  $('#m-note').textContent = S.health && S.health.providers.length ? '' : NO_KEY;
  $('#m-x').onclick = closeModal; $('#modal').onclick = e => { if (e.target.id === 'modal') closeModal(); };
  $('#m-go').onclick = () => { const v = $('#m-idea').value.trim(); if (v.length < 10) return toast('Please describe your idea in a bit more detail', 1); startAnalysis(v, $('#m-prov').value, $('#m-web').checked); };
}
function closeModal() { $('#modal').style.display = 'none'; }

/* ---------- navigation ---------- */
const NAV = ['Dashboard', 'Idea Workspace', 'AI Agents', 'Market Intelligence', 'Competitor Analysis', 'Financial Studio', 'Investor Pitch', 'Reports', 'Settings', 'Help & Support'];
function go(name) {
  S.page = name; setMe(); $$('nav a').forEach((a, i) => a.classList.toggle('on', NAV[i] === name));
  const pg = $('#page'), dash = name === 'Dashboard';
  $('main').classList.toggle('pg', !dash); pg.hidden = dash; document.body.classList.remove('nav-open'); window.scrollTo({ top: 0 });
  if (dash) { refreshDash(); requestAnimationFrame(fitDash); return; }
  const f = { 'Idea Workspace': pIdea, 'AI Agents': pAgents, 'Market Intelligence': pMarket, 'Competitor Analysis': pComp, 'Financial Studio': pFin,
    'Investor Pitch': pPitch, 'Reports': pReports, 'Settings': pSettings, 'Help & Support': pHelp }[name];
  const keep = pg.scrollTop; pg.innerHTML = ''; const after = f(pg); pg.insertAdjacentHTML('afterbegin', after.html || ''); if (after.bind) after.bind(pg); pg.scrollTop = keep;
}
const head = (t, s, extra) => `<div class="ph"><div><h2>${t}</h2><p>${s}</p></div><div class="sp2"></div>${extra || ''}</div>`;
const srcCard = a => a && a.length ? `<div class="c2" style="margin-top:16px"><h4>Live web sources</h4><ul>${a.map(s => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener" style="color:#a78bfa">${esc(s.title)}</a></li>`).join('')}</ul></div>` : '';
const li = a => `<ul>${(a || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
const need = (t, s, key) => (R() && (!key || R()[key])) ? null : { html: head(t, s) + `<div class="c2"><h4>${S.sess && (S.sess.status === 'running' || S.sess.status === 'queued') ? '<span class="spin"></span>The agents are still working on this section...' : 'Nothing to show yet'}</h4><p class="mut">${S.sess && S.sess.status === 'running' ? 'This page fills in automatically when the agent finishes - you can wait here or check the Dashboard.' : 'Run a strategy analysis (or open one from Reports) to see this page.'}</p><button class="btn" id="n-go">Start Strategy Analysis →</button></div>`,
  bind: p => { $('#n-go', p).onclick = () => openStart(); } };

/* ---------- charts (plain SVG, no libraries) ---------- */
function lineChart(w, h, series, mark) {
  const pad = { l: 52, r: 14, t: 12, b: 26 }, n = series[0].vals.length, all = series.flatMap(s => s.vals);
  const mn = Math.min(0, ...all), mx = Math.max(...all, 1);
  const X = i => pad.l + (w - pad.l - pad.r) * i / (n - 1), Y = v => pad.t + (h - pad.t - pad.b) * (1 - (v - mn) / (mx - mn));
  let g = '';
  for (let k = 0; k <= 4; k++) { const v = mn + (mx - mn) * k / 4, y = Y(v);
    g += `<line x1="${pad.l}" x2="${w - pad.r}" y1="${y}" y2="${y}" stroke="#8886" stroke-dasharray="3 4"/><text x="${pad.l - 6}" y="${y + 4}" text-anchor="end" font-size="10" fill="#9b98c8">${Math.abs(v) >= 1000 ? Math.round(v / 1000) + 'k' : Math.round(v)}</text>`; }
  for (let i = 0; i < n; i += Math.ceil(n / 8)) g += `<text x="${X(i)}" y="${h - 8}" text-anchor="middle" font-size="10" fill="#9b98c8">M${i + 1}</text>`;
  if (mn < 0) g += `<line x1="${pad.l}" x2="${w - pad.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#cfcbf5" stroke-width="1"/>`;
  series.forEach(s => g += `<path d="${s.vals.map((v, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1)).join('')}" fill="none" stroke="${s.color}" stroke-width="2.6"/>`);
  if (mark) g += `<line x1="${X(mark - 1)}" x2="${X(mark - 1)}" y1="${pad.t}" y2="${h - pad.b}" stroke="#22e07a" stroke-width="1.5" stroke-dasharray="5 4"/><text x="${X(mark - 1) + 5}" y="${pad.t + 12}" font-size="11" fill="#22e07a">break-even M${mark}</text>`;
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto">${g}</svg>`;
}
const legend = a => `<div class="mrow">${a.map(([c, t]) => `<span><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:${c};margin-right:6px"></i>${t}</span>`).join('')}</div>`;
function fcast(a, price, growth, fixed, init) {
  let cust = init, cum = -a.total_startup_cost, low = cum, be = null, pb = null; const rows = [];
  for (let m = 1; m <= 24; m++) {
    if (m > 1) cust *= 1 + growth;
    const rev = cust * price, exp = fixed + cust * a.variable_cost_per_customer, pr = rev - exp; cum += pr; low = Math.min(low, cum);
    if (be == null && pr >= 0) be = m; if (pb == null && cum >= 0) pb = m; rows.push({ m, cust, rev, exp, pr, cum });
  }
  const mg = price - a.variable_cost_per_customer;
  return { rows, be, pb, fund: -low, bec: mg > 0 ? Math.round(fixed / mg) : null, y1: rows.slice(0, 12).reduce((s, r) => s + r.rev, 0) };
}

/* ---------- pages ---------- */
const AG = [['validation', 'Idea Validation'], ['market', 'Market Research'], ['competitors', 'Competitor Analysis'], ['business_model', 'Business Model'], ['financials', 'Financial Planning'], ['strategy', 'Strategy Synthesis'], ['pitch', 'Investor Pitch']];
const SUM = {
  validation: r => `${r.validation.verdict} idea - ${r.validation.success_potential}% potential. ${r.validation.problem_statement}`,
  market: r => `TAM ${r.market.tam} | SAM ${r.market.sam} | SOM ${r.market.som}`,
  competitors: r => r.competitors.competitors.map(c => c.name).join(', '),
  business_model: r => r.business_model.recommended_model,
  financials: r => `First profitable month: ${r.financials.break_even_month || 'n/a'} | funding needed ${money(r.financials.funding_needed)}`,
  strategy: () => 'SWOT analysis and Business Model Canvas generated',
  pitch: r => `Funding ask ${money(r.pitch.funding_ask)} | ${r.pitch.deck.length}-slide pitch deck`,
};
async function openSess(id, page) {
  try { const s = await loadSess(id);
    if (s.status === 'queued' || s.status === 'running') { track(id); return go('Dashboard'); }
    go(page || (s.status === 'awaiting_approval' ? 'Investor Pitch' : 'Reports'));
  } catch (e) { toast(e.message, 1); }
}
function sessRows(list, withCmp) {
  if (!list.length) return '<div class="empty">No saved projects yet.</div>';
  return list.map(s => { const [lb, cl] = chipFor(s.status);
    return `<div class="c2" style="margin-bottom:10px;padding:12px 14px;${s.id === S.cur ? 'border-color:#8b5cf6' : ''}"><div style="display:flex;gap:10px;align-items:flex-start">${withCmp ? `<input type="checkbox" class="cmp" data-id="${s.id}" style="margin-top:4px">` : ''}<div style="flex:1;min-width:0"><b style="font-size:13px">${esc(s.title)}</b><div class="mut" style="font-size:11.5px;margin:2px 0 6px">${date(s.created)} • ${s.success_potential != null ? s.success_potential + '% potential • ' : ''}${esc(s.provider)}</div><span class="chip ${cl}">${lb}</span></div><div style="display:flex;flex-direction:column;gap:6px"><button class="btn g" data-open="${s.id}" style="height:30px!important;padding:0 14px!important">Open</button><button class="btn g" data-del="${s.id}" style="height:30px!important;padding:0 14px!important">Delete</button></div></div></div>`; }).join('');
}
function bindRows(root, reload) {
  $$('[data-open]', root).forEach(b => b.onclick = () => openSess(b.dataset.open));
  $$('[data-del]', root).forEach(b => b.onclick = async () => { if (!confirm('Delete this project?')) return;
    try { await api('/api/sessions/' + b.dataset.del, { method: 'DELETE' }); if (S.cur === b.dataset.del) { S.cur = ''; S.sess = null; localStorage.vp_cur = ''; } reload(); } catch (e) { toast(e.message, 1); } });
}

function pIdea() {
  return { html: head('Idea Workspace', 'Describe a startup idea and let the AI agents build the strategy.') +
    `<div class="g2"><div class="c2"><h4>New idea</h4><textarea id="w-idea" rows="6" placeholder="e.g. ${esc(SAMPLE)}"></textarea>
    <div class="mrow"><label>Model <select id="w-prov">${provOptions()}</select></label><label><input type="checkbox" id="w-web" checked> Live web research</label></div>
    <div class="mrow"><button class="btn" id="w-go">Analyze →</button><button class="btn g" id="w-names">✨ Name ideas</button><button class="btn g" id="w-sample">Use sample</button></div><div id="w-out" style="margin-top:14px"></div></div>
    <div class="c2"><h4>Saved projects</h4><div id="w-list"><div class="empty"><span class="spin"></span>Loading...</div></div></div></div>`,
    bind: p => {
      $('#w-sample', p).onclick = () => { $('#w-idea', p).value = SAMPLE; };
      $('#w-go', p).onclick = () => { const v = $('#w-idea', p).value.trim(); if (v.length < 10) return toast('Please describe your idea in a bit more detail', 1); startAnalysis(v, $('#w-prov', p).value, $('#w-web', p).checked); };
      $('#w-names', p).onclick = async () => { const v = $('#w-idea', p).value.trim(); if (v.length < 10) return toast('Write your idea first', 1);
        $('#w-out', p).innerHTML = '<span class="spin"></span>Thinking of names...';
        try { const r = await jpost('/api/tools/names', { idea: v, provider: $('#w-prov', p).value });
          $('#w-out', p).innerHTML = r.names.map(n => `<div style="margin-bottom:8px"><b>${esc(n.name)}</b> <span class="mut">- ${esc(n.tagline)}</span><div class="mut" style="font-size:12px">${esc(n.rationale)}</div></div>`).join('');
        } catch (e) { $('#w-out', p).innerHTML = ''; toast(e.message, 1); } };
      const load = async () => { try { const l = await jget('/api/sessions'); $('#w-list', p).innerHTML = sessRows(l); bindRows($('#w-list', p), load); } catch (e) { $('#w-list', p).innerHTML = `<div class="empty">${esc(e.message)}</div>`; } };
      load();
    } };
}

function pAgents() {
  const prog = S.sess && S.sess.progress, r = R(); if (!prog) return need('AI Agents', 'Live status and output of every agent.');
  const cards = AG.map(([k, label]) => { const st = (prog[k] || {}).status || 'pending', cl = st === 'done' ? 'ok' : st === 'running' ? 'run' : st === 'failed' ? 'bad' : '';
    return `<div class="c2"><h4>${label} <span class="chip ${cl}" style="float:right">${st}</span></h4><p class="mut">${r && r[k] && SUM[k] ? esc(SUM[k](r)) : 'Waiting for results...'}</p></div>`; }).join('');
  return { html: head('AI Agents', 'Seven specialised agents collaborate through a shared LangGraph state.', `${S.sess.status === 'failed' ? `<span class="mut" style="margin-right:10px;max-width:420px;font-size:12px">${esc(S.sess.error || '')}</span><button class="btn" id="ag-retry">Retry</button>` : ''}<span class="chip ${chipFor(S.sess.status)[1]}">${chipFor(S.sess.status)[0]}</span>`) +
    `<div class="g2 mb">${cards}</div>` + (r ? `<div class="c2"><h4>Execution log</h4>${li(r.logs)}<p class="mut" style="margin-top:8px">Idea: ${esc(r.idea)}</p></div>` : '') };
}

function pMarket() {
  const n = need('Market Intelligence', 'TAM / SAM / SOM, trends and opportunities.', 'market'); if (n) return n; const m = R().market;
  return { html: head('Market Intelligence', 'Market size, trends and opportunities for your idea.') +
    `<div class="g3 mb"><div class="kp"><small>Market size</small><b>$${m.market_size_usd_billion}B</b></div><div class="kp"><small>Growth rate</small><b>${m.growth_rate_pct}%</b></div><div class="kp"><small>Success potential</small><b>${R().validation.success_potential}%</b></div></div>
    <div class="g2 mb"><div class="c2"><h4>TAM / SAM / SOM</h4><div style="display:flex;gap:18px;align-items:center"><svg viewBox="0 0 260 260" width="240"><circle cx="130" cy="130" r="120" fill="#7c3aed33" stroke="#8b5cf6"/><circle cx="130" cy="170" r="80" fill="#2563eb55" stroke="#3b82f6"/><circle cx="130" cy="205" r="42" fill="#22d3ee66" stroke="#22d3ee"/><text x="130" y="42" text-anchor="middle" fill="#cfcbf5" font-size="13">TAM</text><text x="130" y="130" text-anchor="middle" fill="#cfcbf5" font-size="13">SAM</text><text x="130" y="209" text-anchor="middle" fill="#fff" font-size="13">SOM</text></svg>
    <div style="font-size:12.5px;line-height:1.6"><p><b>TAM</b> ${esc(m.tam)}</p><p><b>SAM</b> ${esc(m.sam)}</p><p><b>SOM</b> ${esc(m.som)}</p></div></div></div>
    <div class="c2"><h4>Market trends</h4>${li(m.trends)}</div></div><div class="g2"><div class="c2"><h4>Customer needs</h4>${li(m.customer_needs)}</div><div class="c2"><h4>Opportunities</h4>${li(m.opportunities)}</div></div>${srcCard(m.sources)}` };
}

function pComp() {
  const n = need('Competitor Analysis', 'Who you compete with and how to stand out.', 'competitors'); if (n) return n; const c = R().competitors;
  return { html: head('Competitor Analysis', 'Direct and indirect competitors with differentiation strategy.') +
    `<div class="c2 mb"><table class="t"><tr><th>Competitor</th><th>Type</th><th>Key features</th><th>Strengths</th><th>Weaknesses</th></tr>${c.competitors.map(x => `<tr><td><b>${esc(x.name)}</b>${x.website ? `<br><a href="https://${esc(x.website.replace(/^https?:\/\//, ''))}" target="_blank" rel="noopener" style="color:#a78bfa;font-size:11px">${esc(x.website)}</a>` : ''}</td><td>${chipHtml(x.type)}</td><td>${esc(x.key_features.join('; '))}</td><td>${esc(x.strengths.join('; '))}</td><td>${esc(x.weaknesses.join('; '))}</td></tr>`).join('')}</table></div>
    <div class="c2"><h4>Differentiation strategies</h4>${li(c.differentiation_strategies)}</div>${srcCard(c.sources)}` };
}
const chipHtml = t => `<span class="chip ${/direct/i.test(t) && !/indirect/i.test(t) ? 'bad' : 'warn'}">${esc(t)}</span>`;

function pFin() {
  const n = need('Financial Studio', 'Forecast, break-even and what-if scenarios.', 'financials'); if (n) return n; const f = R().financials;
  const sl = (id, lb, mn, mx, st, v) => `<div style="margin-bottom:12px"><div class="lbl"><span>${lb}</span><b id="${id}-v"></b></div><input class="rg" type="range" id="${id}" min="${mn}" max="${mx}" step="${st}" value="${v}"></div>`;
  return { html: head('Financial Studio', 'Interactive 24-month forecast. Move the sliders to test scenarios.') +
    `<div class="g3 mb" id="f-kpi"></div><div class="g2 mb"><div class="c2"><h4>Revenue vs expenses</h4><div id="f-c1"></div>${legend([['#22d3ee', 'Revenue'], ['#f59e0b', 'Expenses'], ['#a78bfa', 'Profit']])}</div><div class="c2"><h4>Cumulative cash (payback)</h4><div id="f-c2"></div>${legend([['#22e07a', 'Cumulative cash']])}</div></div>
    <div class="g2"><div class="c2"><h4>What-if scenario</h4>${sl('s-price', 'Price per customer / month', 1, Math.max(100, f.price_per_customer_monthly * 3), 1, f.price_per_customer_monthly)}${sl('s-grow', 'Monthly growth', 0, 0.5, 0.01, f.monthly_growth_rate)}${sl('s-fix', 'Monthly fixed costs', 0, Math.max(20000, f.monthly_fixed_costs * 3), 100, f.monthly_fixed_costs)}${sl('s-init', 'Initial customers', 1, Math.max(200, f.initial_customers * 5), 1, f.initial_customers)}<p class="mut" style="font-size:12px">${esc(f.notes)}</p></div>
    <div class="c2"><h4>Startup costs</h4><table class="t"><tr><th>Item</th><th>Cost</th></tr>${f.startup_costs.map(c => `<tr><td>${esc(c.item)}</td><td>${money(c.amount)}</td></tr>`).join('')}<tr><td><b>Total</b></td><td><b>${money(f.total_startup_cost)}</b></td></tr></table></div></div>`,
    bind: p => {
      const draw = () => { const price = +$('#s-price', p).value, gr = +$('#s-grow', p).value, fx = +$('#s-fix', p).value, ini = +$('#s-init', p).value, x = fcast(f, price, gr, fx, ini);
        $('#s-price-v', p).textContent = (S.sym || '$') + ' ' + price.toLocaleString(); $('#s-grow-v', p).textContent = Math.round(gr * 100) + '%'; $('#s-fix-v', p).textContent = money(fx); $('#s-init-v', p).textContent = ini;
        const k = (l, v) => `<div class="kp"><small>${l}</small><b>${v}</b></div>`;
        $('#f-kpi', p).innerHTML = k('Break-even customers', x.bec ?? 'n/a') + k('First profitable month', x.be ? 'Month ' + x.be : 'Beyond 24 mo') + k('Payback month', x.pb ? 'Month ' + x.pb : 'Beyond 24 mo') + k('Funding needed', money(x.fund)) + k('Year-1 revenue', money(x.y1)) + k('Startup cost', money(f.total_startup_cost));
        $('#f-c1', p).innerHTML = lineChart(640, 250, [{ vals: x.rows.map(r => r.rev), color: '#22d3ee' }, { vals: x.rows.map(r => r.exp), color: '#f59e0b' }, { vals: x.rows.map(r => r.pr), color: '#a78bfa' }], x.be);
        $('#f-c2', p).innerHTML = lineChart(640, 250, [{ vals: x.rows.map(r => r.cum), color: '#22e07a' }], x.pb); };
      $$('input[type=range]', p).forEach(i => i.oninput = draw); draw();
    } };
}

function deckHtml(pt) { const sl = pt.deck[S.slide % pt.deck.length];
  return `<div class="slide"><div class="mut" style="color:#a9a6d6;font-size:12px;margin-bottom:6px">Slide ${S.slide % pt.deck.length + 1} / ${pt.deck.length}</div><h3>${esc(sl.title)}</h3><ul>${sl.bullets.map(b => `<li>${esc(b)}</li>`).join('')}</ul></div>`; }
function pPitch() {
  const n = need('Investor Pitch', 'Pitch content, deck and human approval.', 'pitch'); if (n) return n; const pt = R().pitch, st = S.sess.status;
  const gate = st === 'awaiting_approval' ? `<div class="c2 mb" style="border-color:#f59e0b"><h4>✋ Human approval required</h4><p class="mut">Review the analysis below. Approve to generate the final report and PDF, or request changes and the Pitch agent will rewrite it.</p><textarea id="p-fb" rows="2" placeholder="Feedback for the pitch agent (required if you request changes)..."></textarea><div class="mrow"><button class="btn ok" id="p-ok">✓ Approve &amp; generate report</button><button class="btn bad" id="p-no">↻ Request changes</button></div></div>`
    : st === 'completed' ? `<div class="c2 mb" style="border-color:#10b981"><h4>✅ Approved - final report ready</h4><div class="mrow"><button class="btn" id="p-pdf">⬇ Download PDF report</button></div></div>`
    : `<div class="c2 mb"><h4><span class="spin"></span>Agents are working...</h4><p class="mut">This page updates automatically.</p></div>`;
  return { html: head('Investor Pitch', 'Investor-ready content generated by the Pitch agent.', `<span class="chip ${chipFor(st)[1]}">${chipFor(st)[0]}</span>`) + gate +
    `<div class="g2 mb"><div class="c2"><h4>Executive summary</h4><p>${esc(pt.executive_summary)}</p><h4 style="margin-top:12px">Value proposition</h4><p>${esc(pt.value_proposition)}</p></div><div class="c2"><h4>Business strategy</h4><p>${esc(pt.business_strategy)}</p><h4 style="margin-top:12px">Go-to-market</h4><p>${esc(pt.go_to_market)}</p></div></div>
    <div class="c2 mb"><h4>Funding recommendation - ask ${money(pt.funding_ask)}</h4><p>${esc(pt.funding_recommendation)}</p></div>
    <div class="c2"><h4>Pitch deck</h4><div id="deck">${deckHtml(pt)}</div><div class="mrow" style="justify-content:center"><button class="btn g" id="d-prev">← Prev</button><button class="btn g" id="d-next">Next →</button></div></div>`,
    bind: p => {
      $('#d-prev', p).onclick = () => { S.slide = (S.slide + pt.deck.length - 1) % pt.deck.length; $('#deck', p).innerHTML = deckHtml(pt); };
      $('#d-next', p).onclick = () => { S.slide = (S.slide + 1) % pt.deck.length; $('#deck', p).innerHTML = deckHtml(pt); };
      const decide = async (ok) => { const fb = $('#p-fb', p) ? $('#p-fb', p).value.trim() : '';
        if (!ok && !fb) return toast('Please write what should change', 1);
        try { const r = await jpost('/api/sessions/' + S.cur + '/decision', { approved: ok, feedback: fb }); S.sess = r; symOf(r); setAgents(r.progress); go('Investor Pitch'); if (r.status === 'running') { toast('Pitch agent is revising...'); track(S.cur); } else { toast('Approved - your final report and PDF are ready'); refreshDash(); } } catch (e) { toast(e.message, 1); } };
      if ($('#p-ok', p)) { $('#p-ok', p).onclick = () => decide(true); $('#p-no', p).onclick = () => decide(false); }
      if ($('#p-pdf', p)) $('#p-pdf', p).onclick = () => pdf(S.cur);
    } };
}

const TABS = [['overview', 'Overview'], ['swot', 'SWOT'], ['canvas', 'Business Model Canvas'], ['roadmap', 'Roadmap'], ['chat', 'Chat'], ['compare', 'Compare']];
const CVC = ['#2f6df0', '#6d3be0', '#d6279a', '#15a34a', '#4f46e5', '#f97316', '#0e9fbc', '#b45309', '#be185d'];
function scoreBars(sc) { return [['Market demand', 'market_demand'], ['Feasibility', 'feasibility'], ['Differentiation', 'differentiation'], ['Monetization', 'monetization'], ['Execution risk (lower is better)', 'execution_risk']]
  .map(([l, k]) => `<div class="srow"><span>${l}</span><div class="bar2"><i style="width:${sc[k]}%"></i></div><b>${sc[k]}/100</b></div>`).join(''); }
async function tabBody(tab) {
  const r = R(), id = S.cur, need2 = { overview: 'validation', swot: 'strategy', canvas: 'strategy', roadmap: 'pitch', chat: 'pitch' }[tab];
  if (!r) return '<div class="c2"><p class="mut">Select a project from the list.</p></div>';
  if (need2 && !r[need2]) return '<div class="c2"><h4><span class="spin"></span>This section is still being generated</h4><p class="mut">The agents are still working - it appears here when they finish.</p></div>';
  if (tab === 'overview') { const v = r.validation, rp = r.report;
    return `<div class="g4 mb"><div class="kp"><small>Success potential</small><b>${v.success_potential}%</b></div><div class="kp"><small>Verdict</small><b>${esc(v.verdict)}</b></div><div class="kp"><small>Market</small><b>$${r.market.market_size_usd_billion}B</b></div><div class="kp"><small>Investor interest</small><b>${rp ? rp.investor_interest : 'Pending'}</b></div></div>
    <div class="c2 mb"><h4>Idea summary</h4><p>${esc(v.idea_summary)}</p><p class="mut">Problem: ${esc(v.problem_statement)}</p><div>${v.target_audience.map(a => `<span class="chip">${esc(a)}</span>`).join('')}</div></div>
    <div class="g2 mb"><div class="c2"><h4>Idea scoring</h4>${scoreBars(v.scores)}</div><div class="c2"><h4>Suggested improvements</h4>${li(v.improvements)}<p class="mut" style="margin-top:8px">${esc(v.feasibility_notes)}</p></div></div>
    <div class="c2"><h4>Risk assessment</h4><table class="t"><tr><th>Risk</th><th>Severity</th><th>Mitigation</th></tr>${v.risks.map(x => `<tr><td>${esc(x.risk)}</td><td><span class="chip ${/high/i.test(x.severity) ? 'bad' : /low/i.test(x.severity) ? 'ok' : 'warn'}">${esc(x.severity)}</span></td><td>${esc(x.mitigation)}</td></tr>`).join('')}</table></div>`; }
  if (tab === 'swot') { const s = r.strategy.swot, b = (t, a, c) => `<div style="border-color:${c};background:${c}22"><h5 style="color:${c}">${t}</h5>${li(a)}</div>`;
    return `<div class="sw">${b('Strengths', s.strengths, '#22c55e')}${b('Weaknesses', s.weaknesses, '#f59e0b')}${b('Opportunities', s.opportunities, '#38bdf8')}${b('Threats', s.threats, '#f43f5e')}</div>`; }
  if (tab === 'canvas') { const c = r.strategy.canvas;
    return `<div class="cv">${Object.keys(c).map((k, i) => `<div style="background:linear-gradient(135deg,${CVC[i % 9]},${CVC[i % 9]}aa)"><h5>${k.replace(/_/g, ' ').replace(/\b\w/g, m => m.toUpperCase())}</h5>${li(c[k])}</div>`).join('')}</div>`; }
  if (tab === 'roadmap') {
    if (!S.roadmap[id]) return `<div class="c2"><h4>12-month execution roadmap</h4><p class="mut">Generate a phased plan from your analysis.</p><button class="btn" id="rm-go">Generate roadmap</button></div>`;
    return `<div class="c2"><h4>12-month execution roadmap</h4><div class="tl">${S.roadmap[id].phases.map(p => `<div><b>${esc(p.phase)}</b> <span class="chip">${esc(p.timeframe)}</span><div class="mut" style="font-size:12.5px;margin-top:4px">Goals</div>${li(p.goals)}<div class="mut" style="font-size:12.5px;margin-top:4px">Milestones</div>${li(p.milestones)}</div>`).join('')}</div></div>`; }
  if (tab === 'chat') { let m = []; try { m = await jget('/api/sessions/' + id + '/messages'); } catch (e) {}
    return `<div class="c2"><h4>Ask follow-up questions</h4><div class="chat" id="ch-box">${m.length ? m.map(x => `<div class="msg ${x.role === 'user' ? 'u' : 'a'}">${esc(x.content)}</div>`).join('') : '<div class="empty">Ask anything about this analysis, e.g. "What is my biggest risk?" - the conversation is remembered.</div>'}</div><div class="mrow"><input type="text" id="ch-in" placeholder="Type your question..." style="flex:1"><button class="btn" id="ch-go">Send</button></div></div>`; }
  if (tab === 'compare') return `<div class="c2"><h4>Compare ideas</h4><p class="mut">Tick 2-4 projects in the list, then compare them.</p><button class="btn" id="cmp-go">Compare selected</button><div id="cmp-out" style="margin-top:14px"></div></div>`;
}
function pReports() {
  return { html: head('Reports', 'Your saved analyses, full reports and PDF export.', `<button class="btn" id="r-pdf">⬇ PDF</button>`) +
    `<div style="display:grid;grid-template-columns:330px 1fr;gap:16px;align-items:start"><div id="r-list"><div class="empty"><span class="spin"></span>Loading...</div></div><div><div class="tabs" id="r-tabs">${TABS.map(([k, l]) => `<button data-t="${k}" class="${S.tab === k ? 'on' : ''}">${l}</button>`).join('')}</div><div id="r-body"></div></div></div>`,
    bind: p => {
      const body = async () => { $('#r-body', p).innerHTML = '<div class="empty"><span class="spin"></span>Loading...</div>'; $('#r-body', p).innerHTML = await tabBody(S.tab); wire(); };
      const wire = () => {
        const g = $('#rm-go', p); if (g) g.onclick = async () => { g.disabled = true; g.innerHTML = '<span class="spin"></span>Generating...'; try { S.roadmap[S.cur] = await jpost('/api/sessions/' + S.cur + '/roadmap'); body(); } catch (e) { toast(e.message, 1); g.disabled = false; g.textContent = 'Generate roadmap'; } };
        const cb = $('#ch-box', p); if (cb) { cb.scrollTop = cb.scrollHeight; const send = async () => { const v = $('#ch-in', p).value.trim(); if (!v) return; $('#ch-in', p).value = '';
          cb.insertAdjacentHTML('beforeend', `<div class="msg u">${esc(v)}</div><div class="msg a" id="ch-wait"><span class="spin"></span>Thinking...</div>`); cb.scrollTop = cb.scrollHeight;
          try { const a = await jpost('/api/sessions/' + S.cur + '/chat', { message: v }); $('#ch-wait', p).outerHTML = `<div class="msg a">${esc(a.answer)}</div>`; } catch (e) { $('#ch-wait', p).remove(); toast(e.message, 1); } cb.scrollTop = cb.scrollHeight; };
          $('#ch-go', p).onclick = send; $('#ch-in', p).onkeydown = e => { if (e.key === 'Enter') send(); }; }
        const cg = $('#cmp-go', p); if (cg) cg.onclick = async () => { const ids = $$('.cmp:checked', p).map(c => c.dataset.id); if (ids.length < 2) return toast('Select at least 2 projects', 1);
          try { const rows = await jget('/api/compare?' + ids.map(i => 'ids=' + i).join('&')); const k = (l, f) => `<tr><td class="mut">${l}</td>${rows.map(r => `<td>${f(r)}</td>`).join('')}</tr>`;
            $('#cmp-out', p).innerHTML = `<table class="t"><tr><th></th>${rows.map(r => `<th>${esc(r.idea.slice(0, 40))}</th>`).join('')}</tr>${k('Success potential', r => (r.success_potential ?? '-') + '%')}${k('Market size', r => '$' + (r.market_size_usd_billion ?? '-') + 'B')}${k('First profitable month', r => r.break_even_month || 'n/a')}${k('Funding needed', r => (r.currency_symbol || '$') + ' ' + Math.round(r.funding_needed || 0).toLocaleString())}${k('Year-1 revenue', r => (r.currency_symbol || '$') + ' ' + Math.round(r.year1_revenue || 0).toLocaleString())}</table>`;
          } catch (e) { toast(e.message, 1); } };
      };
      $$('#r-tabs button', p).forEach(b => b.onclick = () => { S.tab = b.dataset.t; $$('#r-tabs button', p).forEach(x => x.classList.toggle('on', x === b)); body(); });
      $('#r-pdf', p).onclick = () => { if (S.sess && S.sess.status === 'completed') pdf(S.cur); else toast('Approve the analysis first to unlock the PDF report', 1); };
      const load = async () => { try { let l = await jget('/api/sessions'); if (S.q) l = l.filter(s => s.idea.toLowerCase().includes(S.q.toLowerCase())); $('#r-list', p).innerHTML = (S.q ? `<div class="mut" style="margin-bottom:8px;font-size:12px">Search: "${esc(S.q)}"</div>` : '') + sessRows(l, true);
        $$('[data-open]', $('#r-list', p)).forEach(b => b.onclick = async () => { await loadSess(b.dataset.open); go('Reports'); }); bindDel($('#r-list', p), load); } catch (e) { $('#r-list', p).innerHTML = `<div class="empty">${esc(e.message)}</div>`; } };
      load(); body();
    } };
}
function bindDel(root, reload) { $$('[data-del]', root).forEach(b => b.onclick = async () => { if (!confirm('Delete this project?')) return;
  try { await api('/api/sessions/' + b.dataset.del, { method: 'DELETE' }); if (S.cur === b.dataset.del) { S.cur = ''; S.sess = null; localStorage.vp_cur = ''; } reload(); } catch (e) { toast(e.message, 1); } }); }

function pSettings() {
  const acct = S.user ? `<p><b>${esc(S.user.name)}</b><br><span class="mut">${esc(S.user.email)}</span></p><button class="btn g" id="a-out">Log out</button>`
    : `<p class="mut">You are using the app as a guest. Create an account to keep your projects private.</p><div class="g2"><div><input type="text" id="a-name" placeholder="Name (sign up)"></div><div><input type="email" id="a-mail" placeholder="Email"></div></div><div style="margin-top:10px"><input type="password" id="a-pw" placeholder="Password (min 6 characters)"></div><div class="mrow"><button class="btn" id="a-in">Log in</button><button class="btn g" id="a-up">Sign up</button></div>`;
  return { html: head('Settings', 'Account, model and appearance.') + `<div class="g2"><div class="c2"><h4>Account</h4>${acct}</div><div class="c2"><h4>AI model</h4><label class="mut">Default model for new analyses</label><div class="mrow"><select id="s-prov">${provOptions()}</select></div><p class="mut" style="margin-top:12px;font-size:12px">Add OPENAI_API_KEY and/or GROQ_API_KEY to your .env file. If one provider is rate-limited the other is used automatically.</p>
    <h4 style="margin-top:16px">Appearance</h4><div class="mrow"><button class="btn g" id="s-dark">🌙 Dark</button><button class="btn g" id="s-light">☀ Light</button></div><p class="mut" style="font-size:12px;margin-top:8px">Applies to all inner pages. The dashboard keeps its dark hero design.</p>
    <h4 style="margin-top:16px">Backend</h4><p class="mut" style="font-size:12px">API: ${esc(API || location.origin)} • default model: ${esc(S.health ? S.health.default_provider : '?')} • <a href="${API}/docs" target="_blank" style="color:#a78bfa">API docs</a></p></div></div>`,
    bind: p => {
      const auth = async path => { try { const b = { email: $('#a-mail', p).value, password: $('#a-pw', p).value }; if (path === 'register') b.name = $('#a-name', p).value || 'Founder';
        const r = await jpost('/api/auth/' + path, b); S.token = r.token; localStorage.vp_token = r.token; S.user = r.user; S.cur = ''; S.sess = null; localStorage.vp_cur = ''; toast('Welcome, ' + r.user.name); go('Settings'); } catch (e) { toast(e.message, 1); } };
      if ($('#a-in', p)) { $('#a-in', p).onclick = () => auth('login'); $('#a-up', p).onclick = () => auth('register'); }
      if ($('#a-out', p)) $('#a-out', p).onclick = async () => { if (S.fb) { await S.fb.signOut(); location.reload(); return; } S.token = ''; localStorage.vp_token = ''; S.user = null; S.cur = ''; S.sess = null; localStorage.vp_cur = ''; setAgents(null); toast('Logged out'); go('Settings'); };
      $('#s-prov', p).onchange = e => { localStorage.vp_provider = e.target.value; toast('Default model: ' + e.target.value); };
      $('#s-dark', p).onclick = () => setTheme('dark'); $('#s-light', p).onclick = () => setTheme('light');
    } };
}
function pHelp() {
  return { html: head('Help & Support', 'How VenturePilot AI works.') + `<div class="g2"><div class="c2 faq"><h4>Quick start</h4><p>1. Click <b>Start Strategy Analysis</b> and describe your idea.<br>2. Watch the 6 agents work in the Command Center.<br>3. Review the pitch, then <b>approve</b> (or request changes).<br>4. Download the PDF report and chat with your analysis.</p>
    <h5>Why do I need to approve?</h5><p>The final report is only generated after a human approves the analysis (human-in-the-loop).</p><h5>Which AI models are used?</h5><p>OpenAI (GPT) and Groq (Llama), with automatic fallback if one is unavailable.</p></div>
    <div class="c2 faq"><h4>Shortcuts</h4><p><b>Ctrl + K</b> focus search, <b>Enter</b> searches your projects.</p><h5>Architecture</h5><p>FastAPI + LangGraph (7 agents, shared state) + Pydantic structured outputs + SQLite + RAG knowledge base.</p><h5>API docs</h5><p><a href="${API}/docs" target="_blank" style="color:#a78bfa">Open interactive API documentation</a></p></div></div>` };
}

/* ---------- Firebase sign-in gate + sidebar identity ---------- */
const FBERR = { 'auth/invalid-credential': 'Wrong email or password', 'auth/wrong-password': 'Wrong email or password', 'auth/user-not-found': 'No account with this email',
  'auth/email-already-in-use': 'This email already has an account - sign in instead', 'auth/weak-password': 'Password must be at least 6 characters',
  'auth/invalid-email': 'Please enter a valid email', 'auth/popup-closed-by-user': 'Google sign-in was cancelled', 'auth/network-request-failed': 'Network error - check your connection' };
function showGate(msg, done) {
  $('#modal').innerHTML = `<div class="mbox gate"><h3>VenturePilot AI</h3><p>${msg || 'Sign in to save your startup analyses'}</p>${msg ? '' : `<button class="btn gbtn" id="g-google">Continue with Google</button><div class="or">or use email</div>
  <input type="text" id="g-name" placeholder="Your name (for sign up)"><input type="email" id="g-mail" placeholder="Email"><input type="password" id="g-pw" placeholder="Password (min 6 characters)">
  <div class="mrow" style="justify-content:center;margin-top:4px"><button class="btn" id="g-in">Sign in</button><button class="btn g" id="g-up">Create account</button></div><div class="gerr" id="g-err"></div>`}</div>`;
  $('#modal').style.display = 'grid'; if (msg) return;
  const run = async fn => { try { $('#g-err').textContent = ''; await fn(); $('#modal').style.display = 'none'; done(); } catch (e) { $('#g-err').textContent = FBERR[e.code] || e.message; } };
  $('#g-google').onclick = () => run(() => S.fb.google());
  $('#g-in').onclick = () => run(() => S.fb.signin($('#g-mail').value.trim(), $('#g-pw').value));
  $('#g-up').onclick = () => run(() => S.fb.signup($('#g-name').value.trim(), $('#g-mail').value.trim(), $('#g-pw').value));
  $('#g-pw').onkeydown = e => { if (e.key === 'Enter') $('#g-in').click(); };
}
async function firebaseGate() {
  S.fb = await window.vpAuthReady;
  if (!S.fb) { showGate('Firebase is not configured yet. Add your web app keys to frontend/firebase-config.js (see docs/DEPLOYMENT_GUIDE.md).'); return false; }
  if (!S.fb.user()) await new Promise(res => showGate(null, res));
  const u = S.fb.user(); S.user = { id: u.uid, email: u.email, name: u.displayName || (u.email || 'Founder').split('@')[0], photo: u.photoURL };
  return true;
}
function setMe() {
  const n = S.user ? S.user.name : 'Guest', av = $('#me-av');
  $('#me-name').textContent = n; $('#me-role').textContent = S.user ? 'Founder' : 'Guest mode';
  av.innerHTML = S.user && S.user.photo ? `<img src="${esc(S.user.photo)}" alt="" referrerpolicy="no-referrer">` : esc(n.charAt(0).toUpperCase());
}
/* ---------- theme + init ---------- */
function setTheme(t) { localStorage.vp_theme = t; document.documentElement.classList.toggle('light', t === 'light'); }
/* Fit the whole dashboard into one screen (desktop): scale it to the available height. */
function fitDash() {
  const d = $('.dash'), tb = $('.topbar'); if (!d || !tb) return;
  d.style.zoom = 1; if (innerWidth <= 1180 || S.page !== 'Dashboard') return;
  const avail = innerHeight - tb.offsetHeight, h = d.offsetHeight; if (!h) return;
  d.style.zoom = Math.max(.62, Math.min(1.3, avail / h)).toFixed(3);
}
function initFx() {
  addEventListener('resize', fitDash); if (document.fonts) document.fonts.ready.then(fitDash); addEventListener('load', fitDash); setTimeout(fitDash, 400);
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .06 });
  $$('.reveal').forEach((el, i) => { el.style.transitionDelay = (i % 4) * 70 + 'ms'; io.observe(el); });
  $('#menu-btn').onclick = () => document.body.classList.toggle('nav-open'); $('#scrim').onclick = () => document.body.classList.remove('nav-open');
  $('#btn-fs').onclick = () => { if (!document.fullscreenElement) document.documentElement.requestFullscreen && document.documentElement.requestFullscreen(); else document.exitFullscreen(); };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const cv = $('#fx'), cx = cv.getContext('2d'), P = []; let W = 0, H = 0, k = Math.min(2, devicePixelRatio || 1);
  const size = () => { const r = cv.getBoundingClientRect(); W = cv.width = r.width * k; H = cv.height = r.height * k; };
  size(); addEventListener('resize', size);
  for (let i = 0; i < 46; i++) P.push({ x: Math.random(), y: Math.random(), r: Math.random() * 1.6 + .4, v: Math.random() * .0007 + .0002, a: Math.random() * .6 + .2 });
  (function loop() { cx.clearRect(0, 0, W, H); P.forEach(p => { p.y -= p.v; if (p.y < 0) { p.y = 1; p.x = Math.random(); } cx.beginPath(); cx.arc(p.x * W, p.y * H, p.r * k, 0, 6.3); cx.fillStyle = `rgba(167,139,250,${p.a})`; cx.fill(); }); requestAnimationFrame(loop); })();
}
async function init() {
  setTheme(localStorage.vp_theme || 'dark'); initFx();
  $$('nav a').forEach((a, i) => a.onclick = e => { e.preventDefault(); go(NAV[i]); });
  $('#btn-start').onclick = () => openStart(); $('#btn-demo').onclick = () => openStart(SAMPLE);
  $('#btn-export').onclick = async () => { const c = S.rec.find(r => r.status === 'completed'); if (c) pdf(c.id); else toast('No approved report yet - approve an analysis first', 1); };
  $$('.ag').forEach(a => a.onclick = () => go('AI Agents'));
  const lk = $$('.lnk'); lk[0].onclick = () => { S.tab = 'canvas'; go('Reports'); }; lk[1].onclick = () => go('Reports');
  $$('.bmc div').forEach(d => d.onclick = () => { S.tab = 'canvas'; go('Reports'); });
  $$('.kpi').forEach(k => k.onclick = () => go('Reports')); $('.mt').onclick = () => go('Market Intelligence');
  $('#recent').onclick = e => { const d = e.target.closest('[data-pdf]'); if (d) return pdf(d.dataset.pdf); const o = e.target.closest('[data-open]'); if (o) openSess(o.dataset.open); };
  $('.bell').onclick = () => { const a = S.rec.find(r => r.status === 'awaiting_approval'); if (a) openSess(a.id, 'Investor Pitch'); else toast('No analyses waiting for approval'); };
  $('#hot-pro').onclick = () => toast('Pro plans are coming soon'); $('#hot-me').onclick = () => go('Settings');
  $('#hot-theme').onclick = () => setTheme(document.documentElement.classList.contains('light') ? 'dark' : 'light');
  $('#search').onkeydown = e => { if (e.key === 'Enter') { S.q = e.target.value.trim(); go('Reports'); } };
  document.addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); $('#search').focus(); } });
  try { S.health = await jget('/api/health'); } catch (e) { toast(e.message, 1); }
  if (S.health && !S.health.providers.length) toast(NO_KEY, 1);
  if (S.health && S.health.auth_mode === 'firebase') { if (!(await firebaseGate())) return; }
  else { S.fb = null; try { const me = await jget('/api/auth/me'); S.user = me.id === 'guest' ? null : me; } catch (e) {} }
  document.addEventListener('click', e => { if (e.target.id === 'ag-retry') drive(S.cur); });
  if (S.cur) { try { const s = await loadSess(S.cur); if (s.status === 'queued' || s.status === 'running') track(S.cur); } catch (e) { S.cur = ''; } }
  go('Dashboard');
}
window.VP = { S, go, openStart, startAnalysis, loadSess };
init();
})();
