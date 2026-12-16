#!/usr/bin/env python3
"""Fork-C multi-workflow case studies for saizul.com (FREE models only, fictional sample data only).
 stock   · AI Inventory Demand Forecast & Reorder Planner (szCsStk*)
 meeting · AI Meeting Notes to Tasks & Follow-ups         (szCsMeet*)
Each project = 5 workflows:
  main      GET /webhook/<path> (custom web UI) + POST /webhook/<path>-api (JSON API) + sub-trigger for the form entry
  3 subs    called with Execute Workflow
  form      public n8n form /form/demo-<path> (a Form Trigger cannot share a workflow with Respond to Webhook nodes)
Usage: SZ_OUT=outdir python3 projects_c.py [stock meeting]
"""
import sys, uuid, json
from szlib import *
import ui_c

N8N_URL = "https://n8n.saizul.com"
GH = "https://github.com/saizul/"
REPO_STOCK = "n8n-ai-inventory-demand-forecast"
REPO_MEET = "n8n-ai-meeting-notes-to-tasks"


# ---------------------------------------------------------------- shared helpers
def arch_note(wf, text, h=320):
    wf.note(text, [-480, -440], 470, h)


def model_js():
    return "ctx.models = (ctx.models || []).concat(String(r.model || 'free model').replace(/^.*\\//, ''));\n"


GUARD = "if (!ctx || !ctx.ok) throw new Error('Skipped because an earlier step failed.');\n"


def ai_sub(wid, name, note, brief_js, parse_js, note_h=240):
    """trigger -> Brief (defines gbody) -> free LLM (Groq -> OpenRouter :free) -> Validate + guard."""
    wf = WF(name, wid)
    wf.note(note, [-460, -320], 440, note_h)
    wf.sub_trigger([0, 0])
    wf.code("Brief", "const ctx = $input.first().json.ctx;\n" + GUARD + brief_js + "\nreturn [{ json: { ctx, gbody } }];", [220, 0])
    llm = "Free LLM (Groq gpt-oss → OpenRouter :free)"
    wf.llm(llm, [440, 0])
    wf.code("Validate + guard", "const ctx = $('Brief').first().json.ctx; const r = $input.first().json;\n" + model_js() + parse_js + "\nreturn [{ json: { ctx } }];", [660, 0])
    wf.chain("Called by parent workflow", "Brief", llm, "Validate + guard")
    return wf.dump()


def code_sub(wid, name, note, js, label="Rules engine (code only)", note_h=240):
    wf = WF(name, wid)
    wf.note(note, [-460, -320], 440, note_h)
    wf.sub_trigger([0, 0])
    wf.code(label, "const ctx = $input.first().json.ctx;\n" + GUARD + js + "\nreturn [{ json: { ctx } }];", [220, 0])
    wf.chain("Called by parent workflow", label)
    return wf.dump()


def webhook(wf, name, path, method, pos):
    opts = {"allowedOrigins": "*"} if method == "POST" else {}
    return wf.add(name, "n8n-nodes-base.webhook", 2, {
        "httpMethod": method, "path": path, "responseMode": "responseNode", "options": opts,
    }, pos, webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "sz-" + path + method)))


def respond_html(wf, name, html, pos):
    return wf.add(name, "n8n-nodes-base.respondToWebhook", 1.1, {
        "respondWith": "text", "responseBody": html,
        "options": {"responseHeaders": {"entries": [{"name": "Content-Type", "value": "text/html; charset=utf-8"},
                                                    {"name": "Cache-Control", "value": "public, max-age=300"}]}}}, pos)


def respond_json(wf, name, pos):
    return wf.add(name, "n8n-nodes-base.respondToWebhook", 1.1, {
        "respondWith": "json", "responseBody": "={{ JSON.stringify($json.api) }}",
        "options": {"responseHeaders": {"entries": [{"name": "Cache-Control", "value": "no-store"}]}}}, pos)


def multi_main(wf, ui_path, api_path, ui_html, start_js, calls, render_js, rate=(15, 60)):
    """GET UI | POST API | form sub-trigger -> Start -> SW1..SW3 -> Render -> IF api -> JSON | back to form.
    Errors anywhere continue as {error} items and come back as a friendly message."""
    webhook(wf, "Web UI (GET)", ui_path, "GET", [0, -380])
    respond_html(wf, "Serve the web UI", ui_html, [220, -380])
    wf.link("Web UI (GET)", "Serve the web UI")
    webhook(wf, "Web UI API (POST)", api_path, "POST", [0, 200])
    wf.sub_trigger([0, 0], name="Called by the form entry workflow")
    wf.code("Start + validate", RATE(*rate) + r"""
const j = $input.first().json;
const via = (j.headers && j.body !== undefined) ? 'api' : 'form';
const f = via === 'api' ? (typeof j.body === 'string' ? JSON.parse(j.body || '{}') : (j.body || {})) : j;
const t0 = Date.now();
""" + start_js, [220, 0])
    wf.nodes[-1]["onError"] = "continueRegularOutput"
    wf.link("Called by the form entry workflow", "Start + validate")
    wf.link("Web UI API (POST)", "Start + validate")
    prev, x, names = "Start + validate", 220, ["Start + validate"]
    for label, wid in calls:
        x += 220
        n = wf.call(label, wid, [x, 0])
        wf.nodes[-1]["onError"] = "continueRegularOutput"
        wf.link(prev, n); prev = n; names.append(n)
    x += 220
    errs = json.dumps(names)
    wf.code("Render result", r"""
let err = '';
for (const n of __ERRS__) { try { const its = $(n).all(); if (its.length && its.every(it => it.json && it.json.error && !it.json.ctx)) { const e = its[0].json.error; err = String(e.message || e); } } catch (e) {} if (err) break; }
if (!err && !(($input.first().json || {}).ctx || {}).ok) err = String((($input.first().json || {}).error) || 'The pipeline failed.');
const via = (() => { try { const s = $('Start + validate').first().json; return (s.ctx && s.ctx.via) || ($('Web UI API (POST)').isExecuted ? 'api' : 'form'); } catch (e) { return 'form'; } })();
const clean = m => String(m).replace(/^.*?Error:\s*/, '').replace(/\s*\[line \d+\]\s*$/, '').slice(0, 300);
if (err) {
  const msg = clean(err);
  return [{ json: { via, api: { ok: false, error: msg }, html: '<div ' + CARD + '><b>Something went wrong</b>' + P(esc(msg)) + P('Please go back and try again in a minute.') + '</div>' + FOOT } }];
}
const ctx = $input.first().json.ctx;
const engine = [...new Set(ctx.models || [])].join(' + ') || 'code only';
const seconds = Math.round((Date.now() - ctx.t0) / 100) / 10;
""".replace("__ERRS__", errs) + render_js + "\nreturn [{ json: { via, html, api: { ok: true, result } } }];", [x, 0])
    wf.link(prev, "Render result")
    wf.add("Came from the web UI?", "n8n-nodes-base.if", 2.2, {
        "conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
                       "conditions": [{"id": "via-api", "leftValue": "={{ $json.via }}", "rightValue": "api",
                                       "operator": {"type": "string", "operation": "equals"}}], "combinator": "and"},
        "options": {}}, [x + 220, 0])
    wf.link("Render result", "Came from the web UI?")
    respond_json(wf, "Answer the web UI (JSON)", [x + 440, -120])
    wf.link("Came from the web UI?", "Answer the web UI (JSON)", 0)
    wf.add("Return result to the form", "n8n-nodes-base.noOp", 1, {}, [x + 440, 120])
    wf.link("Came from the web UI?", "Return result to the form", 1)


def form_entry(wid, name, main_id, title, desc, path, fields, button, result_title):
    f = WF(name, wid)
    f.note("## Form entry\nPublic n8n form `/form/" + path + "`. It hands the answers to the main workflow (which also serves the custom web UI and its JSON API) and shows the server-rendered result page.\n\nA Form Trigger cannot share a workflow with Respond to Webhook nodes, so the form lives in this small workflow.", [-460, -320], 440, 230)
    form_trigger(f, title, desc, path, fields, [0, 0], button)
    f.call("Run the main workflow", main_id, [220, 0])
    completion(f, "Show result", "={{ $json.html }}", [440, 0], result_title)
    f.chain("Demo form", "Run the main workflow", "Show result")
    return f.dump()


MONEY_STRIP = r"""const noMoney = s => String(s || '').replace(/(BDT|USD|Tk\.?|taka|টাকা|৳|\$)\s?[\d০-৯][\d০-৯,.]*(\s?(lakh|lac|k|thousand|লাখ|হাজার))?/gi, '').replace(/[\d০-৯][\d০-৯,.]*\s?(lakh|lac|লাখ|হাজার)\s?(taka|টাকা)?/gi, '');
"""

# ============================================================================================
# C1 · AI Inventory Demand Forecast & Reorder Planner
# ============================================================================================
EVENTS = [
    {"name": "Ramadan 2026", "kind": "ramadan", "start": "2026-02-18", "end": "2026-03-19"},
    {"name": "Eid ul-Fitr 2026", "kind": "eid_fitr", "start": "2026-03-14", "end": "2026-03-21"},
    {"name": "Eid ul-Adha 2026", "kind": "eid_adha", "start": "2026-05-20", "end": "2026-05-28"},
    {"name": "Ramadan 2027", "kind": "ramadan", "start": "2027-02-08", "end": "2027-03-09"},
    {"name": "Eid ul-Fitr 2027", "kind": "eid_fitr", "start": "2027-03-04", "end": "2027-03-11"},
    {"name": "Eid ul-Adha 2027", "kind": "eid_adha", "start": "2027-05-10", "end": "2027-05-18"},
    {"name": "Ramadan 2028", "kind": "ramadan", "start": "2028-01-28", "end": "2028-02-26"},
    {"name": "Eid ul-Fitr 2028", "kind": "eid_fitr", "start": "2028-02-21", "end": "2028-02-28"},
    {"name": "Eid ul-Adha 2028", "kind": "eid_adha", "start": "2028-04-28", "end": "2028-05-06"},
]
UPLIFT = {
    "ramadan": {"Dates & dry fruits": 3.2, "Lentils & chickpeas": 1.9, "Edible oil": 1.5, "Sugar & flour": 1.4, "Beverages": 1.6, "Rice": 1.1,
                "Spices": 1.2, "Dairy": 1.15, "Vermicelli & dessert": 1.3, "Snacks": 0.85, "Personal care": 1.0, "Clothing & fashion": 1.5, "_": 1.1},
    "eid_fitr": {"Vermicelli & dessert": 3.0, "Spices": 1.8, "Dairy": 1.6, "Rice": 1.5, "Beverages": 1.5, "Personal care": 1.3, "Snacks": 1.4,
                 "Edible oil": 1.25, "Sugar & flour": 1.3, "Dates & dry fruits": 1.4, "Clothing & fashion": 2.6, "_": 1.15},
    "eid_adha": {"Spices": 2.2, "Edible oil": 1.5, "Rice": 1.4, "Dairy": 1.2, "Vermicelli & dessert": 1.6, "Clothing & fashion": 1.3, "_": 1.1},
}
CATKW = [
    ["Dates & dry fruits", "date|khejur|খেজুর|dry ?fruit|raisin|kismis|nut|almond|cashew"],
    ["Lentils & chickpeas", "lentil|dal\\b|daal|ডাল|chickpea|chola|ছোলা|pulse|masoor|mung"],
    ["Edible oil", "oil|tel\\b|তেল|ghee"],
    ["Sugar & flour", "sugar|chini|চিনি|flour|atta|ata\\b|maida|suji|আটা|ময়দা"],
    ["Rice", "rice|chal\\b|chaal|চাল|polao|basmati|miniket|chinigura"],
    ["Spices", "spice|masala|moshla|মসলা|মশলা|chili|turmeric|cumin|garam"],
    ["Dairy", "milk|dairy|দুধ|butter|cheese|yogurt|doi\\b"],
    ["Vermicelli & dessert", "semai|semia|vermicelli|সেমাই|dessert|custard|firni|sweet"],
    ["Beverages", "beverage|drink|juice|sherbet|syrup|soda|tea|coffee|water"],
    ["Snacks", "snack|chips|biscuit|chanachur|চানাচুর|noodle|cake"],
    ["Personal care", "soap|shampoo|personal|cosmetic|toothpaste|detergent|lotion"],
    ["Clothing & fashion", "panjabi|punjabi|saree|sari|shalwar|kameez|kurti|dress|shirt|t-shirt|cloth|fashion|three.?piece|lungi|shoe|sandal|hijab|borka|abaya|jeans"],
]

