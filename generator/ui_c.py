"""Custom web UIs for the fork-C projects (served by the n8n workflow itself through Respond to Webhook).
Apple-like light glass, responsive, no emoji/icons on buttons. Plain JS + inline SVG charts.
Shares the base theme with ui_b.py. All sample data is fictional."""
import json as _json
import random
from ui_b import CSS, HEAD, FOOT_HTML as _FOOT_B, COMMON_JS

FOOT_HTML = _FOOT_B.replace("self-hosted n8n (4 connected workflows)", "self-hosted n8n (5 connected workflows: main, 3 sub-workflows and a form entry)")


def page(title, desc, extra_css, body_html, js, repo):
    return (HEAD.replace("__TITLE__", title).replace("__DESC__", desc).replace("__EXTRA_CSS__", extra_css)
            + body_html.replace("__FOOT__", FOOT_HTML.replace("__REPO__", repo))
            + "<script>" + COMMON_JS + js + "</script></body></html>")


# ------------------------------------------------------------------------------------------------
# Sample data
# ------------------------------------------------------------------------------------------------
WEEKS = ["2026-09-20", "2026-09-27", "2026-10-04", "2026-10-11", "2026-10-18", "2026-10-25",
         "2026-11-01", "2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06"]
# sku, name, category, supplier, cost, price, on_hand, on_order, lead, moq, base, trend/week, special
_ITEMS = [
    ("DAT-PRM-500", "Premium dates 500g", "Dates & dry fruits", "Chattogram Dates House", 420, 560, 38, 0, 21, 50, 16, 0.02, None),
    ("DAT-MAB-1K", "Mabroom dates 1kg", "Dates & dry fruits", "Chattogram Dates House", 780, 990, 22, 0, 21, 20, 7, 0.02, None),
    ("DRY-RAI-250", "Raisins 250g", "Dates & dry fruits", "Chattogram Dates House", 150, 200, 64, 0, 21, 40, 12, 0.0, None),
    ("LEN-MSR-1K", "Red lentils (masoor) 1kg", "Lentils & chickpeas", "Karwan Bazar Wholesale", 105, 135, 210, 0, 4, 50, 112, 0.012, None),
    ("CHK-PEA-1K", "Chickpeas (chola) 1kg", "Lentils & chickpeas", "Karwan Bazar Wholesale", 95, 125, 55, 0, 4, 50, 42, 0.0, None),
    ("SUG-WHT-1K", "Sugar 1kg", "Sugar & flour", "Karwan Bazar Wholesale", 118, 135, 170, 0, 4, 50, 138, 0.0, None),
    ("ATA-WHT-2K", "Atta (wheat flour) 2kg", "Sugar & flour", "Karwan Bazar Wholesale", 120, 150, 340, 0, 4, 40, 80, 0.0, ("spike", 7, 2.7)),
    ("RIC-MIN-5K", "Miniket rice 5kg", "Rice", "Karwan Bazar Wholesale", 360, 410, 230, 0, 4, 20, 92, 0.0, None),
    ("RIC-CHG-1K", "Chinigura rice 1kg", "Rice", "Karwan Bazar Wholesale", 140, 175, 110, 0, 4, 20, 30, 0.0, None),
    ("OIL-SOY-5L", "Soybean oil 5L", "Edible oil", "Dhaka Oil Distributors", 820, 905, 120, 96, 5, 24, 68, 0.0, None),
    ("SPC-GRM-100", "Garam masala 100g", "Spices", "Old Dhaka Spice Traders", 85, 120, 40, 0, 7, 24, 27, 0.0, None),
    ("SEM-LAC-200", "Laccha semai 200g", "Vermicelli & dessert", "Old Dhaka Spice Traders", 45, 65, 310, 0, 7, 48, 14, 0.0, None),
    ("MLK-PWD-500", "Milk powder 500g", "Dairy", "Gazipur Dairy & Beverages", 390, 450, 165, 0, 6, 24, 58, -0.035, None),
    ("BEV-SHR-750", "Rose sherbet syrup 750ml", "Beverages", "Gazipur Dairy & Beverages", 230, 290, 26, 0, 6, 24, 11, 0.0, None),
    ("SNK-CHN-200", "Chanachur 200g", "Snacks", "Tongi FMCG Supply", 55, 75, 34, 0, 5, 48, 58, 0.0, ("zero", 9, 0)),
    ("SOP-BTH-100", "Bath soap 100g", "Personal care", "Tongi FMCG Supply", 38, 50, 185, 0, 5, 72, 4, 0.0, None),
]


def _sample_csv():
    rnd = random.Random(7)
    head = "sku,name,category,supplier,unit_cost,unit_price,on_hand,on_order,lead_time_days,moq," + ",".join(WEEKS)
    rows = [head]
    for sku, name, cat, sup, cost, price, oh, oo, lead, moq, base, tr, sp in _ITEMS:
        w = []
        for i in range(len(WEEKS)):
            v = base * (1 + tr * (i - 11)) * (1 + rnd.uniform(-0.12, 0.12))
            if sp and sp[1] == i:
                v = 0 if sp[0] == "zero" else v * sp[2]
            w.append(str(max(0, round(v))))
        rows.append(",".join([sku, name, cat, sup, str(cost), str(price), str(oh), str(oo), str(lead), str(moq)] + w))
    return "\n".join(rows)


SAMPLE_CSV = _sample_csv()

SAMPLE_ATTENDEES = """Nadia Rahman | Operations lead (chair) | nadia@shopnest.example
Tanvir Hasan | Marketing | tanvir@shopnest.example
Farhan Ahmed | Developer | farhan@shopnest.example
Sumaiya Akter | Customer support | sumaiya@shopnest.example
Rakib Chowdhury | Finance | rakib@shopnest.example"""

SAMPLE_ABSENT = "Imran Kabir | CEO | imran@shopnest.example"

