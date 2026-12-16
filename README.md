# AI Inventory Demand Forecast & Reorder Planner

Five connected n8n workflows turn a weekly sales history CSV into a reorder plan. A code-only forecast engine works out demand per product with a moving average, trend and a Ramadan and Eid uplift, then calculates safety stock, reorder point, order quantity (rounded to the supplier minimum) and the day each product will run out. Free AI explains the anomalies, slow movers and stockout risks in English and Bangla, and the last workflow groups the orders by supplier into purchase orders with cash needed, a budget check and ready-to-send email and WhatsApp messages. It runs behind its own web dashboard with SVG charts, a public n8n form and a JSON API.

**Live web UI:** https://n8n.saizul.com/webhook/inventory-forecast  
**n8n form version:** https://n8n.saizul.com/form/demo-inventory-forecast  
**Case study:** https://saizul.com/project/?id=ai-inventory-forecast

![Live planner: KPIs, AI summary in English and Bangla, weekly forecast with Ramadan and Eid bands, and weeks of stock cover against lead time](screenshots/ui-dashboard.webp)

> **Note:** This public demo runs on free AI models (Groq gpt-oss and OpenRouter free models), so accuracy is limited. With paid, better models the output is much better.
>
> **নোট:** এই ডেমোতে ফ্রি AI মডেল ব্যবহার করা হয়েছে, তাই নির্ভুলতা সীমিত। পেইড ও উন্নত মডেল ব্যবহার করলে আউটপুট অনেক ভালো হবে।

## The problem

Grocery shops, pharmacies and small distributors in Bangladesh reorder by feel. The owner walks the shelves, calls suppliers when something looks low and buys extra "for Eid" without numbers. The result is stockouts on fast items, cash stuck in slow ones and a panic order every Ramadan. Spreadsheets with formulas exist, but nobody keeps them up to date, and they do not write the supplier message.

## Architecture

```mermaid
flowchart LR
  S0["Sales CSV in<br/><small>weekly units per product</small>"]
  S1["SW1 · Forecast engine<br/><small>code: moving average, trend, festival uplift</small>"]
  S2["Safety stock + reorder point<br/><small>code: service level, lead time, MOQ</small>"]
  S3["SW2 · AI insights<br/><small>anomalies, slow movers, stockout risk</small>"]
  S4["SW3 · Purchase orders<br/><small>code groups by supplier, budget check</small>"]
  S5["Supplier messages<br/><small>AI email + WhatsApp drafts</small>"]
  S6["Dashboard<br/><small>charts · plan · POs · CSV</small>"]
  S0 --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  classDef ai fill:#eef0ff,stroke:#5e5ce6
  class S3 ai
  class S5 ai
```

Five workflows: one main workflow with the web UI and JSON API, three sub-workflows, and a separate form-entry workflow (an n8n Form Trigger cannot share a workflow with Respond to Webhook nodes, so the form calls the main workflow through Execute Workflow).

| Entry point | URL | Returns |
|---|---|---|
| Custom web UI | `GET /webhook/inventory-forecast` | HTML page (in `ui/index.html`), served by a Respond to Webhook node |
| JSON API | `POST /webhook/inventory-forecast-api` | JSON used by the web UI (CORS enabled, errors returned as `{ok:false,error}`) |
| n8n form | `/form/demo-inventory-forecast` | Form workflow → main workflow → n8n completion page with the result |

## Workflows (5)