STOCK_START = r"""
const raw = String(pick(f, 'csv', 'Weekly sales history (CSV)') || '').trim().slice(0, 80000);
if (raw.split(/\r?\n/).filter(l => l.trim()).length < 3) throw new Error('Please paste the sales CSV (a header row and at least 2 products) or press Load sample.');
function parseCsv(t){ const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < t.length; i++) { const c = t[i];
    if (q) { if (c === '"') { if (t[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true; else if (c === ',' || c === ';' || c === '\t') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && t[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; } else cell += c; }
  row.push(cell); rows.push(row); return rows.map(r => r.map(x => x.trim())).filter(r => r.some(x => x)); }
const rows = parseCsv(raw);
const head = rows[0].map(h => h.toLowerCase().replace(/[^a-z0-9-]+/g, '_').replace(/^_+|_+$/g, ''));
const col = (...names) => { for (const n of names) { const i = head.indexOf(n); if (i >= 0) return i; } return -1; };
const C = { sku: col('sku', 'code', 'item_code', 'product_code'), name: col('name', 'product', 'item', 'product_name'), cat: col('category', 'cat', 'group'),
  sup: col('supplier', 'vendor'), cost: col('unit_cost', 'cost', 'buy_price', 'purchase_price'), price: col('unit_price', 'price', 'sell_price', 'selling_price', 'mrp'),
  oh: col('on_hand', 'stock', 'stock_on_hand', 'qty_on_hand', 'in_stock'), oo: col('on_order', 'incoming', 'ordered'), lead: col('lead_time_days', 'lead_time', 'lead_days', 'lead'), moq: col('moq', 'pack', 'pack_size', 'min_order') };
const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(String(s).trim()) && !isNaN(Date.parse(String(s).trim()));
const wcols = rows[0].map((h, i) => (isDate(h) || /^w(k|eek)?_?\d+$/.test(head[i])) ? i : -1).filter(i => i >= 0);
if (C.sku < 0 && C.name < 0) throw new Error('The CSV needs a "sku" or "name" column.');
if (C.oh < 0) throw new Error('The CSV needs an "on_hand" column (current stock).');
if (wcols.length < 6) throw new Error('Please include at least 6 weekly sales columns (header = week start date like 2026-09-20, oldest first).');
const wsel = wcols.slice(-26);
let weeks;
if (wsel.every(i => isDate(rows[0][i]))) {
  weeks = wsel.map(i => rows[0][i].trim());
  for (let k = 1; k < weeks.length; k++) if (weeks[k] <= weeks[k - 1]) throw new Error('Week columns must be in date order, oldest first.');
} else {
  const now = new Date(Date.now() + 6 * 3600e3); now.setUTCHours(0, 0, 0, 0);
  const lastWeek = now.getTime() - (now.getUTCDay() + 7) * 864e5;
  weeks = wsel.map((_, k) => new Date(lastWeek - (wsel.length - 1 - k) * 7 * 864e5).toISOString().slice(0, 10));
}
const num = (v, d) => { const x = Number(String(v ?? '').replace(/[, ]/g, '')); return String(v ?? '').trim() !== '' && isFinite(x) && x >= 0 ? x : d; };
const items = [], seen = new Set();
for (const r of rows.slice(1, 41)) {
  const name = clip(C.name >= 0 ? r[C.name] : r[C.sku], 60); const sku = clip((C.sku >= 0 ? r[C.sku] : '') || name, 30);
  if (!name || seen.has(sku)) continue; seen.add(sku);
  items.push({ sku, name, category: clip(C.cat >= 0 ? r[C.cat] : '', 40) || 'General', supplier: clip(C.sup >= 0 ? r[C.sup] : '', 60) || 'Main supplier',
    unit_cost: num(r[C.cost], 0), unit_price: num(r[C.price], 0), on_hand: Math.round(num(r[C.oh], 0)), on_order: Math.round(C.oo >= 0 ? num(r[C.oo], 0) : 0),
    lead: Math.max(1, Math.min(120, Math.round(C.lead >= 0 ? num(r[C.lead], 7) : 7))), moq: Math.max(1, Math.round(C.moq >= 0 ? num(r[C.moq], 1) : 1)),
    hist: wsel.map(i => Math.round(num(r[i], 0))) });
}
if (items.length < 2) throw new Error('Please include at least 2 products with weekly sales numbers.');
if (items.every(x => x.hist.every(v => v === 0))) throw new Error('All sales numbers are zero. Please check the weekly columns.');
const sv = String(pick(f, 'service', 'Service level') || '95').slice(0, 2); const service = ['90', '95', '98'].includes(sv) ? sv : '95';
const hz = parseInt(pick(f, 'horizon', 'Forecast horizon')); const horizon = [8, 12, 16].includes(hz) ? hz : 12;
const fest = String(pick(f, 'festival', 'Ramadan / Eid uplift') || 'Normal'); const intensity = /off/i.test(fest) ? 0 : /strong/i.test(fest) ? 1.4 : 1;
const cy = parseInt(pick(f, 'cycle', 'You order every')); const cycle = [1, 2, 4].includes(cy) ? cy : 1;
const budget = Math.round(num(pick(f, 'budget', 'Cash budget, BDT (optional)'), 0));
const language = /bang/i.test(pick(f, 'language', 'Supplier messages in')) ? 'Bangla' : 'English';
const shop = clip(String(pick(f, 'shop', 'Shop name (fictional)') || '').trim() || 'Demo shop', 80);
return [{ json: { ctx: { ok: true, via, t0, shop, weeks, items, service, horizon, intensity, festival: intensity === 0 ? 'Off' : intensity > 1 ? 'Strong' : 'Normal', cycle, budget, language, truncated: rows.length - 1 > 40, models: [] } } }];
"""

FORECAST_JS = r"""
const EV = __EVENTS__, UP = __UPLIFT__, CATKW = __CATKW__;
const Z = { '90': 1.28, '95': 1.65, '98': 2.05 }[ctx.service] || 1.65;
const HZ = ctx.horizon, R = ctx.cycle, K = ctx.intensity, DAY = 864e5;
const iso = t => new Date(t).toISOString().slice(0, 10);
const mean = a => a.length ? a.reduce((s, x) => s + x, 0) / a.length : 0;
const median = a => { const b = [...a].sort((x, y) => x - y), m = b.length >> 1; return b.length ? (b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2) : 0; };
const sd = a => { const m = mean(a); return Math.sqrt(mean(a.map(x => (x - m) ** 2))); };
const r1 = v => Math.round(v * 10) / 10;
const canon = c => { const s = String(c || ''); for (const [k, re] of CATKW) { if (s.toLowerCase() === k.toLowerCase() || new RegExp(re, 'i').test(s)) return k; } return '_'; };
const last = Date.parse(ctx.weeks[ctx.weeks.length - 1] + 'T00:00:00Z');
const start = last + 7 * DAY;                       // first forecast day = the day after the last sales week
const fweeks = Array.from({ length: HZ }, (_, k) => start + k * 7 * DAY);
const evFactor = (cat, ws) => { let f = 1, tag = '';
  for (const e of EV) { const a = Date.parse(e.start + 'T00:00:00Z'), b = Date.parse(e.end + 'T00:00:00Z') + DAY;
    const ov = Math.max(0, Math.min(ws + 7 * DAY, b) - Math.max(ws, a)) / (7 * DAY); if (!ov) continue;
    const tbl = UP[e.kind] || {}; const u = tbl[cat] !== undefined ? tbl[cat] : (tbl._ || 1);
    const g = 1 + (u - 1) * Math.min(1, ov * 1.15) * K; if (g > f) { f = g; tag = e.name; } }
  return { f, tag }; };
ctx.items = ctx.items.map(it => {
  const ucat = canon(it.category), h = it.hist;
  const med = median(h), mad = median(h.map(x => Math.abs(x - med))) || Math.max(1, med * 0.1);
  const anomalies = [];
  const clean = h.map((x, i) => {
    if (med >= 5 && x === 0) { anomalies.push({ week: ctx.weeks[i], qty: x, median: r1(med), type: 'Zero sales (possible stockout)' }); return med; }
    const z = (x - med) / (1.4826 * mad);
    if (Math.abs(z) > 3.5 && Math.abs(x - med) >= Math.max(5, med * 0.4)) { anomalies.push({ week: ctx.weeks[i], qty: x, median: r1(med), type: x > med ? 'Spike' : 'Dip' }); return med; }
    return x; });
  // remove past festival uplift from history weeks before averaging
  const deseason = clean.map((x, i) => { const e = evFactor(ucat, Date.parse(ctx.weeks[i] + 'T00:00:00Z')); return e.f > 1.05 ? x / e.f : x; });
  const base = Math.max(0, 0.6 * mean(deseason.slice(-4)) + 0.4 * mean(deseason.slice(-12)));
  const y = deseason.slice(-8), xm = (y.length - 1) / 2, ym = mean(y);
  const slope = y.reduce((s, v, i) => s + (i - xm) * (v - ym), 0) / (y.reduce((s, v, i) => s + (i - xm) ** 2, 0) || 1);
  const trend = base > 0 ? Math.max(-0.05, Math.min(0.05, slope / base)) : 0;
  const fc = fweeks.map((ws, k) => { const e = evFactor(ucat, ws); const b = Math.max(0, base * (1 + trend * (k + 1)));
    return { week: iso(ws), base: r1(b), qty: r1(b * e.f), event: e.f > 1.01 ? e.tag : '', factor: Math.round(e.f * 100) / 100 }; });
  const sigma = Math.max(sd(deseason), Math.sqrt(Math.max(base, 1)) * 0.5);
  const demandOver = w => { let s = 0, left = w; for (const q of fc) { if (left <= 0) break; s += q.qty * Math.min(1, left); left -= 1; } if (left > 0) s += fc[fc.length - 1].qty * left; return s; };
  const LT = it.lead / 7;
  const ss = Z * sigma * Math.sqrt(LT + R);
  const rop = demandOver(LT) + ss;
  const S = demandOver(LT + R) + ss;
  const pos = it.on_hand + it.on_order;
  let stock = it.on_hand, outDay = null;
  for (let d = 1; d <= HZ * 7; d++) { if (d === it.lead) stock += it.on_order; stock -= fc[Math.min(fc.length - 1, Math.floor((d - 1) / 7))].qty / 7; if (stock <= 0 && outDay === null) outDay = d; }
  const lostQty = Math.max(0, -stock);
  const avg4 = mean(fc.slice(0, 4).map(q => q.qty)) || 0.0001;
  const cover = Math.min(99, r1(it.on_hand / avg4));
  const roundUp = q => Math.ceil(Math.max(q, 0) / it.moq) * it.moq;
  let status = 'OK', qty = 0;
  if (pos <= rop) { qty = roundUp(Math.max(S - pos, it.moq)); status = (outDay !== null && outDay <= it.lead) ? 'Stockout risk' : 'Order now'; }
  else if (pos - demandOver(R) <= rop) { qty = roundUp(Math.max(S + demandOver(R) - pos, it.moq)); status = 'Order next cycle'; }
  else if (cover > 12 || (base < 5 && cover > 8)) status = 'Overstock';
  const peak = fc.reduce((a, q) => q.factor > a.factor ? q : a, { factor: 1, event: '' });
  const upW = fc.filter(q => q.factor > 1.05);
  const prebuy = upW.length ? Math.ceil(upW.reduce((s2, q) => s2 + q.qty - q.base, 0) / it.moq) * it.moq : 0;
  const prebuy_by = upW.length ? iso(Math.max(start, Date.parse(upW[0].week + 'T00:00:00Z') - (it.lead + 7) * DAY)) : '';
  return Object.assign({}, it, { ucat, hist_weeks: ctx.weeks, anomalies, base: r1(base), trend_pct: r1(trend * 100), fc, sigma: r1(sigma), ss: Math.ceil(ss), rop: Math.ceil(rop), order_up_to: Math.ceil(S),
    position: pos, cover, stockout_date: outDay === null ? '' : iso(start + (outDay - 1) * DAY), status, qty, cash: Math.round(qty * it.unit_cost),
    slow: (base < 5 && cover > 8) || trend <= -0.03, revenue_at_risk: Math.round(lostQty * it.unit_price), peak_factor: peak.factor, peak_event: peak.factor > 1.01 ? peak.event : '',
    prebuy, prebuy_by, prebuy_event: upW.length ? upW[0].event : '', prebuy_cash: Math.round(prebuy * it.unit_cost) });
});
const fcW = fweeks.map(iso);
ctx.series = { hist_weeks: ctx.weeks, fc_weeks: fcW,
  hist: ctx.weeks.map((_, i) => ctx.items.reduce((s, x) => s + x.hist[i], 0)),
  fc: fcW.map((_, k) => Math.round(ctx.items.reduce((s, x) => s + x.fc[k].qty, 0))),
  fc_base: fcW.map((_, k) => Math.round(ctx.items.reduce((s, x) => s + x.fc[k].base, 0))) };
const all = ctx.weeks.concat(fcW), lo = Date.parse(all[0] + 'T00:00:00Z'), hi = Date.parse(all[all.length - 1] + 'T00:00:00Z') + 7 * DAY;
ctx.events = EV.filter(e => K > 0 && Date.parse(e.end + 'T00:00:00Z') >= lo && Date.parse(e.start + 'T00:00:00Z') < hi && Date.parse(e.end + 'T00:00:00Z') >= start)
  .map(e => { const s = Date.parse(e.start + 'T00:00:00Z'); const wk = all.filter(w => Date.parse(w + 'T00:00:00Z') <= s).pop() || all[0]; return { name: e.name, start: e.start, end: e.end, start_week: wk }; });
const urgent = ctx.items.filter(x => x.status === 'Stockout risk' || x.status === 'Order now');
ctx.kpi = { products: ctx.items.length, stockout_risk: ctx.items.filter(x => x.status === 'Stockout risk').length, order_now: urgent.length,
  next_cycle: ctx.items.filter(x => x.status === 'Order next cycle').length, overstock: ctx.items.filter(x => x.status === 'Overstock' || x.slow).length,
  cash_urgent: urgent.reduce((s, x) => s + x.cash, 0), inventory_value: Math.round(ctx.items.reduce((s, x) => s + x.on_hand * x.unit_cost, 0)),
  revenue_4w: Math.round(ctx.items.reduce((s, x) => s + x.fc.slice(0, 4).reduce((a, q) => a + q.qty, 0) * x.unit_price, 0)),
  anomalies: ctx.items.reduce((s, x) => s + x.anomalies.length, 0), prebuy_cash: ctx.items.reduce((s, x) => s + x.prebuy_cash, 0) };
ctx.forecast_start = iso(start);
"""