SAMPLE_TRANSCRIPT = """Nadia: Okay everyone, let's start. Agenda: winter sale launch, bKash payment failures, delivery delays and the support backlog.
Tanvir: Winter sale campaign creatives are 80% ready. Ami Thursday er moddhe final banner gulo Facebook e schedule kore dibo.
Nadia: Good. Launch date is fixed for 22 December, that's final. No more changes to the discount after Sunday.
Farhan: bKash checkout e failure rate 6% hoye geche gotokal. Ami kal er moddhe gateway logs check kore root cause janabo. Fix deploy korte hole I need the renewed API keys from Rakib.
Rakib: API key renewal er form ta ami ajkei submit korbo. Usually 3 working days lage.
Nadia: That is a risk for the launch. Decision: if the bKash fix is not live by 21 December, we keep cash on delivery as the default and hide bKash at checkout. Everyone agree?
Tanvir: Agreed.
Sumaiya: Support e 140 ta ticket pending, most are about late delivery. আমি শনিবারের আগে late delivery-র জন্য একটা canned reply set বানিয়ে দিব.
Nadia: Thanks Sumaiya. Courier partner er sathe SLA review meeting ta ke korbe?
Tanvir: Not me this time, I am full with the campaign.
Nadia: Okay. The courier SLA review has to be done this week, but nobody has taken it yet. We will assign an owner later.
Rakib: Winter sale budget e 3 lakh taka approved. Ami end of month er moddhe campaign spend report share korbo.
Farhan: Also the product page loads slowly on mobile. I'll run a performance audit next week.
Nadia: Sumaiya, please also update the FAQ page for the sale within 5 days.
Sumaiya: Ji apu, korbo.
Tanvir: Influencer list final korte hobe. Ami next Monday er moddhe 10 jon er shortlist dibo, but Rakib er budget approval age lagbe.
Rakib: Influencer budget approval ami porshu dibo.
Nadia: Imran bhai was absent today, so we need his input. And we need a hiring post for 2 support agents, urgent. Sumaiya, draft it ASAP.
Nadia: Open question: do we offer free delivery above 1500 taka during the sale? Imran bhai decides.
Nadia: Next meeting same time next week. Thanks all."""


# ------------------------------------------------------------------------------------------------
# C1 · AI Inventory Demand Forecast & Reorder Planner
# ------------------------------------------------------------------------------------------------
STOCK_CSS = r"""
.grid{grid-template-columns:420px 1fr}
.grid>*{min-width:0}
@media(max-width:980px){.grid{grid-template-columns:1fr}}
textarea#csv{min-height:300px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;white-space:pre;overflow-x:auto}
.st{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:650;white-space:nowrap}
.st-risk{background:#fde8e9;color:#a8262b}.st-now{background:#fff3dc;color:#8a5a00}.st-next{background:#e8f0ff;color:#1d4fb8}.st-over{background:#f1ecff;color:#5b3cc4}.st-ok{background:#e6f6ec;color:#17733f}
.spark{display:block}
.po{border:1px solid var(--line);border-radius:18px;padding:16px 18px;margin:12px 0;background:#fbfcff}
.po h4{margin:0 0 4px;font-size:15px;color:var(--ink)}
.msg{white-space:pre-wrap;background:#fff;border:1px solid #dfe8fb;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.55;margin-top:8px;color:var(--ink2)}
.bud{height:12px;border-radius:999px;background:#eef1f6;overflow:hidden;margin:8px 0 4px}.bud i{display:block;height:100%;border-radius:999px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--mute);margin-top:6px}.legend span:before{content:'';display:inline-block;width:14px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle;background:var(--c)}
td.num,th.num{text-align:right;white-space:nowrap}
"""

STOCK_BODY = r"""<div class="wrap">
<div class="top"><span class="kick">LIVE n8n DEMO · 5 CONNECTED WORKFLOWS</span><span class="brand">by <a href="https://saizul.com/" target="_blank" rel="noopener">Saizul Amin</a></span></div>
<h1>AI Inventory Demand Forecast &amp; Reorder Planner</h1>
<p class="lead">Paste your weekly sales history as CSV. n8n forecasts demand per product with a moving average, trend and a Ramadan and Eid uplift, then works out safety stock, reorder points and order quantities in code. Free AI explains the anomalies, slow movers and stockout risks, and drafts purchase orders by supplier with email and WhatsApp messages.</p>
<p class="bn">সাপ্তাহিক বিক্রির CSV দিন: কোন পণ্য কবে শেষ হবে, কত অর্ডার দিতে হবে আর কত টাকা লাগবে, সাপ্লায়ার অনুযায়ী অর্ডারসহ সব হিসাব কোডে হয়; AI শুধু ব্যাখ্যা আর মেসেজ লেখে।</p>
<div class="flow"><span>Sales CSV in</span><i>→</i><span>SW1 · Forecast engine (code: moving average, trend, Eid uplift, safety stock)</span><i>→</i><span class="ai">SW2 · AI insights (anomalies, slow movers, stockout risk)</span><i>→</i><span class="ai">SW3 · Purchase orders + supplier messages</span><i>→</i><span>Dashboard</span></div>
<div class="grid">
<div class="glass panel">
<label for="shop">Shop name (fictional)</label><input id="shop" value="Mirpur Fresh Mart" maxlength="80">
<label for="csv">Weekly sales history (CSV)</label><textarea id="csv" spellcheck="false" placeholder="sku,name,category,supplier,unit_cost,unit_price,on_hand,on_order,lead_time_days,moq,2026-09-20,2026-09-27,..."></textarea>
<div class="hint">Columns: <b>sku, name, category, supplier, unit_cost, unit_price, on_hand, on_order, lead_time_days, moq</b>, then one column per week (header = week start date, oldest first). 6 to 26 weeks, up to 40 products.</div>
<div class="row2"><div><label for="svc">Service level</label><select id="svc"><option value="95">95% (standard)</option><option value="90">90% (lean)</option><option value="98">98% (never run out)</option></select></div>
<div><label for="hz">Forecast horizon</label><select id="hz"><option value="12">12 weeks</option><option value="8">8 weeks</option><option value="16">16 weeks</option></select></div></div>
<div class="row2"><div><label for="fest">Ramadan / Eid uplift</label><select id="fest"><option>Normal</option><option>Strong</option><option>Off</option></select></div>
<div><label for="cyc">You order every</label><select id="cyc"><option value="1">1 week</option><option value="2">2 weeks</option><option value="4">4 weeks</option></select></div></div>
<div class="row2"><div><label for="bud">Cash budget, BDT (optional)</label><input id="bud" type="number" min="0" step="1000" placeholder="e.g. 250000"></div>
<div><label for="lang">Supplier messages in</label><select id="lang"><option>English</option><option>Bangla</option></select></div></div>
<div class="btns"><button id="go" class="primary">Build forecast</button><button id="sample">Load sample</button><button id="clear">Clear</button></div>
</div>
<div id="out"><div class="glass empty"><b>Your reorder dashboard appears here</b>Load the sample (16 products of a fictional Dhaka grocery shop, 12 weeks of sales) or paste your own CSV, then press Build forecast.</div></div>
</div>
<div id="out2" style="margin-top:6px"></div>
__FOOT__
</div>"""