| File | Workflow | What it does |
|---|---|---|
| `workflows/sub-1-forecast-engine-code-only.json` | CS-S · Inventory · 1 Forecast engine (code only) | No AI. Flags spikes and zero weeks with a robust median test, removes past festival effects, forecasts 0.6 × 4-week + 0.4 × 12-week average with a capped trend, adds a Ramadan and Eid uplift by category, then calculates safety stock (z × sigma × square root of lead time plus review period), reorder point, order-up-to level, MOQ rounding, a day-by-day stockout simulation and a festival pre-buy plan. |
| `workflows/sub-2-ai-insights-anomalies-slow-movers-stockout-risk.json` | CS-S · Inventory · 2 AI insights (anomalies, slow movers, stockout risk) | Sends only the computed numbers to a free model, which explains each anomaly, names slow movers and overstock, ranks stockout risks and writes a short summary in English and Bangla plus this week's actions with owners. Every SKU the model mentions is checked against the data, and code fallbacks fill any gap. |
| `workflows/sub-3-purchase-orders-supplier-messages.json` | CS-S · Inventory · 3 Purchase orders + supplier messages | Code groups order lines by supplier, numbers each PO, sets a needed-by date from the lead time and defers lower-priority lines when the cash budget is short. The model writes the email and WhatsApp text with placeholders; code inserts the real lines, quantities and totals, so no number in a message comes from AI. |
| `workflows/main-ai-inventory-demand-forecast-reorder-planner.json` | CASE S · AI Inventory Demand Forecast & Reorder Planner (public demo · main) | Serves the custom planner page and a JSON API from one workflow, and is also called by the form workflow. Parses up to 40 products and 6 to 26 weeks of sales, checks every column, applies an hourly and daily rate limit, runs the three sub-workflows in order and returns friendly errors as JSON. |
| `workflows/form-entry-public-n8n-form.json` | CS-S · Inventory · Form entry (public n8n form) | A separate workflow with an n8n Form Trigger (a form cannot share a workflow with Respond to Webhook). It sends the form answers to the main workflow through Execute Workflow and shows the result on an n8n completion page. |

### Workflow canvases

**Main workflow: web UI, JSON API and form caller share one pipeline of three sub-workflows**

![Main workflow: web UI, JSON API and form caller share one pipeline of three sub-workflows](screenshots/workflow-main.webp)

**Sub-workflow 1: code-only forecast engine (moving average, trend, festival uplift, safety stock, reorder point)**

![Sub-workflow 1: code-only forecast engine (moving average, trend, festival uplift, safety stock, reorder point)](screenshots/workflow-sw1-forecast.webp)

**Sub-workflow 2: AI insights with a free model, validation and code fallbacks**

![Sub-workflow 2: AI insights with a free model, validation and code fallbacks](screenshots/workflow-sw2-insights.webp)

**Sub-workflow 3: purchase orders by supplier and AI-drafted email and WhatsApp messages**

![Sub-workflow 3: purchase orders by supplier and AI-drafted email and WhatsApp messages](screenshots/workflow-sw3-purchase-orders.webp)

**Form entry workflow: public n8n form that calls the main workflow**

![Form entry workflow: public n8n form that calls the main workflow](screenshots/workflow-form.webp)

### More screenshots

**Reorder plan for 16 products: sales trend, safety stock, reorder point, status, stockout date and festival pre-buy, all calculated in code**

![Reorder plan for 16 products: sales trend, safety stock, reorder point, status, stockout date and festival pre-buy, all calculated in code](screenshots/ui-reorder-plan.webp)

**AI insights: anomalies explained, stockout risks, slow movers and this week's actions with owners**