INSIGHT_BRIEF = r"""
const compact = ctx.items.map(x => ({ sku: x.sku, name: x.name, category: x.category, avg_week: x.base, trend_pct: x.trend_pct, cover_weeks: x.cover, lead_days: x.lead, status: x.status,
  order_qty: x.qty, runs_out: x.stockout_date || 'not in horizon', festival_peak: x.peak_event ? x.peak_event + ' x' + x.peak_factor : 'none', festival_extra_units: x.prebuy, festival_order_by: x.prebuy_by,
  anomalies: x.anomalies.map(a => a.week + ': ' + a.type + ', sold ' + a.qty + ' vs usual ' + a.median) }));
""" + gbody(
    "`You are a retail inventory analyst for ${ctx.shop}, a fictional shop in Dhaka, Bangladesh. The forecast, safety stock, reorder points and order quantities below were calculated in code; never change or recalculate them. Forecast starts ${ctx.forecast_start}, horizon ${ctx.horizon} weeks, service level ${ctx.service}%, festival uplift ${ctx.festival} (Ramadan and Eid dates are approximate).\\nProducts: ${JSON.stringify(compact)}.\\nReturn: summary_en (3 sentences for the owner: biggest risk, biggest cash decision, the festival effect), summary_bn (2 sentences in Bangla, Bengali script), anomalies (one item for EVERY listed anomaly: {sku, week, explanation (one likely business reason, e.g. promotion, stockout, supplier delay, local event), action}), slow_movers (0-4 items {sku, why, action (e.g. bundle, discount, stop reordering)}) only for products with status Overstock or a negative trend, stockout_risks (items {sku, why, action}) only for status Stockout risk or Order now, actions (4-6 items {priority: High, Medium or Low, action (concrete, this week), owner (a role)}). Use only SKUs from the list. Keep each text under 30 words.`",
    schema=S({"summary_en": STR, "summary_bn": STR, "anomalies": LIST({"sku": STR, "week": STR, "explanation": STR, "action": STR}),
              "slow_movers": LIST({"sku": STR, "why": STR, "action": STR}), "stockout_risks": LIST({"sku": STR, "why": STR, "action": STR}),
              "actions": LIST({"priority": STR, "action": STR, "owner": STR})}), temp=0.3, max_tokens=4500)

INSIGHT_PARSE = r"""
const g = gjson(r) || {}; const by = {}; for (const x of ctx.items) by[x.sku.toUpperCase()] = x;
const get = s => by[String(s || '').trim().toUpperCase()];
const anom = []; for (const x of ctx.items) for (const a of x.anomalies) {
  const m = arr(g.anomalies).find(o => get(o.sku) === x && String(o.week || '').slice(0, 10) === a.week) || arr(g.anomalies).find(o => get(o.sku) === x) || {};
  anom.push({ sku: x.sku, name: x.name, week: a.week, type: a.type, qty: a.qty, median: a.median,
    explanation: clip(m.explanation, 220) || (a.type.startsWith('Zero') ? 'No sales although the product usually sells: most likely it was out of stock that week.' : a.type === 'Spike' ? 'Sales far above normal: likely a promotion, bulk buyer or local event.' : 'Sales far below normal: check stock, price and display.'),
    action: clip(m.action, 160) || 'Check the sales and stock records for that week.' }); }
const keep = (list, ok) => arr(list).map(o => ({ o, x: get(o.sku) })).filter(p => p.x && ok(p.x)).slice(0, 6).map(p => ({ sku: p.x.sku, name: p.x.name, why: clip(p.o.why, 220), action: clip(p.o.action, 180) }));
let slow = keep(g.slow_movers, x => x.status === 'Overstock' || x.slow);
for (const x of ctx.items.filter(x => (x.status === 'Overstock' || x.slow) && !slow.find(s => s.sku === x.sku)).slice(0, 4 - slow.length))
  slow.push({ sku: x.sku, name: x.name, why: x.cover + ' weeks of stock at the current sales rate' + (x.trend_pct < 0 ? ', sales falling ' + x.trend_pct + '% a week' : ''), action: x.cover > 6 ? 'Stop reordering, bundle or run a small discount.' : 'Sales are falling: order smaller quantities and check price and shelf position.' });
let risks = keep(g.stockout_risks, x => x.status === 'Stockout risk' || x.status === 'Order now');
for (const x of ctx.items.filter(x => x.status === 'Stockout risk' && !risks.find(s => s.sku === x.sku)))
  risks.push({ sku: x.sku, name: x.name, why: 'Runs out around ' + x.stockout_date + ', before a new order can arrive (' + x.lead + ' day lead time).', action: 'Order today and ask the supplier for a faster partial delivery.' });
const actions = arr(g.actions).slice(0, 6).map(a => ({ priority: ['High', 'Medium', 'Low'].includes(a.priority) ? a.priority : 'Medium', action: clip(a.action, 200), owner: clip(a.owner, 50) || 'Store manager' })).filter(a => a.action);
const summary_en = clip(g.summary_en, 700);
if (!summary_en && !actions.length) throw new Error('The free AI model returned an empty analysis. Please try again.');
ctx.insight = { summary_en: summary_en || ('Forecast built for ' + ctx.items.length + ' products. ' + ctx.kpi.order_now + ' need an order now.'), summary_bn: clip(g.summary_bn, 500), anomalies: anom, slow_movers: slow, stockout_risks: risks,
  actions: actions.length ? actions : [{ priority: 'High', action: 'Place the purchase orders below for every product marked Order now or Stockout risk.', owner: 'Store manager' }] };
"""