STOCK_JS = r"""
const API = '__API__';
const SAMPLE = __SAMPLE__;
$('#sample').onclick = () => { $('#csv').value = SAMPLE; $('#shop').value = 'Mirpur Fresh Mart'; $('#bud').value = '250000'; };
$('#clear').onclick = () => { $('#csv').value = ''; };
const ST = { 'Stockout risk': 'st-risk', 'Order now': 'st-now', 'Order next cycle': 'st-next', 'Overstock': 'st-over', 'OK': 'st-ok' };
const SC = { 'Stockout risk': '#e0484e', 'Order now': '#e6a019', 'Order next cycle': '#3b7ddd', 'Overstock': '#8e6cf0', 'OK': '#22a45d' };
const tk = v => 'BDT ' + Math.round(v).toLocaleString('en-US');
const nf = v => Math.round(v).toLocaleString('en-US');
const dm = s => { const d = new Date(s + 'T00:00:00Z'); return d.getUTCDate() + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()]; };
let LAST = null;
$('#go').onclick = async () => {
  const btn = $('#go'); btn.disabled = true; btn.textContent = 'Forecasting…';
  $('#out2').innerHTML = '';
  const timer = runSteps(['Validating the CSV', 'SW1 · Forecast, safety stock and reorder points (code)', 'SW2 · AI explains anomalies and risks', 'SW3 · Purchase orders and supplier messages', 'Building the dashboard']);
  try {
    const j = await callApi(API, { shop: $('#shop').value, csv: $('#csv').value, service: $('#svc').value, horizon: $('#hz').value, festival: $('#fest').value, cycle: $('#cyc').value, budget: $('#bud').value, language: $('#lang').value });
    clearInterval(timer); LAST = j.result; render(j.result);
  } catch (e) { clearInterval(timer); $('#out').innerHTML = '<div class="err">' + esc(e.message) + '</div>'; }
  btn.disabled = false; btn.textContent = 'Build forecast';
};
function lineChart(r){
  const H = r.series.hist, F = r.series.fc, B = r.series.fc_base, L = r.series.hist_weeks.concat(r.series.fc_weeks);
  const n = L.length, W = 720, Hh = 250, pl = 46, pr = 14, pt = 16, pb = 34;
  const max = Math.max(1, ...H, ...F) * 1.12, X = i => pl + i * (W - pl - pr) / (n - 1), Y = v => pt + (1 - v / max) * (Hh - pt - pb);
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img" aria-label="Weekly units, history and forecast">';
  r.events.forEach((e, ei) => { const a = L.findIndex(w => w >= e.start_week), b = L.findIndex(w => w > e.end); const i0 = a < 0 ? n - 1 : a, i1 = b < 0 ? n - 1 : b - 1; if (i1 < i0) return;
    const right = X(i0) > W * 0.8;
    s += '<rect x="' + (X(i0) - 6) + '" y="' + pt + '" width="' + (X(i1) - X(i0) + 12) + '" height="' + (Hh - pt - pb) + '" fill="rgba(48,209,88,' + (ei ? '.16' : '.10') + ')"/><text x="' + (right ? X(i1) + 4 : X(i0) - 2) + '" y="' + (pt + 12 + ei * 14) + '" font-size="11" fill="#1f8a3d" text-anchor="' + (right ? 'end' : 'start') + '">' + esc(e.name) + '</text>'; });
  for (let k = 0; k <= 4; k++) { const v = max * k / 4; s += '<line x1="' + pl + '" x2="' + (W - pr) + '" y1="' + Y(v) + '" y2="' + Y(v) + '" stroke="#eef1f6"/><text x="' + (pl - 6) + '" y="' + (Y(v) + 4) + '" font-size="10.5" fill="#8a97aa" text-anchor="end">' + nf(v) + '</text>'; }
  const xn = H.length - 1;
  s += '<line x1="' + X(xn) + '" x2="' + X(xn) + '" y1="' + pt + '" y2="' + (Hh - pb) + '" stroke="#c0c9d8" stroke-dasharray="3 4"/><text x="' + (X(xn) + 4) + '" y="' + (Hh - pb - 6) + '" font-size="10.5" fill="#5b6b80">forecast starts</text>';
  const pts = (arr, off) => arr.map((v, i) => X(i + off) + ',' + Y(v)).join(' ');
  s += '<polyline fill="none" stroke="#b7c1d1" stroke-width="2" stroke-dasharray="2 4" points="' + X(xn) + ',' + Y(H[xn]) + ' ' + pts(B, H.length) + '"/>';
  s += '<polyline fill="none" stroke="#5e5ce6" stroke-width="3" stroke-dasharray="7 5" stroke-linejoin="round" points="' + X(xn) + ',' + Y(H[xn]) + ' ' + pts(F, H.length) + '"/>';
  s += '<polyline fill="none" stroke="#0a84ff" stroke-width="3" stroke-linejoin="round" points="' + pts(H, 0) + '"/>';
  L.forEach((w, i) => { if (i % 2 === 0) s += '<text x="' + X(i) + '" y="' + (Hh - 12) + '" font-size="10.5" fill="#5b6b80" text-anchor="middle">' + dm(w) + '</text>'; });
  return s + '</svg><div class="legend"><span style="--c:#0a84ff">Actual units</span><span style="--c:#5e5ce6">Forecast with Ramadan / Eid uplift</span><span style="--c:#b7c1d1">Forecast without festival</span></div>';
}
function coverBars(items){
  const rows = items.slice().sort((a, b) => a.cover - b.cover), W = 720, rh = 24, Hh = rows.length * rh + 26, pl = 190, maxW = 20;
  const X = v => pl + Math.min(v, maxW) / maxW * (W - pl - 60);
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img" aria-label="Weeks of cover by product">';
  for (const t of [0, 4, 8, 12, 16, 20]) s += '<line x1="' + X(t) + '" x2="' + X(t) + '" y1="4" y2="' + (Hh - 20) + '" stroke="#eef1f6"/><text x="' + X(t) + '" y="' + (Hh - 6) + '" font-size="10.5" fill="#8a97aa" text-anchor="middle">' + t + (t === 20 ? '+ wk' : '') + '</text>';
  rows.forEach((it, i) => { const y = i * rh + 6;
    s += '<text x="0" y="' + (y + 13) + '" font-size="12" fill="#2b3a52">' + esc(it.name.length > 26 ? it.name.slice(0, 25) + '…' : it.name) + '</text>';
    s += '<rect x="' + pl + '" y="' + y + '" width="' + Math.max(3, X(it.cover) - pl) + '" height="15" rx="4" fill="' + SC[it.status] + '"/>';
    s += '<line x1="' + X(it.lead / 7) + '" x2="' + X(it.lead / 7) + '" y1="' + (y - 2) + '" y2="' + (y + 17) + '" stroke="#0f1b2d" stroke-width="2"/>';
    s += '<text x="' + (Math.max(X(it.cover), X(it.lead / 7)) + 6) + '" y="' + (y + 12) + '" font-size="11" fill="#5b6b80">' + it.cover + ' wk</text>'; });
  return s + '</svg><div class="legend"><span style="--c:#0f1b2d">Supplier lead time</span><span style="--c:#e0484e">Stockout risk</span><span style="--c:#e6a019">Order now</span><span style="--c:#3b7ddd">Order next cycle</span><span style="--c:#8e6cf0">Overstock</span><span style="--c:#22a45d">OK</span></div>';
}
function spark(it){
  const v = it.hist.concat(it.fc.map(f => f.qty)), n = v.length, W = 130, Hh = 30, mx = Math.max(1, ...v), X = i => 2 + i * (W - 4) / (n - 1), Y = x => Hh - 3 - x / mx * (Hh - 6), h = it.hist.length;
  const p = (a, o) => a.map((x, i) => X(i + o).toFixed(1) + ',' + Y(x).toFixed(1)).join(' ');
  let s = '<svg class="spark" viewBox="0 0 ' + W + ' ' + Hh + '" width="' + W + '" height="' + Hh + '"><polyline fill="none" stroke="#0a84ff" stroke-width="1.6" points="' + p(it.hist, 0) + '"/><polyline fill="none" stroke="#5e5ce6" stroke-width="1.6" stroke-dasharray="3 2" points="' + p(v.slice(h - 1), h - 1) + '"/>';
  for (const a of it.anomalies) { const i = it.hist_weeks.indexOf(a.week); if (i >= 0) s += '<circle cx="' + X(i) + '" cy="' + Y(it.hist[i]) + '" r="2.8" fill="#e0484e"/>'; }
  return s + '</svg>';
}
function poCsv(r){
  const q = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
  const rows = [['PO number', 'Supplier', 'SKU', 'Product', 'Quantity', 'Unit cost (BDT)', 'Line total (BDT)', 'Needed by', 'Status']];
  for (const s of r.po.suppliers) for (const l of s.lines) rows.push([s.po_no, s.supplier, l.sku, l.name, l.qty, l.unit_cost, l.cost, s.needed_by, l.status]);
  return rows.map(x => x.map(q).join(',')).join('\n');
}
function download(name, text){ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv;charset=utf-8' })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
function render(r){
  const k = r.kpi, ins = r.insight || {}, po = r.po;
  let h = '<div class="kpis"><div class="kpi"><div class="v" style="color:#d93a3f">' + k.stockout_risk + '</div><div class="l">Stockout risk</div></div>' +
    '<div class="kpi"><div class="v" style="color:#c27c0e">' + k.order_now + '</div><div class="l">Order now (incl. risk)</div></div>' +
    '<div class="kpi"><div class="v">' + nf(po.total_now / 1000) + 'k</div><div class="l">Cash needed now, BDT</div></div>' +
    '<div class="kpi"><div class="v" style="color:#5b3cc4">' + k.overstock + '</div><div class="l">Overstock / slow</div></div></div>';
  h += '<div class="card"><h3>AI summary <small>' + esc(r.shop) + ' · ' + r.items.length + ' products · plan date ' + esc(r.plan_date) + '</small></h3><p style="margin:0 0 6px;line-height:1.6">' + esc(ins.summary_en) + '</p><p class="muted" style="margin:0;line-height:1.6">' + esc(ins.summary_bn) + '</p></div>';
  h += '<div class="card"><h3>Total weekly units <small>history and ' + r.horizon + '-week forecast, service level ' + r.service + '%</small></h3>' + lineChart(r) + '</div>';
  h += '<div class="card"><h3>Weeks of stock cover <small>bar shorter than the black lead-time line = you run out before a new order arrives</small></h3>' + coverBars(r.items) + '</div>';
  $('#out').innerHTML = h; h = '';
  h += '<div class="card"><h3>Reorder plan <small>every number calculated in code</small></h3><div class="tbl"><table><tr><th>Product</th><th>12 wk + forecast</th><th class="num">Avg / wk</th><th class="num">On hand</th><th class="num">Cover</th><th class="num">SS / ROP</th><th>Status</th><th class="num">Order</th><th class="num">Cash</th></tr>' +
    r.items.map(it => '<tr><td style="min-width:200px"><b>' + esc(it.name) + '</b><div class="muted small">' + esc(it.sku) + ' · ' + esc(it.supplier) + ' · lead ' + it.lead + ' d</div></td><td>' + spark(it) + '</td><td class="num">' + it.base + '<div class="muted small">' + (it.trend_pct > 0 ? '+' : '') + it.trend_pct + '%/wk</div></td><td class="num">' + nf(it.on_hand) + (it.on_order ? '<div class="muted small">+' + nf(it.on_order) + ' coming</div>' : '') + '</td><td class="num">' + it.cover + ' wk</td><td class="num">' + nf(it.ss) + ' / ' + nf(it.rop) + '</td><td><span class="st ' + ST[it.status] + '">' + esc(it.status) + '</span>' + (it.stockout_date ? '<div class="muted small">runs out ~' + dm(it.stockout_date) + '</div>' : '') + (it.prebuy ? '<div class="muted small">' + esc(it.prebuy_event) + ': +' + nf(it.prebuy) + ' by ' + dm(it.prebuy_by) + '</div>' : '') + '</td><td class="num"><b>' + (it.qty ? nf(it.qty) : '-') + '</b></td><td class="num">' + (it.qty ? nf(it.cash) : '-') + '</td></tr>').join('') + '</table></div></div>';
  const AN = arr(ins.anomalies), SL = arr(ins.slow_movers), RK = arr(ins.stockout_risks);
  h += '<div class="two"><div class="card"><h3>Anomalies explained <small>detected in code, explained by AI</small></h3>' + (AN.length ? '<ul class="clean">' + AN.map(a => '<li><b>' + esc(a.name) + '</b> <span class="muted small">' + esc(a.week) + ' · ' + esc(a.type) + '</span><br>' + esc(a.explanation) + '<br><span class="muted small">Action: ' + esc(a.action) + '</span></li>').join('') + '</ul>' : '<p class="muted small">No unusual weeks found.</p>') + '</div>' +
    '<div class="card"><h3>Stockout risks</h3>' + (RK.length ? '<ul class="clean">' + RK.map(a => '<li><b>' + esc(a.name) + '</b>: ' + esc(a.why) + '<br><span class="muted small">Action: ' + esc(a.action) + '</span></li>').join('') + '</ul>' : '<p class="muted small">No product runs out before its next delivery.</p>') + '</div></div>';
  h += '<div class="two"><div class="card"><h3>Slow movers and overstock</h3>' + (SL.length ? '<ul class="clean">' + SL.map(a => '<li><b>' + esc(a.name) + '</b>: ' + esc(a.why) + '<br><span class="muted small">Action: ' + esc(a.action) + '</span></li>').join('') + '</ul>' : '<p class="muted small">No slow movers.</p>') + '</div>' +
    '<div class="card"><h3>This week\'s actions</h3><ul class="clean">' + arr(ins.actions).map(a => '<li><span class="chip ' + (a.priority === 'High' ? 'neg' : a.priority === 'Medium' ? 'mix' : 'neu') + '">' + esc(a.priority) + '</span> ' + esc(a.action) + ' <span class="muted small">(' + esc(a.owner) + ')</span></li>').join('') + '</ul></div></div>';
  const pct = po.budget ? Math.min(100, Math.round(po.total_now / po.budget * 100)) : 0;
  h += '<div class="card"><h3>Purchase orders by supplier <small>' + po.suppliers.length + ' POs · ' + tk(po.total_now) + '</small></h3>' +
    (po.budget ? '<div class="small">Cash budget ' + tk(po.budget) + ' · used ' + pct + '%' + (po.over_budget ? ' · <b style="color:#d93a3f">urgent orders exceed the budget</b>' : '') + '</div><div class="bud"><i style="width:' + pct + '%;background:' + (po.over_budget ? '#e0484e' : '#22a45d') + '"></i></div>' : '') +
    '<div style="text-align:right;margin:6px 0"><button class="sm" id="dlpo">Download PO CSV</button></div>' +
    po.suppliers.map((s, i) => '<div class="po"><h4>' + esc(s.supplier) + ' <span class="muted small">' + esc(s.po_no) + ' · needed by ' + esc(s.needed_by) + ' · ' + tk(s.total) + '</span></h4><div class="tbl"><table><tr><th>Product</th><th class="num">Qty</th><th class="num">Unit cost</th><th class="num">Total</th><th>Why</th></tr>' +
      s.lines.map(l => '<tr><td>' + esc(l.name) + ' <span class="muted small">' + esc(l.sku) + '</span></td><td class="num">' + nf(l.qty) + '</td><td class="num">' + nf(l.unit_cost) + '</td><td class="num">' + nf(l.cost) + '</td><td><span class="st ' + ST[l.status] + '">' + esc(l.status) + '</span></td></tr>').join('') + '</table></div>' +
      '<div class="two" style="margin-top:6px"><div><b class="small">Email</b><div class="msg">' + esc('Subject: ' + s.email_subject + '\n\n' + s.email_body) + '</div><button class="sm cp" style="margin-top:6px" data-k="e' + i + '">Copy email</button></div>' +
      '<div><b class="small">WhatsApp</b><div class="msg">' + esc(s.whatsapp) + '</div><button class="sm cp" style="margin-top:6px" data-k="w' + i + '">Copy WhatsApp text</button> <a class="small" href="https://wa.me/?text=' + encodeURIComponent(s.whatsapp) + '" target="_blank" rel="noopener">Open in WhatsApp</a></div></div></div>').join('') +
    (po.festival.length ? '<h3 style="margin-top:16px">Festival stock build <small>extra units above normal demand for ' + esc([...new Set(po.festival.map(l => l.event))].join(', ')) + ' · ' + tk(po.total_festival) + '</small></h3><div class="tbl"><table><tr><th>Product</th><th>Supplier</th><th class="num">Extra units</th><th class="num">Cash</th><th>Order by</th></tr>' + po.festival.map(l => '<tr><td>' + esc(l.name) + ' <span class="muted small">' + esc(l.event) + '</span></td><td>' + esc(l.supplier) + '</td><td class="num">' + nf(l.qty) + '</td><td class="num">' + nf(l.cost) + '</td><td>' + esc(dm(l.order_by)) + '</td></tr>').join('') + '</table></div>' : '') +
    (po.planned.length ? '<h3 style="margin-top:16px">Planned for the next order cycle <small>not in this week\'s POs</small></h3><div class="tbl"><table><tr><th>Product</th><th>Supplier</th><th class="num">Qty</th><th class="num">Cash</th></tr>' + po.planned.map(l => '<tr><td>' + esc(l.name) + '</td><td>' + esc(l.supplier) + '</td><td class="num">' + nf(l.qty) + '</td><td class="num">' + nf(l.cost) + '</td></tr>').join('') + '</table></div>' : '') +
    (po.deferred.length ? '<h3 style="margin-top:16px">Deferred by the cash budget</h3><div class="tbl"><table><tr><th>Product</th><th>Supplier</th><th class="num">Qty</th><th class="num">Cash</th></tr>' + po.deferred.map(l => '<tr><td>' + esc(l.name) + '</td><td>' + esc(l.supplier) + '</td><td class="num">' + nf(l.qty) + '</td><td class="num">' + nf(l.cost) + '</td></tr>').join('') + '</table></div>' : '') + '</div>';
  h += '<p class="small muted">Stock on hand ' + tk(k.inventory_value) + ' at cost · forecast revenue next 4 weeks ' + tk(k.revenue_4w) + ' · festival dates are approximate (moon sighting) · engine: ' + esc(r.engine) + ' · ' + esc(r.seconds) + ' s</p>';
  $('#out2').innerHTML = h;
  document.querySelectorAll('.cp').forEach(b => b.onclick = () => { const s = r.po.suppliers[+b.dataset.k.slice(1)]; copyText(b.dataset.k[0] === 'e' ? 'Subject: ' + s.email_subject + '\n\n' + s.email_body : s.whatsapp, b); });
  $('#dlpo').onclick = () => download('purchase-orders-' + r.plan_date + '.csv', poCsv(r));
}
"""