![AI insights: anomalies explained, stockout risks, slow movers and this week's actions with owners](screenshots/ui-insights.webp)

**Purchase orders grouped by supplier with budget check, email and WhatsApp drafts, and the festival stock build plan**

![Purchase orders grouped by supplier with budget check, email and WhatsApp drafts, and the festival stock build plan](screenshots/ui-purchase-orders.webp)

**Start screen with the sample sales CSV loaded**

![Start screen with the sample sales CSV loaded](screenshots/ui-start.webp)

## Try the demo

1. Open the live planner and press Load sample: 16 products of a fictional Dhaka grocery shop with 12 weeks of sales, one promotion spike and one stockout week.
2. Choose a service level, forecast horizon, festival uplift, how often you order and an optional cash budget, then press Build forecast.
3. Read the KPIs, the weekly forecast chart with Ramadan and Eid bands, the weeks-of-cover bars against supplier lead time, and the reorder plan.
4. Scroll to the purchase orders: one per supplier with cash needed, email and WhatsApp drafts and a PO CSV download.
5. Paste your own CSV in the same columns to plan your own shop.

## What it changes

- Reorder decisions come from numbers calculated in code, not from a guess or from AI
- Stockout dates and reorder points per product, with the supplier lead time taken into account
- Ramadan and Eid stock is planned weeks ahead with an order-by date, instead of a last-minute panic buy
- Purchase orders and supplier messages are ready in seconds, grouped by supplier and kept inside the cash budget
- In production: sales from the POS or Google Sheets every Sunday night, POs sent by email or WhatsApp after one approval tap

## Run it on your own n8n

1. Create two credentials in n8n: **Groq** (free key from console.groq.com) and **OpenRouter** (free key from openrouter.ai). Only free models are used: Groq `openai/gpt-oss-120b` and `openai/gpt-oss-20b`, with OpenRouter `:free` NVIDIA Nemotron as the automatic fallback.
2. Import the JSON files from `workflows/` in this order: the three sub-workflows, then the main workflow, then the form entry:
   - `workflows/sub-1-forecast-engine-code-only.json` — CS-S · Inventory · 1 Forecast engine (code only)
   - `workflows/sub-2-ai-insights-anomalies-slow-movers-stockout-risk.json` — CS-S · Inventory · 2 AI insights (anomalies, slow movers, stockout risk)
   - `workflows/sub-3-purchase-orders-supplier-messages.json` — CS-S · Inventory · 3 Purchase orders + supplier messages
   - `workflows/main-ai-inventory-demand-forecast-reorder-planner.json` — CASE S · AI Inventory Demand Forecast & Reorder Planner (public demo · main)
   - `workflows/form-entry-public-n8n-form.json` — CS-S · Inventory · Form entry (public n8n form)
3. Open every HTTP Request node and select your Groq or OpenRouter credential (the files contain placeholders, never keys).
4. In the main workflow, point each *Execute Workflow* node to the imported sub-workflow, and in the form-entry workflow point *Run the main workflow* to the imported main workflow (n8n may give imported workflows new ids).
5. In the *Serve the web UI* node, change the API URL inside the HTML to your own `/webhook/...-api` address (or regenerate everything from `generator/`).
6. Publish the sub-workflows, then the main workflow, then the form entry, and open the webhook URL in a browser.

`generator/` holds the Python that builds every workflow JSON and the web UI (`SZ_OUT=out python3 projects_c.py`; it imports `szlib.py`, `ui_c.py` and the shared styles in `ui_b.py`). Every public entry point has an hourly and daily rate limit and validates its input. All sample data is fictional.

## FAQ

**How does it forecast demand?**  
A weighted moving average (60% last 4 weeks, 40% last 12 weeks) with a trend capped at 5% a week, after spikes and zero weeks are cleaned. Festival weeks get a category uplift, for example dates and oil in Ramadan, rice and spices before Eid. All of it is plain JavaScript in one n8n Code node, so you can read and change every rule.

**What do safety stock and reorder point mean here?**  
Safety stock is the extra stock that covers normal ups and downs in sales during the supplier lead time at your chosen service level (90%, 95% or 98%). The reorder point is expected demand during the lead time plus safety stock: when stock on hand plus stock on order falls below it, the product goes on the order list.

**Does AI decide the order quantities?**  
No. Quantities, cash, dates and PO totals are calculated in code. AI only explains the numbers and writes the wording of the supplier messages, and code puts the real order lines into those messages.

**Can it connect to my POS or Google Sheets?**  
Yes. The production version reads sales from a POS export, Google Sheets, WooCommerce or a database on a schedule, and sends approved purchase orders by email or WhatsApp. The demo takes a pasted CSV.

**Are the Ramadan and Eid dates exact?**  
They are approximate dates for 2026 to 2028 built into the workflow. In production you set the dates each year after the moon-sighting announcement, and the uplift per category from your own past sales.

## Built by

Saizul Amin — AI agent and automation developer, Dhaka, Bangladesh. Want this connected to your real systems? https://saizul.com/ai-automation-services/ · https://saizul.com/contact/

More live demos: https://saizul.com/ai-automation-projects/

License: MIT