PO_BRIEF = r"""
const DAY = 864e5, iso = t => new Date(t).toISOString().slice(0, 10);
const todayT = Date.parse(new Date(Date.now() + 6 * 3600e3).toISOString().slice(0, 10) + 'T00:00:00Z');
const planT = Math.max(todayT, Date.parse(ctx.forecast_start + 'T00:00:00Z'));
const PR = { 'Stockout risk': 0, 'Order now': 1, 'Order next cycle': 2 };
const lines = ctx.items.filter(x => x.qty > 0).map(x => ({ sku: x.sku, name: x.name, supplier: x.supplier, qty: x.qty, unit_cost: x.unit_cost, cost: Math.round(x.qty * x.unit_cost), status: x.status, prio: PR[x.status],
  risk: x.revenue_at_risk, lead: x.lead, stockout: x.stockout_date })).sort((a, b) => a.prio - b.prio || b.risk - a.risk);
let used = 0; const deferred = [], planned = [], now = [];
for (const l of lines) { if (l.prio === 2) { planned.push(l); continue; } if (ctx.budget && l.prio === 1 && used + l.cost > ctx.budget) { deferred.push(l); continue; } used += l.cost; now.push(l); }
const sups = {}; for (const l of now) (sups[l.supplier] = sups[l.supplier] || []).push(l);
const ymd = iso(planT).replace(/-/g, '');
const suppliers = Object.entries(sups).map(([supplier, ls]) => {
  const code = supplier.split(/\s+/).map(w => w[0] || '').join('').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 3) || 'SUP';
  const need = Math.min(...ls.map(l => { const byLead = planT + l.lead * DAY; const byOut = l.stockout ? Date.parse(l.stockout + 'T00:00:00Z') - DAY : Infinity; return Math.min(byLead, byOut); }));
  return { supplier, po_no: 'PO-' + ymd + '-' + code, lines: ls, total: ls.reduce((s, l) => s + l.cost, 0), needed_by: iso(Math.max(planT + DAY, need)), asap: ls.some(l => l.status === 'Stockout risk') };
}).sort((a, b) => b.asap - a.asap || b.total - a.total);
const festival = ctx.items.filter(x => x.prebuy > 0).map(x => ({ sku: x.sku, name: x.name, supplier: x.supplier, event: x.prebuy_event, qty: x.prebuy, cost: x.prebuy_cash, order_by: x.prebuy_by }))
  .sort((a, b) => a.order_by < b.order_by ? -1 : 1);
ctx.po = { plan_date: iso(planT), suppliers, planned, deferred, festival, total_festival: festival.reduce((s, l) => s + l.cost, 0), total_now: used, budget: ctx.budget, over_budget: !!ctx.budget && used > ctx.budget,
  total_planned: planned.reduce((s, l) => s + l.cost, 0), total_deferred: deferred.reduce((s, l) => s + l.cost, 0) };
const brief = suppliers.map(s => ({ supplier: s.supplier, products: s.lines.map(l => l.name), urgent: s.asap }));
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script (polite, simple business Bangla)' : 'clear, polite business English';
""" + gbody(
    "`You write purchase-order messages for ${ctx.shop}, a fictional grocery or retail shop in Dhaka, to its suppliers. Write in ${L}.\\nSuppliers and the products we are ordering: ${JSON.stringify(brief.length ? brief : [{ supplier: 'none', products: [] }])}.\\nFor EVERY supplier return: supplier (exact name), email_subject (include the token [[PO_NO]]), email_body (greeting, one sentence asking them to confirm the order and delivery, then a line with only the token [[ORDER_LINES]], then a line asking for delivery by [[NEEDED_BY]], then a short thank-you and the sign-off \\\"${ctx.shop} purchasing team\\\"; if urgent is true politely ask for the fastest possible, even partial, delivery), whatsapp (max 45 words, friendly, must contain the tokens [[PO_NO]], [[ORDER_LINES]] and [[NEEDED_BY]]).\\nNever write any quantity, price, amount, currency or date yourself: the tokens are replaced by code. No emoji.`",
    schema=S({"messages": LIST({"supplier": STR, "email_subject": STR, "email_body": STR, "whatsapp": STR})}), temp=0.4, fast=True, max_tokens=4000)

PO_PARSE = MONEY_STRIP + r"""
const g = gjson(r) || {}; const msgs = arr(g.messages);
const fmt = v => Math.round(v).toLocaleString('en-US');
const EMOJI = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F000}-\u{1F2FF}]/gu;
const bn = ctx.language === 'Bangla';
ctx.po.suppliers = ctx.po.suppliers.map((s, i) => {
  const m = msgs.find(o => String(o.supplier || '').trim().toLowerCase() === s.supplier.toLowerCase()) || msgs[i] || {};
  const linesE = s.lines.map(l => '- ' + l.name + ' (' + l.sku + '): ' + fmt(l.qty) + ' pcs x BDT ' + fmt(l.unit_cost) + ' = BDT ' + fmt(l.cost)).join('\n') + '\nPO total: BDT ' + fmt(s.total);
  const linesW = s.lines.map(l => l.name + ' x ' + fmt(l.qty)).join(', ');
  const fill = (t, lines) => { let x = noMoney(String(t || '')).replace(EMOJI, '').trim(); if (!x.includes('[[ORDER_LINES]]')) x += '\n\n[[ORDER_LINES]]';
    return x.replace(/\[\[ORDER_LINES\]\]/g, lines).replace(/\[\[NEEDED_BY\]\]/g, s.needed_by).replace(/\[\[PO_NO\]\]/g, s.po_no).replace(/\[\[[A-Z_]+\]\]/g, '').replace(/[ \t]{2,}/g, ' ').replace(/ ([.,])/g, '$1').replace(/\n{3,}/g, '\n\n'); };
  let subject = clip(String(m.email_subject || '').replace(EMOJI, ''), 140), body = clip(m.email_body, 2000), wa = clip(m.whatsapp, 600), guard = '';
  if (body.replace(/\[\[[A-Z_]+\]\]/g, '').trim().length < 40) { guard = 'AI message missing, template used';
    body = bn ? 'প্রিয় ' + s.supplier + ',\n\nআমাদের নিচের অর্ডারটি গ্রহণ করে ডেলিভারির সময় নিশ্চিত করবেন।\n\n[[ORDER_LINES]]\n\n[[NEEDED_BY]] তারিখের মধ্যে ডেলিভারি দিলে ভালো হয়।\n\nধন্যবাদ,\n' + ctx.shop + ' purchasing team'
              : 'Dear ' + s.supplier + ',\n\nPlease confirm the order below and your delivery date.\n\n[[ORDER_LINES]]\n\nWe would need delivery by [[NEEDED_BY]].\n\nThank you,\n' + ctx.shop + ' purchasing team'; }
  if (!subject) subject = 'Purchase order [[PO_NO]] from ' + ctx.shop;
  if (wa.replace(/\[\[[A-Z_]+\]\]/g, '').trim().length < 15) wa = bn ? 'আসসালামু আলাইকুম, ' + ctx.shop + ' থেকে অর্ডার [[PO_NO]]: [[ORDER_LINES]]। [[NEEDED_BY]] এর মধ্যে ডেলিভারি দিতে পারবেন?' : 'Hello, new order [[PO_NO]] from ' + ctx.shop + ': [[ORDER_LINES]]. Can you deliver by [[NEEDED_BY]]? Thank you.';
  return Object.assign({}, s, { email_subject: fill(subject, '').replace(/\s+/g, ' ').trim(), email_body: fill(body, linesE), whatsapp: fill(wa, linesW).replace(/\n+/g, ' '), guard });
});
"""


def stock():
    ev, up, kw = json.dumps(EVENTS), json.dumps(UPLIFT), json.dumps(CATKW, ensure_ascii=False)
    code_sub("szCsStkFcast0001", "CS-S · Inventory · 1 Forecast engine (code only)",
             "## Sub-workflow 1 · Forecast engine (deterministic)\nNo AI here. For every product: anomaly weeks are found with a robust median test and smoothed out, past festival weeks are de-seasoned, then\n- **base demand** = 60% last-4-week average + 40% 12-week average, plus a capped trend\n- **festival uplift** by category for Ramadan, Eid ul-Fitr and Eid ul-Adha (approximate dates in a table)\n- **safety stock** = z x sigma x sqrt(lead time + review period)\n- **reorder point**, order-up-to level, MOQ rounding, weeks of cover and a day-by-day stockout simulation.",
             FORECAST_JS.replace("__EVENTS__", ev).replace("__UPLIFT__", up).replace("__CATKW__", kw), label="Forecast + safety stock + reorder point", note_h=300)
    ai_sub("szCsStkInsig0002", "CS-S · Inventory · 2 AI insights (anomalies, slow movers, stockout risk)",
           "## Sub-workflow 2 · AI insights\nThe free LLM gets the numbers from SW1 and only **explains** them: a likely reason and action for every anomaly week, slow movers and overstock, stockout risks and a short action list, with an owner summary in English and Bangla.\n\nGuard: only SKUs that exist and anomalies that code detected are kept; anything missing is filled with rule-based text, so the dashboard never shows an invented product.",
           INSIGHT_BRIEF, INSIGHT_PARSE)
    ai_sub("szCsStkPurch0003", "CS-S · Inventory · 3 Purchase orders + supplier messages",
           "## Sub-workflow 3 · Purchase orders\n**Code** picks the order lines (stockout risk first, then order now by revenue at risk), applies the cash budget, groups lines by supplier, numbers each PO and sets a needed-by date from lead time and stockout date.\n\nThe free LLM only writes the email and WhatsApp text with tokens; code strips any amount it writes and inserts the real lines, totals, PO number and date.",
           PO_BRIEF, PO_PARSE)

    wf = WF("CASE S · AI Inventory Demand Forecast & Reorder Planner (public demo · main)", "szCsStkMain00001")
    arch_note(wf, "## AI Inventory Demand Forecast & Reorder Planner\nEntry points: custom web UI `GET /webhook/inventory-forecast`, its JSON API `POST /webhook/inventory-forecast-api`, and the public n8n form `/form/demo-inventory-forecast` (separate form-entry workflow).\n\nStart (CSV parse + validation + rate limit) → **SW1** forecast engine in code (moving average, trend, Ramadan/Eid uplift, safety stock, reorder point) → **SW2** AI insights → **SW3** POs by supplier (code) + email/WhatsApp drafts (AI) → dashboard.\n\nIn production: sales come from the POS or Google Sheets every Sunday night, POs go to suppliers by email/WhatsApp after one approval tap. Fictional data · free models.", h=360)
    calls = [("SW1 · Forecast engine (code)", "szCsStkFcast0001"), ("SW2 · AI insights", "szCsStkInsig0002"), ("SW3 · Purchase orders + messages", "szCsStkPurch0003")]
    multi_main(wf, "inventory-forecast", "inventory-forecast-api", ui_c.stock_html(N8N_URL + "/webhook/inventory-forecast-api", GH + REPO_STOCK), STOCK_START, calls, r"""
const k = ctx.kpi, ins = ctx.insight, po = ctx.po;
const m = v => 'BDT ' + Math.round(v).toLocaleString('en-US');
const result = { shop: ctx.shop, plan_date: po.plan_date, forecast_start: ctx.forecast_start, horizon: ctx.horizon, service: ctx.service, festival: ctx.festival, cycle: ctx.cycle,
  items: ctx.items.map(x => ({ sku: x.sku, name: x.name, category: x.category, supplier: x.supplier, unit_cost: x.unit_cost, unit_price: x.unit_price, on_hand: x.on_hand, on_order: x.on_order, lead: x.lead, moq: x.moq,
    hist: x.hist, hist_weeks: x.hist_weeks, anomalies: x.anomalies, base: x.base, trend_pct: x.trend_pct, fc: x.fc, ss: x.ss, rop: x.rop, order_up_to: x.order_up_to, cover: x.cover, stockout_date: x.stockout_date,
    status: x.status, qty: x.qty, cash: x.cash, slow: x.slow, revenue_at_risk: x.revenue_at_risk, peak_event: x.peak_event, peak_factor: x.peak_factor, prebuy: x.prebuy, prebuy_by: x.prebuy_by, prebuy_event: x.prebuy_event })),
  series: ctx.series, events: ctx.events, kpi: k, insight: ins, po, truncated: ctx.truncated, engine, seconds };
const stc = { 'Stockout risk': '#d93a3f', 'Order now': '#c27c0e', 'Order next cycle': '#2e6fd8', 'Overstock': '#6a4fd6', 'OK': '#1f9d55' };
const html = '<div style="text-align:center">' + BADGE(k.stockout_risk + ' stockout risk', '#d93a3f') + ' ' + BADGE(k.order_now + ' to order now', '#c27c0e') + ' ' + BADGE('Cash now ' + m(po.total_now), '#0a84ff') + '</div>' +
  '<div ' + CARD + '><b>Summary · ' + esc(ctx.shop) + '</b>' + P(esc(ins.summary_en)) + P(esc(ins.summary_bn)) + TABLE([['Forecast', ctx.horizon + ' weeks from ' + ctx.forecast_start + ', service level ' + ctx.service + '%, festival uplift ' + ctx.festival], ['Stock on hand (cost)', m(k.inventory_value)], ['Forecast revenue, next 4 weeks', m(k.revenue_4w)], ['Festival windows', ctx.events.map(e => e.name + ' (' + e.start + ')').join(', ') || 'none in horizon']]) + '</div>' +
  '<div ' + CARD + '><b>Reorder plan</b>' + GRID(['Product', 'Avg/wk', 'Cover', 'Safety stock', 'Reorder point', 'Status', 'Order'], ctx.items.map(x => [esc(x.name) + '<br><small>' + esc(x.sku) + ' · ' + esc(x.supplier) + '</small>', String(x.base), x.cover + ' wk', String(x.ss), String(x.rop), '<b style="color:' + stc[x.status] + '">' + esc(x.status) + '</b>' + (x.stockout_date ? '<br><small>out ~' + x.stockout_date + '</small>' : ''), x.qty ? String(x.qty) : '-'])) + '</div>' +
  '<div ' + CARD + '><b>AI insights</b>' + H('Anomalies') + UL(ins.anomalies.map(a => a.name + ' (' + a.week + ', ' + a.type + '): ' + a.explanation)) + H('Stockout risks') + UL(ins.stockout_risks.map(a => a.name + ': ' + a.why + ' ' + a.action)) + H('Slow movers') + UL(ins.slow_movers.map(a => a.name + ': ' + a.why + ' ' + a.action)) + H('Actions') + UL(ins.actions.map(a => a.priority + ': ' + a.action + ' (' + a.owner + ')')) + '</div>' +
  (po.festival.length ? '<div ' + CARD + '><b>Festival stock build (Ramadan / Eid)</b>' + GRID(['Product', 'Festival', 'Extra units', 'Cash', 'Order by'], po.festival.map(l => [esc(l.name), esc(l.event), String(l.qty), m(l.cost), esc(l.order_by)])) + '</div>' : '') +
  po.suppliers.map(s => '<div ' + CARD + '><b>' + esc(s.po_no) + ' · ' + esc(s.supplier) + ' · ' + m(s.total) + '</b>' + P('<small>Needed by ' + esc(s.needed_by) + '</small>') + GRID(['Product', 'Qty', 'Unit cost', 'Total'], s.lines.map(l => [esc(l.name), String(l.qty), String(l.unit_cost), String(l.cost)])) + H('Email') + P(nl2br('Subject: ' + s.email_subject + '\n\n' + s.email_body)) + H('WhatsApp') + P(esc(s.whatsapp)) + '</div>').join('') +
  P('<small>Charts, sparklines and a PO CSV download: <a href="https://n8n.saizul.com/webhook/inventory-forecast">open the custom dashboard</a>.</small>') + FOOT;""")
    wf.dump()
    form_entry("szCsStkForm00001", "CS-S · Inventory · Form entry (public n8n form)", "szCsStkMain00001", "AI Inventory Demand Forecast & Reorder Planner · live demo",
               "Paste weekly sales history as CSV (fictional data). Five connected n8n workflows forecast demand with a Ramadan and Eid uplift, calculate safety stock, reorder points and order quantities in code, explain anomalies with free AI and draft purchase orders by supplier. A 12-week sample for a fictional Dhaka grocery shop is pre-filled.\n\nCharts and CSV export in the custom dashboard: " + N8N_URL + "/webhook/inventory-forecast",
               "demo-inventory-forecast", [
                   field("Shop name (fictional)", "shop", extra={"defaultValue": "Mirpur Fresh Mart"}),
                   field("Weekly sales history (CSV)", "csv", "textarea", required=True, extra={"defaultValue": ui_c.SAMPLE_CSV}),
                   field("Service level", "service", "dropdown", options=["95% (standard)", "90% (lean)", "98% (never run out)"]),
                   field("Forecast horizon", "horizon", "dropdown", options=["12 weeks", "8 weeks", "16 weeks"]),
                   field("Ramadan / Eid uplift", "festival", "dropdown", options=["Normal", "Strong", "Off"]),
                   field("You order every", "cycle", "dropdown", options=["1 week", "2 weeks", "4 weeks"]),
                   field("Cash budget, BDT (optional)", "budget", "number", placeholder="250000"),
                   field("Supplier messages in", "language", "dropdown", options=["English", "Bangla"]),
               ], "Build forecast", "Reorder plan ready")
    return wf.id