def stock_html(api, repo):
    return page("AI Inventory Demand Forecast & Reorder Planner · live n8n demo · Saizul Amin",
                "Live n8n demo: weekly sales CSV to demand forecast with Ramadan and Eid uplift, safety stock, reorder points, purchase orders by supplier and AI insights.",
                STOCK_CSS, STOCK_BODY, STOCK_JS.replace("__API__", api).replace("__SAMPLE__", _json.dumps(SAMPLE_CSV)), repo)


# ------------------------------------------------------------------------------------------------
# C2 · AI Meeting Notes to Tasks & Follow-ups
# ------------------------------------------------------------------------------------------------
MEET_CSS = r"""
.grid{grid-template-columns:1fr}
.grid>*,.mgrid>*{min-width:0}
.mgrid{display:grid;grid-template-columns:380px 1fr;gap:20px}
@media(max-width:880px){.mgrid{grid-template-columns:1fr}}
textarea#tr{min-height:330px}
textarea#att{min-height:110px;font-size:12.5px}
textarea#abs{min-height:46px;font-size:12.5px}
.board{display:grid;grid-template-columns:repeat(5,minmax(200px,1fr));gap:10px;overflow-x:auto;padding-bottom:6px}
.col{background:#f5f7fb;border:1px solid var(--line);border-radius:16px;padding:10px;min-height:120px}
.col h4{margin:2px 4px 8px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);display:flex;justify-content:space-between}
.tcard{background:#fff;border:1px solid var(--line);border-left:4px solid var(--p);border-radius:12px;padding:9px 10px;margin:8px 0;font-size:13px;line-height:1.45;box-shadow:0 8px 20px -18px rgba(16,40,90,.5)}
.tcard .t{font-weight:600;color:var(--ink)}
.tcard .m{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:6px;font-size:11.5px;color:var(--mute)}
.av{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;background:#e8f0ff;color:#1d4fb8;font-size:10.5px;font-weight:700}
.due{font-weight:650;color:var(--ink2)}
.src{font-size:11px;color:#8090a6;margin-top:4px}
.filt{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 10px}
.filt button.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.mail{border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:10px 0;background:#fbfcff}
.mail pre{white-space:pre-wrap;font:inherit;font-size:13px;line-height:1.55;margin:8px 0 0;color:var(--ink2)}
.warn{padding:10px 12px;border-radius:12px;background:#fff7e6;border:1px solid #f3d995;color:#6b4e00;font-size:13px;margin:6px 0}
textarea.csv{min-height:150px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;white-space:pre}
"""