# ============================================================================================
# C2 · AI Meeting Notes to Tasks & Follow-ups
# ============================================================================================
HOLIDAYS = {
    "2026-12-16": "Victory Day", "2026-12-25": "Christmas Day",
    "2027-02-21": "Language Martyrs' Day", "2027-03-09": "Eid ul-Fitr holiday (approx.)", "2027-03-10": "Eid ul-Fitr (approx.)",
    "2027-03-11": "Eid ul-Fitr holiday (approx.)", "2027-03-26": "Independence Day", "2027-04-14": "Pohela Boishakh", "2027-05-01": "May Day",
    "2027-05-16": "Eid ul-Adha holiday (approx.)", "2027-05-17": "Eid ul-Adha (approx.)", "2027-05-18": "Eid ul-Adha holiday (approx.)",
    "2027-05-20": "Buddha Purnima (approx.)", "2027-08-05": "July Mass Uprising Day", "2027-08-25": "Janmashtami (approx.)",
    "2027-10-16": "Durga Puja (approx.)", "2027-12-16": "Victory Day", "2027-12-25": "Christmas Day",
}

DATE_LIB = r"""
const HOL = __HOL__, DAY = 864e5;
const iso = t => new Date(t).toISOString().slice(0, 10);
const wd = t => new Date(t).getUTCDay();
const isWork = t => wd(t) !== 5 && wd(t) !== 6 && !HOL[iso(t)];
const base = Date.parse(ctx.date + 'T00:00:00Z');
const addWork = (t, n) => { let x = t, k = 0; while (k < n) { x += DAY; if (isWork(x)) k++; } return x; };
const WDN = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const nice = s => { const d = new Date(s + 'T00:00:00Z'); return WDN[d.getUTCDay()].slice(0, 3) + ' ' + d.getUTCDate() + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()] + ' ' + d.getUTCFullYear(); };
"""

MEET_START = r"""
const tr0 = String(pick(f, 'transcript', 'Transcript or notes') || '').trim();
if (tr0.length < 120) throw new Error('Please paste the meeting transcript or notes (a few lines at least) or press Load sample.');
const transcript = clip(tr0, 14000).replace(/\+?\b(?:88)?01[3-9]\d{2}[\s-]?\d{3}[\s-]?\d{3}\b/g, '[phone]').replace(/\+\d{1,3}[\s-]?\d[\d\s-]{7,}\d/g, '[phone]');
const ppl = s => String(s || '').split(/\r?\n|;/).map(l => l.trim()).filter(Boolean).slice(0, 15).map(l => { const p = l.split('|').map(x => x.trim());
  const email = p.find(x => /^[\w.+-]+@[\w-]+(\.[\w-]+)+$/.test(x)) || '';
  return { name: clip(p[0].replace(/^[-*•\d.)\s]+/, ''), 50), role: clip(p.length > 1 && p[1] !== email ? p[1] : '', 60), email: clip(email, 80) }; }).filter(p => p.name.length >= 2 && !/@/.test(p.name));
const attendees = ppl(pick(f, 'attendees', 'Attendees (one per line: name | role | email)'));
const absent = ppl(pick(f, 'absent', 'Absent (same format, optional)')).filter(a => !attendees.find(b => b.name.toLowerCase() === a.name.toLowerCase()));
if (!attendees.length) throw new Error('Please list at least one attendee (one per line: name | role | email).');
const todayD = new Date(Date.now() + 6 * 3600e3).toISOString().slice(0, 10);
let date = String(pick(f, 'date', 'Meeting date (Dhaka, YYYY-MM-DD)', 'Meeting date (Dhaka)') || '').trim().slice(0, 10);
if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || isNaN(Date.parse(date)) || Math.abs(Date.parse(date) - Date.parse(todayD)) > 400 * 864e5) date = todayD;
const language = /bang/i.test(pick(f, 'language', 'Write follow-ups in')) ? 'Bangla' : 'English';
const nm = parseInt(pick(f, 'next_minutes', 'Next meeting length')); const next_minutes = [30, 45, 60].includes(nm) ? nm : 30;
const title = clip(String(pick(f, 'title', 'Meeting title') || '').trim() || 'Team meeting', 100);
return [{ json: { ctx: { ok: true, via, t0, title, date, attendees, absent, transcript, language, next_minutes, models: [] } } }];
"""

EXTRACT_BRIEF = r"""
const WD = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][new Date(ctx.date + 'T00:00:00Z').getUTCDay()];
const names = ctx.attendees.map(p => p.name + (p.role ? ' (' + p.role + ')' : '')).join(', ');
const absentN = ctx.absent.map(p => p.name + (p.role ? ' (' + p.role + ')' : '')).join(', ') || 'none';
const TL = ctx.language === 'Bangla' ? 'Bangla in Bengali script' : 'English';
""" + gbody(
    "`You are a careful meeting secretary. Extract structured minutes from the notes below. They can mix English, Bangla (Bengali script) and Banglish (Bangla written in Latin letters).\\nMeeting: ${ctx.title}. Date: ${ctx.date} (${WD}) in Dhaka. Bangladesh work week: Sunday to Thursday.\\nAttendees: ${names}. Absent: ${absentN}.\\nRules: only include what was actually said; never invent tasks, owners or deadlines. An action item is a concrete thing a person will do; when the group says something must be done but nobody takes it, still list it with owner \\\"Unassigned\\\". Include every decision, also fixed dates and fallback plans. Owner = the attendee's full name from the list when clear, \\\"Unassigned\\\" when nobody took it, \\\"Everyone\\\" for the whole team. due_phrase = the exact deadline words from the notes, copied in the original language and script (for example \\\"Thursday er moddhe\\\", \\\"kal\\\", \\\"শনিবারের আগে\\\", \\\"next week\\\", \\\"end of month\\\"), or empty if none was said. due_date_guess = your best YYYY-MM-DD for that phrase relative to the meeting date, or empty. depends_on = the position (1 = first item) in YOUR action_items list of another item that must finish first, else 0; only when the notes say so. quote = a short exact quote (max 15 words) copied from the notes that supports the item. Decisions are things the group agreed or fixed. Write task, decision, risk, mitigation, question and summary text in ${TL}; keep names as written.\\nReturn: summary (3-4 sentences), decisions [{decision, owner, quote}], action_items [{task (starts with a verb, max 14 words), owner, due_phrase, due_date_guess, priority_hint (High, Medium or Low), depends_on, quote}], risks [{risk, impact (High, Medium or Low), owner, mitigation}], open_questions [{question, who}].\\nNotes:\\n\\\"\\\"\\\"${ctx.transcript}\\\"\\\"\\\"`",
    schema=S({"summary": STR, "decisions": LIST({"decision": STR, "owner": STR, "quote": STR}),
              "action_items": LIST({"task": STR, "owner": STR, "due_phrase": STR, "due_date_guess": STR, "priority_hint": STR, "depends_on": NUM, "quote": STR}),
              "risks": LIST({"risk": STR, "impact": STR, "owner": STR, "mitigation": STR}), "open_questions": LIST({"question": STR, "who": STR})}),
    temp=0.2, max_tokens=6000)

EXTRACT_PARSE = DATE_LIB + r"""
const g = gjson(r) || {};
const BN = s => String(s || '').replace(/[০-৯]/g, d => '০১২৩৪৫৬৭৮৯'.indexOf(d));
const norm = s => BN(s).toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const T = ' ' + norm(ctx.transcript) + ' ';
const found = q => { const w = norm(q).split(' ').filter(Boolean); if (!w.length) return false; const k = Math.min(4, w.length);
  for (let i = 0; i + k <= w.length; i++) if (T.includes(' ' + w.slice(i, i + k).join(' ') + ' ')) return true; return false; };
// ---- due-date resolver (Asia/Dhaka calendar dates, Sunday-Thursday work week)
const DAYS = [['sunday', 'sun', 'robibar', 'robbar', 'রবিবার', 'রোববার'], ['monday', 'mon', 'sombar', 'shombar', 'somvar', 'সোমবার'], ['tuesday', 'tue', 'tues', 'mongolbar', 'mongalbar', 'মঙ্গলবার'],
  ['wednesday', 'wed', 'budhbar', 'budhvar', 'বুধবার'], ['thursday', 'thu', 'thur', 'thurs', 'brihospotibar', 'brihoshpotibar', 'bishudbar', 'bisudbar', 'বৃহস্পতিবার'],
  ['friday', 'fri', 'shukrobar', 'sukrobar', 'jummabar', 'শুক্রবার'], ['saturday', 'sat', 'shonibar', 'sonibar', 'শনিবার']];
const MON = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
const MONBN = ['জানুয়ারি', 'ফেব্রুয়ারি', 'মার্চ', 'এপ্রিল', 'মে', 'জুন', 'জুলাই', 'আগস্ট', 'সেপ্টেম্বর', 'অক্টোবর', 'নভেম্বর', 'ডিসেম্বর'];
const findDay = s => { for (let i = 0; i < 7; i++) for (const w of DAYS[i]) { if (/[a-z]/.test(w) ? new RegExp('\\b' + w + '\\b').test(s) : s.includes(w)) return i; } return -1; };
const sow = base - wd(base) * DAY;   // Sunday of the meeting week
function resolve(raw){
  const s = BN(raw).toLowerCase().trim(); if (!s) return null;
  const before = /\bbefore\b|\bager\b|\bage\b|আগে|আগেই/.test(s);
  const withYear = (y, mo, d) => { let t = Date.UTC(y, mo, d); if (t < base - DAY) t = Date.UTC(y + 1, mo, d); return t; };
  const by = new Date(base).getUTCFullYear(); let t = null, m;
  if ((m = s.match(/(\d{4})-(\d{1,2})-(\d{1,2})/))) t = Date.UTC(+m[1], +m[2] - 1, +m[3]);
  else if ((m = s.match(/(\d{1,2})(?:st|nd|rd|th)?\s*(?:of\s*)?([a-z]{3})[a-z]*/)) && MON.includes(m[2])) t = withYear(by, MON.indexOf(m[2]), +m[1]);
  else if ((m = s.match(/\b([a-z]{3})[a-z]*\.?\s*(\d{1,2})(?:st|nd|rd|th)?\b/)) && MON.includes(m[1])) t = withYear(by, MON.indexOf(m[1]), +m[2]);
  else if (MONBN.some(x => s.includes(x)) && (m = s.match(/(\d{1,2})/))) t = withYear(by, MONBN.findIndex(x => s.includes(x)), +m[1]);
  else if ((m = s.match(/\b(\d{1,2})[\/.](\d{1,2})(?:[\/.](\d{2,4}))?\b/)) && +m[2] <= 12) t = m[3] ? Date.UTC(+m[3] < 100 ? 2000 + +m[3] : +m[3], +m[2] - 1, +m[1]) : withYear(by, +m[2] - 1, +m[1]);
  else if ((m = s.match(/(\d+)\s*(working |business |kormo)?\s*(days?|din|দিন)/))) t = m[2] ? addWork(base, +m[1]) : base + (+m[1]) * DAY;
  else if ((m = s.match(/(\d+)\s*(weeks?|shoptah|soptah|সপ্তাহ)/))) t = base + 7 * (+m[1]) * DAY;
  else if (/day after tomorrow|\bporshu\b|\bporsu\b|পরশু/.test(s)) t = base + 2 * DAY;
  else if (/\btomorrow\b|\bkal\b|\bkalke\b|\bkaal\b|আগামীকাল/.test(s) || (s.includes('কাল') && !s.includes('গতকাল'))) t = base + DAY;
  else if (/\btoday\b|\beod\b|end of (the )?day|\baj\b|\baaj\b|\bajke\b|\bajkei\b|\baajke\b|আজ/.test(s)) t = base;
  else if (/\basap\b|urgent|immediately|right away|joto taratari|jotodrut|এখনই|জরুরি|দ্রুত|যত তাড়াতাড়ি/.test(s)) t = addWork(base, 1);
  else if (/end of (the )?month|month[- ]end|mash(er)? shesh|masher sesh|মাসের শেষ/.test(s)) { const d = new Date(base); t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 0); }
  else if (/next week|agami shoptah|agami soptah|porer shoptah|porer soptah|আগামী সপ্তাহ|পরের সপ্তাহ/.test(s)) t = sow + 11 * DAY;
  else if (/this week|end of (the )?week|ei shoptah|ei soptah|এই সপ্তাহ/.test(s)) { t = sow + 4 * DAY; if (t < base) t += 7 * DAY; }
  else { const i = findDay(s); if (i >= 0) { if (/\bnext\b|agami|porer|আগামী|পরের/.test(s)) { t = sow + (7 + i) * DAY; if (t <= base) t += 7 * DAY; } else { let d = (i - wd(base) + 7) % 7; if (d === 0) d = 7; t = base + d * DAY; } } }
  if (t === null || isNaN(t)) return null;
  if (before) t -= DAY;
  return t;
}
function adjust(t){
  if (isWork(t)) return { t, moved: '' };
  const why = HOL[iso(t)] || WDN[wd(t)];
  let b = t; while (!isWork(b) && b > base) b -= DAY;
  if (isWork(b) && b >= base) return { t: b, moved: 'moved back from ' + why };
  b = t; while (!isWork(b)) b += DAY; return { t: b, moved: 'moved to the next working day (' + why + ')' };
}
// ---- owners
const people = ctx.attendees.map(p => Object.assign({}, p, { absent: false })).concat(ctx.absent.map(p => Object.assign({}, p, { absent: true })));
function owner(o){
  const s = String(o || '').trim(); const low = s.toLowerCase();
  if (!s || /^(none|unassigned|tbd|n\/a|unknown|someone|nobody|keu|কেউ)$/i.test(s)) return { name: 'Unassigned' };
  if (/^(all|everyone|team|the team|whole team|sobai|shobai|সবাই)$/i.test(s)) return { name: 'Everyone' };
  const tok = low.split(/[\s,]+/)[0];
  const p = people.find(p => p.name.toLowerCase() === low) || people.find(p => p.name.toLowerCase().split(/\s+/).includes(tok)) || people.find(p => low.includes(p.name.toLowerCase().split(/\s+/)[0]));
  return p ? { name: p.name, email: p.email, role: p.role, absent: p.absent } : { name: clip(s, 40), external: true };
}
const PRI = ['High', 'Medium', 'Low'];
const raw = arr(g.action_items).filter(a => a && String(a.task || '').trim()).slice(0, 25);
if (!raw.length) throw new Error('No action items were found in these notes. Add who will do what, then try again.');
ctx.tasks = raw.map((a, i) => {
  const o = owner(a.owner); const hint = PRI.includes(a.priority_hint) ? a.priority_hint : 'Medium';
  const phrase = clip(String(a.due_phrase || '').trim(), 80); let t = null, src = '';
  if (phrase && found(phrase)) { t = resolve(phrase); if (t !== null) src = 'said: "' + phrase + '"'; }
  if (t === null && /^\d{4}-\d{2}-\d{2}$/.test(String(a.due_date_guess || '').trim())) { const x = Date.parse(String(a.due_date_guess).trim() + 'T00:00:00Z'); if (x >= base && x <= base + 180 * DAY) { t = x; src = 'AI estimate' + (phrase ? ' from "' + phrase + '"' : ''); } }
  if (t === null) { t = addWork(base, { High: 2, Medium: 5, Low: 10 }[hint]); src = 'assumed: no deadline said (' + hint + ' = ' + { High: 2, Medium: 5, Low: 10 }[hint] + ' working days)'; }
  if (t < base) t = base;
  const adj = adjust(t);
  const dep = Math.round(Number(a.depends_on) || 0);
  return { id: 'T' + (i + 1), title: clip(a.task, 140), owner: o.name, owner_email: o.email || '', owner_role: o.role || '', owner_absent: !!o.absent, owner_external: !!o.external,
    due: iso(adj.t), due_label: nice(iso(adj.t)), due_phrase: phrase, due_source: src, moved: adj.moved, priority_hint: hint,
    dep_idx: dep >= 1 && dep <= raw.length && dep !== i + 1 ? dep : 0, quote: clip(a.quote, 200), verified: found(a.quote) || found(a.task) };
});
ctx.tasks.forEach(t => { t.depends_on = t.dep_idx ? 'T' + t.dep_idx : ''; delete t.dep_idx; });
ctx.decisions = arr(g.decisions).slice(0, 12).map(d => ({ decision: clip(d.decision, 220), owner: owner(d.owner).name === 'Unassigned' ? '' : owner(d.owner).name, quote: clip(d.quote, 200), verified: found(d.quote) || found(d.decision) })).filter(d => d.decision);
ctx.risks = arr(g.risks).slice(0, 8).map(x => ({ risk: clip(x.risk, 220), impact: PRI.includes(x.impact) ? x.impact : 'Medium', owner: owner(x.owner).name === 'Unassigned' ? '' : owner(x.owner).name, mitigation: clip(x.mitigation, 220) })).filter(x => x.risk);
ctx.questions = arr(g.open_questions).slice(0, 8).map(q => ({ question: clip(q.question, 220), who: clip(q.who, 60) })).filter(q => q.question);
ctx.summary = clip(g.summary, 900) || ('Meeting with ' + ctx.attendees.length + ' people, ' + ctx.tasks.length + ' action items.');
ctx.holidays = HOL;
"""