MEET_BODY = r"""<div class="wrap">
<div class="top"><span class="kick">LIVE n8n DEMO · 5 CONNECTED WORKFLOWS</span><span class="brand">by <a href="https://saizul.com/" target="_blank" rel="noopener">Saizul Amin</a></span></div>
<h1>AI Meeting Notes to Tasks &amp; Follow-ups</h1>
<p class="lead">Paste a meeting transcript or rough notes, in English, Bangla or a mix. n8n pulls out the decisions, action items, owners and risks, turns phrases like "kal er moddhe" or "next Monday" into real Dhaka dates in code, builds a Kanban board with rule-based priorities and a CSV for Trello, Notion or Google Sheets, and drafts the follow-up emails, an absentee summary and the next agenda.</p>
<p class="bn">মিটিংয়ের নোট দিন: কে কী কবে করবে, সিদ্ধান্ত, ঝুঁকি, কানবান বোর্ড, CSV আর ফলো-আপ ইমেইল এক ক্লিকে তৈরি। তারিখ ও অগ্রাধিকার কোডে ঠিক হয় (ঢাকা সময়, শুক্র-শনি ও ছুটি বাদ)।</p>
<div class="flow"><span>Transcript in</span><i>→</i><span class="ai">SW1 · Extract decisions, tasks, risks (AI) + dates in code</span><i>→</i><span>SW2 · Task board (code: priority rules, Kanban, CSV)</span><i>→</i><span class="ai">SW3 · Follow-up emails, absentee summary, agenda</span><i>→</i><span>Board</span></div>
<div class="grid">
<div class="glass panel mgrid"><div>
<label for="title">Meeting title</label><input id="title" value="Weekly ops meeting" maxlength="100">
<div class="row2"><div><label for="date">Meeting date (Dhaka)</label><input id="date" type="date"></div>
<div><label for="lang">Write follow-ups in</label><select id="lang"><option>English</option><option>Bangla</option></select></div></div>
<label for="att">Attendees (one per line: name | role | email)</label><textarea id="att" spellcheck="false"></textarea>
<label for="abs">Absent (same format, optional)</label><textarea id="abs" spellcheck="false"></textarea>
<label for="len">Next meeting length</label><select id="len"><option value="30">30 minutes</option><option value="45">45 minutes</option><option value="60">60 minutes</option></select>
</div><div>
<label for="tr">Transcript or notes</label><textarea id="tr" placeholder="Name: what they said..."></textarea>
<div class="hint">Use fictional people only. Phone numbers in the transcript are masked before any AI call. Working days: Sunday to Thursday, Bangladesh public holidays skipped.</div>
<div class="btns"><button id="go" class="primary">Extract tasks</button><button id="sample">Load sample</button><button id="clear">Clear</button></div>
</div></div>
<div id="out"><div class="glass empty"><b>Your task board appears here</b>Load the sample (a fictional Dhaka online shop's weekly meeting in Banglish, Bangla and English) or paste your own notes, then press Extract tasks.</div></div>
</div>
__FOOT__
</div>"""