BOARD_JS = DATE_LIB + r"""
const wdays = t => { let n = 0; for (let x = base + DAY; x <= t; x += DAY) if (isWork(x)) n++; return n; };
const sow = base - wd(base) * DAY, endThis = sow + 6 * DAY, endNext = endThis + 7 * DAY;
const KW = /urgent|asap|client|customer|payment|launch|deadline|bug|outage|refund|legal|hiring|জরুরি|দ্রুত/i;
const blocks = {}; for (const t of ctx.tasks) if (t.depends_on) (blocks[t.depends_on] = blocks[t.depends_on] || []).push(t.id);
const LAB = [['Marketing', /campaign|banner|facebook|influencer|\bads?\b|creative|social|marketing|promo/i], ['Tech', /api|bug|deploy|gateway|server|page|performance|code|app\b|website|logs?\b|checkout/i],
  ['Finance', /budget|invoice|report|spend|cost|approval|price|payment/i], ['Customer', /support|ticket|customer|faq|reply|complain/i],
  ['Operations', /delivery|courier|stock|warehouse|sla|vendor|supplier/i], ['Hiring', /hiring|recruit|job post|interview|candidate|agents?\b/i]];
const byId = {}; ctx.tasks.forEach(t => byId[t.id] = t);
const warnings = [];
for (const t of ctx.tasks) {
  const w = wdays(Date.parse(t.due + 'T00:00:00Z')); const why = []; let pts = { High: 2, Medium: 1, Low: 0 }[t.priority_hint]; why.push('AI hint ' + t.priority_hint);
  if (w <= 1) { pts += 1.5; why.push(w === 0 ? 'due today' : 'due next working day'); } else if (w <= 5) { pts += 1; why.push('due within ' + w + ' working days'); }
  const kw = t.title.match(KW); if (kw) { pts += 1; why.push('keyword "' + kw[0] + '"'); }
  if (blocks[t.id]) { pts += 1; why.push('blocks ' + blocks[t.id].join(', ')); }
  t.priority = pts >= 3 ? 'High' : pts >= 1 ? 'Medium' : 'Low'; t.priority_why = why;
  t.labels = LAB.filter(([, re]) => re.test(t.title + ' ' + t.owner_role)).map(([n]) => n).slice(0, 2); if (!t.labels.length) t.labels = ['General'];
  const due = Date.parse(t.due + 'T00:00:00Z');
  t.list = t.owner === 'Unassigned' ? 'Needs owner' : (t.depends_on && byId[t.depends_on]) ? 'Blocked' : due <= endThis ? 'This week' : due <= endNext ? 'Next week' : 'Later';
  if (t.depends_on && byId[t.depends_on] && byId[t.depends_on].due >= t.due) {
    const nd = addWork(Date.parse(byId[t.depends_on].due + 'T00:00:00Z'), 1);
    warnings.push(t.id + ' (' + t.title + ') is due ' + t.due_label + ' but waits for ' + t.depends_on + ', due ' + byId[t.depends_on].due_label + '. Suggest moving it to ' + nice(iso(nd)) + '.'); }
  if (t.owner_external) warnings.push(t.id + ': owner "' + t.owner + '" is not in the attendee list. Check the name.');
  if (t.owner_absent) warnings.push(t.id + ' is owned by ' + t.owner + ', who was absent. Confirm they accept it.');
  if (!t.verified) warnings.push(t.id + ': the supporting quote was not found in the notes. Check this task before sending it.');
}
const cols = ['Needs owner', 'This week', 'Next week', 'Later', 'Blocked'];
const ordP = { High: 0, Medium: 1, Low: 2 };
const columns = cols.map(name => ({ name, tasks: ctx.tasks.filter(t => t.list === name).sort((a, b) => ordP[a.priority] - ordP[b.priority] || (a.due < b.due ? -1 : 1)).map(t => t.id) }));
const wl = {}; for (const t of ctx.tasks) { if (t.owner === 'Unassigned') continue; const o = wl[t.owner] = wl[t.owner] || { name: t.owner, High: 0, Medium: 0, Low: 0, total: 0, next7: 0 }; o[t.priority]++; o.total++; if (Date.parse(t.due + 'T00:00:00Z') <= base + 7 * DAY) o.next7++; }
const workload = Object.values(wl).map(o => Object.assign(o, { overloaded: o.High >= 3 || o.next7 >= 4 })).sort((a, b) => b.total - a.total);
for (const o of workload) if (o.overloaded) warnings.push(o.name + ' has ' + o.next7 + ' tasks due in the next 7 days (' + o.High + ' high). Consider moving one.');
const q = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
const csvG = [['Task ID', 'Title', 'Owner', 'Owner Email', 'Due Date', 'Priority', 'Status', 'Labels', 'Depends On', 'Due Source', 'Meeting', 'Notes']]
  .concat(ctx.tasks.map(t => [t.id, t.title, t.owner, t.owner_email, t.due, t.priority, t.list, t.labels.join('; '), t.depends_on, t.due_source + (t.moved ? ' (' + t.moved + ')' : ''), ctx.title + ' ' + ctx.date, t.quote]))
  .map(r => r.map(q).join(',')).join('\n');
const csvT = [['Card Name', 'Card Description', 'Labels', 'Due Date', 'Members', 'List Name']]
  .concat(ctx.tasks.map(t => [t.id + ' ' + t.title, 'Owner: ' + t.owner + '\nPriority: ' + t.priority + ' (' + t.priority_why.join(', ') + ')\nDue: ' + t.due_source + (t.depends_on ? '\nWaits for: ' + t.depends_on : '') + '\nFrom: ' + ctx.title + ', ' + ctx.date + (t.quote ? '\nQuote: ' + t.quote : ''), [t.priority].concat(t.labels).join(','), t.due + 'T17:00:00+06:00', t.owner_email || t.owner, t.list]))
  .map(r => r.map(q).join(',')).join('\n');
const kanban = { board: ctx.title + ' · ' + ctx.date, timezone: 'Asia/Dhaka', lists: columns.map(c => ({ name: c.name, cards: c.tasks.map(id => { const t = byId[id]; return { id: t.id, title: t.title, owner: t.owner, owner_email: t.owner_email, due: t.due, priority: t.priority, labels: t.labels, depends_on: t.depends_on || null }; }) })) };
ctx.board = { columns, workload, warnings: warnings.slice(0, 12), csv_generic: csvG, csv_trello: csvT, kanban };
"""

FOLLOW_BRIEF = r"""
const byOwner = {}; for (const t of ctx.tasks) { if (t.owner === 'Unassigned' || t.owner === 'Everyone' || t.owner_external) continue; (byOwner[t.owner] = byOwner[t.owner] || []).push(t.title); }
const chair = ctx.attendees[0].name;
const brief = { meeting: ctx.title, chair, summary: ctx.summary, decisions: ctx.decisions.map(d => d.decision), risks: ctx.risks.map(x => x.risk), open_questions: ctx.questions.map(q => q.question + (q.who ? ' (' + q.who + ')' : '')),
  blocked: ctx.tasks.filter(t => t.list === 'Blocked' || t.list === 'Needs owner').map(t => t.title + ' [' + t.list + ']'), owners: Object.entries(byOwner).map(([o, ts]) => ({ owner: o, tasks: ts })), absent: ctx.absent.map(p => p.name + (p.role ? ' (' + p.role + ')' : '')) };
const L = ctx.language === 'Bangla' ? 'Bangla in Bengali script (polite, simple office Bangla)' : 'clear, friendly business English';
""" + gbody(
    "`You are ${brief.chair}, the chair of this meeting, writing the follow-ups. Write in ${L}. Facts: ${JSON.stringify(brief)}.\\nNever write any date, weekday or deadline (the task list with due dates is inserted by code), never add tasks that are not listed, no emoji.\\nReturn: emails (one for EVERY owner listed: {owner (exact name), subject, intro (2-3 sentences: thanks, the one or two decisions that matter to this person, then say their action items are listed below), closing (1 sentence)}), absentee_summary {subject, body (max 140 words for the people who were absent: what was decided, what is still open, and what we need from them)}, agenda (3-5 items for the next meeting {item, owner (a name from the meeting), why}), recap (team chat message, max 70 words, plain text).`",
    schema=S({"emails": LIST({"owner": STR, "subject": STR, "intro": STR, "closing": STR}), "absentee_summary": S({"subject": STR, "body": STR}),
              "agenda": LIST({"item": STR, "owner": STR, "why": STR}), "recap": STR}), temp=0.5, max_tokens=5000)

FOLLOW_PARSE = DATE_LIB + r"""
const g = gjson(r) || {};
const DATE_RE = /\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}(st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}\b|\b\d{1,2}\/\d{1,2}(\/\d{2,4})?\b|(জানুয়ারি|ফেব্রুয়ারি|মার্চ|এপ্রিল|জুন|জুলাই|আগস্ট|সেপ্টেম্বর|অক্টোবর|নভেম্বর|ডিসেম্বর)/i;
const EMOJI = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F000}-\u{1F2FF}]/gu;
const tidy = s => String(s || '').replace(EMOJI, '').split(/(?<=[.!?।])\s+/).filter(x => !DATE_RE.test(x)).join(' ').trim();
const bn = ctx.language === 'Bangla', chair = ctx.attendees[0];
const line = t => '- ' + t.id + ' · ' + t.title + ' · ' + (bn ? 'শেষ তারিখ ' : 'due ') + t.due_label + ' · ' + t.priority + (t.depends_on ? (bn ? ' · অপেক্ষা ' : ' · waits for ') + t.depends_on : '');
const owners = [...new Set(ctx.tasks.filter(t => !['Unassigned', 'Everyone'].includes(t.owner) && !t.owner_external).map(t => t.owner))];
if (ctx.tasks.some(t => t.owner === 'Unassigned' || t.owner === 'Everyone' || t.owner_external) && !owners.includes(chair.name)) owners.push(chair.name);
const gem = arr(g.emails);
const emails = owners.map(o => {
  const p = ctx.attendees.concat(ctx.absent).find(x => x.name === o) || {}; const first = o.split(/\s+/)[0];
  const m = gem.find(e => String(e.owner || '').trim().toLowerCase() === o.toLowerCase()) || gem.find(e => String(e.owner || '').toLowerCase().includes(first.toLowerCase())) || {};
  let intro = tidy(m.intro); if (intro.length < 20) intro = bn ? first + ', আজকের মিটিংয়ে অংশ নেওয়ার জন্য ধন্যবাদ। আপনার কাজগুলো নিচে দেওয়া হলো।' : 'Hi ' + first + ', thanks for today\'s meeting. Here are your action items.';
  if (!new RegExp('^(hi|hello|dear|assalam|salam|প্রিয়|হ্যালো|আসসালামু|' + first.replace(/[^\p{L}]/gu, '') + ')', 'iu').test(intro)) intro = (bn ? first + ',' : 'Hi ' + first + ',') + '\n\n' + intro;
  const closing = tidy(m.closing) || (bn ? 'কোনো সমস্যা হলে জানাবেন।' : 'Let me know if anything is blocking you.');
  const own = ctx.tasks.filter(t => t.owner === o);
  let body = intro + '\n\n' + (own.length ? (bn ? 'আপনার কাজ:' : 'Your action items:') + '\n' + own.map(line).join('\n') : (bn ? 'এই মিটিং থেকে আপনার নিজের কোনো কাজ নেই।' : 'You have no personal action items from this meeting.'));
  if (o === chair.name) { const un = ctx.tasks.filter(t => t.owner === 'Unassigned' || t.owner === 'Everyone' || t.owner_external); if (un.length) body += '\n\n' + (bn ? 'যেগুলোর দায়িত্ব এখনো ঠিক হয়নি বা সবার:' : 'Still needs an owner or is for everyone:') + '\n' + un.map(line).join('\n'); }
  body += '\n\n' + closing + '\n\n' + chair.name;
  return { to: o, email: p.email || '', subject: clip(tidy(m.subject) || (bn ? 'মিটিংয়ের কাজ: ' : 'Your action items from ') + ctx.title, 140), body };
});
let absentee = null;
if (ctx.absent.length) {
  const a = g.absentee_summary || {}; let body = tidy(a.body);
  if (body.length < 40) body = bn ? 'আপনি আজকের মিটিংয়ে ছিলেন না, তাই মূল বিষয়গুলো নিচে দেওয়া হলো।' : 'You missed today\'s meeting, so here is what you need to know.';
  body += '\n\n' + (bn ? 'সিদ্ধান্ত:' : 'Decisions:') + '\n' + ctx.decisions.map(d => '- ' + d.decision).join('\n');
  const mine = ctx.tasks.filter(t => t.owner_absent); if (mine.length) body += '\n\n' + (bn ? 'আপনার জন্য কাজ:' : 'Tasks assigned to you:') + '\n' + mine.map(line).join('\n');
  if (ctx.questions.length) body += '\n\n' + (bn ? 'খোলা প্রশ্ন:' : 'Open questions:') + '\n' + ctx.questions.map(q => '- ' + q.question).join('\n');
  body += '\n\n' + chair.name;
  absentee = { to: ctx.absent.map(p => p.name + (p.email ? ' <' + p.email + '>' : '')).join(', '), subject: clip(tidy(a.subject) || (bn ? 'মিটিংয়ের সারাংশ: ' : 'Summary of ') + ctx.title, 140), body };
}
let nt = base + 7 * DAY; while (!isWork(nt)) nt += DAY;
const items = arr(g.agenda).map(a => ({ item: clip(tidy(a.item) || a.item, 140), owner: clip(a.owner, 50) || chair.name, why: clip(tidy(a.why), 160) })).filter(a => a.item).slice(0, 5);
if (!items.length) ctx.questions.slice(0, 3).forEach(q => items.push({ item: q.question, owner: q.who || chair.name, why: 'Open question from this meeting' }));
const left = ctx.next_minutes - 15; items.splice(Math.max(1, Math.floor(left / 5))); const each = items.length ? Math.floor(left / items.length) : 0;
const agenda = [{ item: bn ? 'আগের মিটিংয়ের কাজের অগ্রগতি' : 'Review action items from ' + nice(ctx.date), owner: chair.name, minutes: 10, why: ctx.tasks.length + ' tasks on the board' }]
  .concat(items.map(a => Object.assign(a, { minutes: each }))).concat([{ item: bn ? 'অন্যান্য ও পরবর্তী পদক্ষেপ' : 'Any other business and next steps', owner: chair.name, minutes: 5, why: '' }]);
let recap = tidy(g.recap); if (recap.length < 20) recap = bn ? 'আজকের মিটিংয়ের সারাংশ ও কাজের তালিকা সবার ইমেইলে পাঠানো হয়েছে।' : 'Thanks all. Minutes and action items are in your inbox.';
const hi = ctx.tasks.filter(t => t.priority === 'High').length;
recap += '\n\n' + (bn ? 'বোর্ড: ' : 'Board: ') + ctx.tasks.length + (bn ? ' টি কাজ, ' : ' tasks, ') + hi + (bn ? ' টি জরুরি। পরের মিটিং: ' : ' high priority. Next meeting: ') + nice(iso(nt)) + '.';
ctx.follow = { emails, absentee, agenda, next_date: iso(nt), next_minutes: ctx.next_minutes, recap };
"""


def meeting():
    hol = json.dumps(HOLIDAYS)
    ai_sub("szCsMeetExtr0001", "CS-M · Meeting · 1 Extract decisions, tasks, risks (AI) + due dates in code",
           "## Sub-workflow 1 · Extraction\nThe free LLM reads the transcript (English, Bangla, Banglish) and returns decisions, action items with owner and the **exact deadline words**, risks and open questions.\n\n**Code then**: matches owners to the attendee list, turns phrases like \"kal er moddhe\", \"next Monday\", \"শনিবারের আগে\", \"end of month\" or \"20 Dec\" into real Asia/Dhaka dates, moves dates off Fridays, Saturdays and public holidays, and checks every quote against the notes so invented items are flagged.",
           EXTRACT_BRIEF, EXTRACT_PARSE.replace("__HOL__", hol), note_h=300)
    code_sub("szCsMeetBord0002", "CS-M · Meeting · 2 Task board (code only: priority rules, Kanban, CSV)",
             "## Sub-workflow 2 · Task board (deterministic)\nNo AI here. Priority = AI hint + due date proximity in working days + keywords (launch, payment, client, urgent) + whether the task blocks others.\n\nColumns: Needs owner, This week, Next week, Later, Blocked. Code also flags dependency conflicts, owners who were absent or are not on the list, overloaded people, and builds a Kanban JSON plus CSV exports for Google Sheets / Notion and Trello.",
             BOARD_JS.replace("__HOL__", hol), label="Priority rules + Kanban + CSV", note_h=270)
    ai_sub("szCsMeetFoll0003", "CS-M · Meeting · 3 Follow-up emails, absentee summary, agenda (AI)",
           "## Sub-workflow 3 · Follow-ups\nThe free LLM writes one email intro per owner, a summary for people who were absent, 3-5 agenda items for the next meeting and a short team recap, in English or Bangla.\n\nGuard: sentences with dates are removed from the AI text; code inserts each person's task list with the real due dates, time-boxes the agenda to the meeting length and picks the next working day for the next meeting.",
           FOLLOW_BRIEF, FOLLOW_PARSE.replace("__HOL__", hol), note_h=270)

    wf = WF("CASE M · AI Meeting Notes to Tasks & Follow-ups (public demo · main)", "szCsMeetMain0001")
    arch_note(wf, "## AI Meeting Notes to Tasks & Follow-ups\nEntry points: custom web UI `GET /webhook/meeting-to-tasks`, its JSON API `POST /webhook/meeting-to-tasks-api`, and the public n8n form `/form/demo-meeting-to-tasks` (separate form-entry workflow).\n\nStart (validate, mask phone numbers, rate limit) → **SW1** AI extraction + due dates normalised in code (Asia/Dhaka) → **SW2** task board: priority rules, Kanban JSON, CSV (code) → **SW3** follow-up emails, absentee summary, agenda (AI) → board.\n\nIn production: transcripts arrive from Google Meet/Zoom recordings or a Telegram voice note, tasks are pushed to Trello/Notion/ClickUp and emails are sent after one approval. Fictional data · free models.", h=360)
    calls = [("SW1 · Extract + normalise dates", "szCsMeetExtr0001"), ("SW2 · Task board (code)", "szCsMeetBord0002"), ("SW3 · Follow-ups (AI)", "szCsMeetFoll0003")]
    multi_main(wf, "meeting-to-tasks", "meeting-to-tasks-api", ui_c.meeting_html(N8N_URL + "/webhook/meeting-to-tasks-api", GH + REPO_MEET), MEET_START, calls, r"""
const b = ctx.board, fl = ctx.follow;
const result = { title: ctx.title, date: ctx.date, attendees: ctx.attendees, absent: ctx.absent, summary: ctx.summary, decisions: ctx.decisions, risks: ctx.risks, questions: ctx.questions,
  tasks: ctx.tasks, board: b, follow: fl, holidays: ctx.holidays, language: ctx.language, engine, seconds };
const pc = { High: '#d93a3f', Medium: '#c27c0e', Low: '#7b8798' };
const html = '<div style="text-align:center">' + BADGE(ctx.tasks.length + ' action items', '#0a84ff') + ' ' + BADGE(ctx.tasks.filter(t => t.priority === 'High').length + ' high priority', '#d93a3f') + ' ' + BADGE(ctx.decisions.length + ' decisions', '#5e5ce6') + '</div>' +
  '<div ' + CARD + '><b>' + esc(ctx.title) + ' · ' + esc(ctx.date) + '</b>' + P(esc(ctx.summary)) + H('Decisions') + UL(ctx.decisions.map(d => d.decision)) + H('Risks') + UL(ctx.risks.map(x => x.impact + ': ' + x.risk + ' (' + (x.owner || 'no owner') + ') ' + x.mitigation)) + (ctx.questions.length ? H('Open questions') + UL(ctx.questions.map(q => q.question)) : '') + '</div>' +
  '<div ' + CARD + '><b>Task board</b>' + GRID(['Task', 'Owner', 'Due (Dhaka)', 'Priority', 'Column'], ctx.tasks.map(t => ['<b>' + esc(t.id) + '</b> ' + esc(t.title) + '<br><small>' + esc(t.due_source) + (t.moved ? ' · ' + esc(t.moved) : '') + '</small>', esc(t.owner), esc(t.due_label), '<b style="color:' + pc[t.priority] + '">' + esc(t.priority) + '</b>', esc(t.list)])) +
  (b.warnings.length ? H('Check before sending') + UL(b.warnings) : '') + '</div>' +
  fl.emails.map(m => '<div ' + CARD + '><b>Email to ' + esc(m.to) + '</b>' + P(nl2br('Subject: ' + m.subject + '\n\n' + m.body)) + '</div>').join('') +
  (fl.absentee ? '<div ' + CARD + '><b>Summary for ' + esc(fl.absentee.to) + '</b>' + P(nl2br('Subject: ' + fl.absentee.subject + '\n\n' + fl.absentee.body)) + '</div>' : '') +
  '<div ' + CARD + '><b>Next meeting · ' + esc(fl.next_date) + ' · ' + fl.next_minutes + ' min</b>' + GRID(['Min', 'Item', 'Owner'], fl.agenda.map(a => [String(a.minutes), esc(a.item), esc(a.owner)])) + H('Team recap') + P(nl2br(fl.recap)) + '</div>' +
  P('<small>Kanban board, charts and CSV export for Trello / Notion / Sheets: <a href="https://n8n.saizul.com/webhook/meeting-to-tasks">open the custom board</a>.</small>') + FOOT;""")
    wf.dump()
    form_entry("szCsMeetForm0001", "CS-M · Meeting · Form entry (public n8n form)", "szCsMeetMain0001", "AI Meeting Notes to Tasks & Follow-ups · live demo",
               "Paste a meeting transcript or notes in English, Bangla or Banglish (fictional people only). Five connected n8n workflows extract decisions, action items and risks, turn deadline phrases into real Dhaka dates in code, set priorities by rules and draft the follow-up emails, an absentee summary and the next agenda. A sample meeting is pre-filled.\n\nKanban board and CSV export in the custom UI: " + N8N_URL + "/webhook/meeting-to-tasks",
               "demo-meeting-to-tasks", [
                   field("Meeting title", "title", extra={"defaultValue": "Weekly ops meeting · ShopNest BD"}),
                   field("Meeting date (Dhaka, YYYY-MM-DD)", "date", placeholder="empty = today"),
                   field("Attendees (one per line: name | role | email)", "attendees", "textarea", required=True, extra={"defaultValue": ui_c.SAMPLE_ATTENDEES}),
                   field("Absent (same format, optional)", "absent", "textarea", extra={"defaultValue": ui_c.SAMPLE_ABSENT}),
                   field("Transcript or notes", "transcript", "textarea", required=True, extra={"defaultValue": ui_c.SAMPLE_TRANSCRIPT}),
                   field("Write follow-ups in", "language", "dropdown", options=["English", "Bangla"]),
                   field("Next meeting length", "next_minutes", "dropdown", options=["30 minutes", "45 minutes", "60 minutes"]),
               ], "Extract tasks", "Task board ready")
    return wf.id


ALL = {"stock": stock, "meeting": meeting}

if __name__ == "__main__":
    for k in sys.argv[1:] or list(ALL):
        ALL[k]()
    print("built", sys.argv[1:] or list(ALL), "into", OUT)