MEET_JS = r"""
const API = '__API__';
const S = __SAMPLE__;
const today = () => new Date(Date.now() + 6 * 3600e3).toISOString().slice(0, 10);
$('#date').value = today();
$('#sample').onclick = () => { $('#title').value = 'Weekly ops meeting · ShopNest BD'; $('#att').value = S.att; $('#abs').value = S.abs; $('#tr').value = S.tr; $('#date').value = today(); };
$('#clear').onclick = () => { $('#tr').value = ''; };
const PC = { High: '#e0484e', Medium: '#e6a019', Low: '#9aa6b8' };
const ini = n => String(n || '?').split(/\s+/).map(x => x[0] || '').join('').slice(0, 2).toUpperCase();
const dl = s => { const d = new Date(s + 'T00:00:00Z'); return ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][d.getUTCDay()] + ' ' + d.getUTCDate() + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()]; };
let R = null, FILTER = 'All';
$('#go').onclick = async () => {
  const btn = $('#go'); btn.disabled = true; btn.textContent = 'Extracting…';
  const timer = runSteps(['Validating notes, masking phone numbers', 'SW1 · AI extracts decisions, tasks and risks', 'SW1 · Code turns "kal", "next Monday" into Dhaka dates', 'SW2 · Priority rules, Kanban board and CSV', 'SW3 · Follow-up emails, absentee summary and agenda']);
  try {
    const j = await callApi(API, { title: $('#title').value, date: $('#date').value, attendees: $('#att').value, absent: $('#abs').value, transcript: $('#tr').value, language: $('#lang').value, next_minutes: $('#len').value });
    clearInterval(timer); R = j.result; FILTER = 'All'; render();
  } catch (e) { clearInterval(timer); $('#out').innerHTML = '<div class="err">' + esc(e.message) + '</div>'; }
  btn.disabled = false; btn.textContent = 'Extract tasks';
};
function workload(w){
  const W = 720, rh = 30, Hh = w.length * rh + 24, pl = 150, mx = Math.max(1, ...w.map(x => x.total)), X = v => v / mx * (W - pl - 70);
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img" aria-label="Tasks per owner">';
  w.forEach((o, i) => { const y = i * rh + 6; let x = pl;
    s += '<text x="0" y="' + (y + 14) + '" font-size="12.5" fill="#2b3a52">' + esc(o.name) + '</text>';
    for (const p of ['High', 'Medium', 'Low']) if (o[p]) { s += '<rect x="' + x + '" y="' + y + '" width="' + X(o[p]) + '" height="18" rx="4" fill="' + PC[p] + '"/>'; x += X(o[p]); }
    s += '<text x="' + (x + 6) + '" y="' + (y + 14) + '" font-size="11.5" fill="' + (o.overloaded ? '#d93a3f' : '#5b6b80') + '">' + o.total + ' task' + (o.total > 1 ? 's' : '') + (o.overloaded ? ' · overloaded' : '') + '</text>'; });
  return s + '</svg><div class="legend" style="display:flex;gap:14px;font-size:12px;color:#5b6b80"><span style="color:#e0484e">High</span><span style="color:#c27c0e">Medium</span><span style="color:#7b8798">Low</span></div>';
}
function timeline(r){
  const days = 22, b = Date.parse(r.date + 'T00:00:00Z'), W = 720, Hh = 150, pl = 10, X = i => pl + 14 + i * (W - pl - 34) / (days - 1);
  let s = '<svg viewBox="0 0 ' + W + ' ' + Hh + '" width="100%" role="img" aria-label="Due dates over the next three weeks">';
  for (let i = 0; i < days; i++) { const t = b + i * 864e5, d = new Date(t), iso = d.toISOString().slice(0, 10), off = d.getUTCDay() === 5 || d.getUTCDay() === 6 || r.holidays[iso];
    if (off) s += '<rect x="' + (X(i) - 14) + '" y="10" width="28" height="' + (Hh - 40) + '" fill="#f3f5f9"/>';
    s += '<text x="' + X(i) + '" y="' + (Hh - 18) + '" font-size="10" fill="' + (off ? '#b0b9c8' : '#5b6b80') + '" text-anchor="middle">' + d.getUTCDate() + '</text>';
    if (i === 0 || d.getUTCDate() === 1) s += '<text x="' + X(i) + '" y="' + (Hh - 4) + '" font-size="10" fill="#8a97aa" text-anchor="middle">' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()] + '</text>';
    const ts = r.tasks.filter(t => t.due === iso); ts.forEach((t, k) => { s += '<circle cx="' + X(i) + '" cy="' + (Hh - 40 - k * 17) + '" r="7" fill="' + PC[t.priority] + '"><title>' + esc(t.id + ' ' + t.title) + '</title></circle><text x="' + X(i) + '" y="' + (Hh - 37 - k * 17) + '" font-size="8" fill="#fff" text-anchor="middle">' + esc(t.id.slice(1)) + '</text>'; }); }
  return s + '</svg><p class="muted small" style="margin:4px 0 0">Grey columns are Fridays, Saturdays and public holidays. Dots are task numbers.</p>';
}
function card(t){
  return '<div class="tcard" style="--p:' + PC[t.priority] + '"><div class="t">' + esc(t.id) + ' · ' + esc(t.title) + '</div><div class="m"><span class="av" title="' + esc(t.owner) + '">' + esc(ini(t.owner)) + '</span>' + esc(t.owner) +
    ' · <span class="due">' + esc(dl(t.due)) + '</span> · <span style="color:' + PC[t.priority] + ';font-weight:700">' + esc(t.priority) + '</span>' + t.labels.map(l => '<span class="chip neu">' + esc(l) + '</span>').join('') + '</div>' +
    '<div class="src">' + esc(t.due_source) + (t.moved ? ' · ' + esc(t.moved) : '') + (t.depends_on ? ' · waits for ' + esc(t.depends_on) : '') + (t.verified ? '' : ' · <b style="color:#c27c0e">quote not found in notes, please check</b>') + '</div></div>';
}
function render(){
  const r = R, b = r.board, f = r.follow || {};
  const show = t => FILTER === 'All' || t.owner === FILTER;
  const byId = {}; r.tasks.forEach(t => byId[t.id] = t);
  let h = '<div class="kpis"><div class="kpi"><div class="v">' + r.tasks.length + '</div><div class="l">Action items</div></div><div class="kpi"><div class="v" style="color:#d93a3f">' + r.tasks.filter(t => t.priority === 'High').length + '</div><div class="l">High priority</div></div>' +
    '<div class="kpi"><div class="v" style="color:#c27c0e">' + r.tasks.filter(t => t.owner === 'Unassigned').length + '</div><div class="l">Needs an owner</div></div><div class="kpi"><div class="v">' + r.decisions.length + '</div><div class="l">Decisions</div></div></div>';
  h += '<div class="card"><h3>Summary <small>' + esc(r.title) + ' · ' + esc(dl(r.date)) + ' · ' + r.attendees.length + ' present, ' + r.absent.length + ' absent</small></h3><p style="margin:0;line-height:1.6">' + esc(r.summary) + '</p></div>';
  const owners = ['All'].concat([...new Set(r.tasks.map(t => t.owner))]);
  h += '<div class="card"><h3>Task board <small>priority and columns set by rules in code</small></h3><div class="filt">' + owners.map(o => '<button class="sm' + (o === FILTER ? ' on' : '') + '" data-o="' + esc(o) + '">' + esc(o) + '</button>').join('') + '</div><div class="board">' +
    b.columns.map(c => { const ts = c.tasks.map(id => byId[id]).filter(show); return '<div class="col"><h4><span>' + esc(c.name) + '</span><span>' + ts.length + '</span></h4>' + ts.map(card).join('') + '</div>'; }).join('') + '</div>' +
    (b.warnings.length ? b.warnings.map(w => '<div class="warn">' + esc(w) + '</div>').join('') : '') + '</div>';
  h += '<div class="two"><div class="card"><h3>Decisions</h3><ul class="clean">' + r.decisions.map(d => '<li>' + esc(d.decision) + (d.owner ? ' <span class="muted small">(' + esc(d.owner) + ')</span>' : '') + '</li>').join('') + '</ul></div>' +
    '<div class="card"><h3>Risks</h3><ul class="clean">' + r.risks.map(x => '<li><span class="chip ' + (x.impact === 'High' ? 'neg' : x.impact === 'Medium' ? 'mix' : 'neu') + '">' + esc(x.impact) + '</span> ' + esc(x.risk) + '<br><span class="muted small">' + esc(x.owner || 'No owner') + ' · ' + esc(x.mitigation) + '</span></li>').join('') + '</ul>' +
    (r.questions.length ? '<h3 style="margin-top:12px">Open questions</h3><ul class="clean">' + r.questions.map(q => '<li>' + esc(q.question) + ' <span class="muted small">(' + esc(q.who || 'to decide') + ')</span></li>').join('') + '</ul>' : '') + '</div></div>';
  h += '<div class="two"><div class="card"><h3>Workload by owner</h3>' + workload(b.workload) + '</div><div class="card"><h3>Due dates <small>next 3 weeks</small></h3>' + timeline(r) + '</div></div>';
  h += '<div class="card"><h3>Follow-up emails <small>one per owner, task list inserted by code</small></h3>' + arr(f.emails).map((m, i) => '<div class="mail"><b>' + esc(m.to) + '</b> <span class="muted small">' + esc(m.email || '') + '</span><pre>' + esc('Subject: ' + m.subject + '\n\n' + m.body) + '</pre><button class="sm cpm" data-i="' + i + '" style="margin-top:8px">Copy email</button></div>').join('') + '</div>';
  h += '<div class="two"><div class="card"><h3>Summary for absentees</h3>' + (f.absentee ? '<div class="mail" style="margin:0"><b>' + esc(f.absentee.to) + '</b><pre>' + esc('Subject: ' + f.absentee.subject + '\n\n' + f.absentee.body) + '</pre><button class="sm" id="cpa" style="margin-top:8px">Copy</button></div>' : '<p class="muted small">Nobody was absent.</p>') + '</div>' +
    '<div class="card"><h3>Next meeting agenda <small>' + esc(dl(f.next_date)) + ' · ' + f.next_minutes + ' min</small></h3><div class="tbl"><table><tr><th>Min</th><th>Item</th><th>Owner</th></tr>' + arr(f.agenda).map(a => '<tr><td>' + a.minutes + '</td><td>' + esc(a.item) + (a.why ? '<div class="muted small">' + esc(a.why) + '</div>' : '') + '</td><td>' + esc(a.owner) + '</td></tr>').join('') + '</table></div>' +
    '<h3 style="margin-top:14px">Team recap message</h3><div class="mail" style="margin:0"><pre style="margin:0">' + esc(f.recap) + '</pre><button class="sm" id="cpr" style="margin-top:8px">Copy</button></div></div></div>';
  h += '<div class="card"><h3>Export <small>CSV for Trello (CSV import), Notion or Google Sheets</small></h3><textarea class="csv" readonly>' + esc(b.csv_generic) + '</textarea><div class="btns"><button class="sm" id="cpc">Copy CSV</button><button class="sm" id="dlg">Download CSV (Sheets / Notion)</button><button class="sm" id="dlt">Download CSV (Trello)</button><button class="sm" id="cpj">Copy Kanban JSON</button></div></div>';
  h += '<p class="small muted">Engine: ' + esc(r.engine) + ' · ' + esc(r.seconds) + ' s · holidays: approximate Bangladesh public holiday list</p>';
  $('#out').innerHTML = h;
  document.querySelectorAll('.filt button').forEach(x => x.onclick = () => { FILTER = x.dataset.o; render(); });
  document.querySelectorAll('.cpm').forEach(x => x.onclick = () => { const m = f.emails[+x.dataset.i]; copyText('Subject: ' + m.subject + '\n\n' + m.body, x); });
  if ($('#cpa')) $('#cpa').onclick = e => copyText('Subject: ' + f.absentee.subject + '\n\n' + f.absentee.body, e.target);
  $('#cpr').onclick = e => copyText(f.recap, e.target);
  $('#cpc').onclick = e => copyText(b.csv_generic, e.target);
  $('#cpj').onclick = e => copyText(JSON.stringify(b.kanban, null, 2), e.target);
  const dlx = (name, text) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv;charset=utf-8' })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); };
  $('#dlg').onclick = () => dlx('tasks-' + r.date + '.csv', b.csv_generic);
  $('#dlt').onclick = () => dlx('trello-cards-' + r.date + '.csv', b.csv_trello);
}
"""


def meeting_html(api, repo):
    return page("AI Meeting Notes to Tasks & Follow-ups · live n8n demo · Saizul Amin",
                "Live n8n demo: meeting transcript (English, Bangla or mixed) to decisions, action items with real Dhaka due dates, Kanban board, CSV and follow-up emails.",
                MEET_CSS, MEET_BODY, MEET_JS.replace("__API__", api).replace("__SAMPLE__", _json.dumps({"att": SAMPLE_ATTENDEES, "abs": SAMPLE_ABSENT, "tr": SAMPLE_TRANSCRIPT}, ensure_ascii=False)), repo)


if __name__ == "__main__":
    print(SAMPLE_CSV)
