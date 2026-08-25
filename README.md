# AI Support Chatbot + n8n Automation Workflow

> **Portfolio / practice project.** The chatbot is a real, runnable Python
> classifier (TF-IDF + cosine similarity, no paid API key needed). The
> 20-ticket test batch is hand-written synthetic support messages, not real
> customer data. The n8n workflow (`workflows/n8n_support_automation.json`)
> is a workflow *design* — written by hand as a realistic n8n export to
> demonstrate automation architecture — it has not been imported into a live
> n8n instance or connected to real Telegram/Slack/Sheets accounts.

A lightweight customer-support automation: an intent-classifying chatbot core
in Python, plus the automation workflow design (n8n) that would sit around it
in production — webhook intake, confidence-based routing, auto-reply,
human escalation, and logging.

**Stack:** Python · scikit-learn (TF-IDF + cosine similarity) · pandas ·
matplotlib · n8n (workflow JSON design)

---

## Why this architecture

Most "AI chatbot" demos either hardcode `if/else` keyword matching (brittle)
or wrap a paid LLM API (can't run without a key, and isn't necessary for
narrow support-ticket triage). This uses **TF-IDF + cosine similarity** —
a small, fully local, zero-API-cost NLU layer that's good enough for
routing a bounded set of support intents, with a confidence threshold that
escalates anything it's unsure about to a human instead of guessing.

```
Customer message
      │
      ▼
Webhook (Telegram / website chat / email-to-webhook)
      │
      ▼
Intent Classifier  ──low confidence──▶  Escalate to human (Slack/Telegram alert)
      │ high confidence
      ▼
Route by intent (order_status / returns / refund / shipping / cancel_order)
      │
      ▼
Templated auto-reply  ──▶  Log every ticket to Google Sheets (deflection tracking)
```

---

## Results — 20-ticket simulated batch

`src/simulate_conversations.py` runs 20 hand-written test messages (phrased
differently from the classifier's training examples) through the bot and
scores it against the true intent.

| Metric | Value |
|---|---|
| Tickets simulated | 20 |
| Intent accuracy | **80.0%** |
| Auto-resolved (no human needed) | 14 |
| Escalated to human | 6 |
| Deflection rate | **70.0%** |
| Est. agent time saved (6 min/ticket avg.) | 84 minutes |

![tickets by intent](outputs/figures/01_tickets_by_intent.png)
![deflection rate](outputs/figures/02_deflection_rate.png)

The 4 misclassifications are all genuinely ambiguous phrasings (e.g. "is
next-day delivery a thing here" got read as an order-status question) —
exactly the kind of edge case a confidence threshold and human-escalation
path exist to catch rather than silently mis-answering.

---

## The n8n automation layer

`workflows/n8n_support_automation.json` is the automation design that would
wrap this classifier in production:

1. **Webhook** receives an inbound message from Telegram, a website widget,
   or an email-to-webhook gateway.
2. **Classify Intent** calls the classifier (the `src/chatbot.py` logic,
   exposed as a small internal API).
3. **Confidence check** — below threshold routes straight to human
   escalation instead of guessing.
4. **Route by intent** (Switch node) branches to the matching templated
   reply.
5. **Every ticket is logged to Google Sheets** — auto-resolved or escalated
   — so deflection rate can be tracked weekly, the same metric computed in
   `outputs/simulation_summary.csv` above.

This mirrors how a real Zapier/n8n support-automation build is structured:
classification logic lives in one small service; the *workflow* (routing,
retries, logging, alerting) lives in the no-code automation layer so
non-technical staff can see and adjust the routing rules without touching
code.

---

## Business case

- **Deflection = time saved.** At 70% deflection on this batch and a
  realistic ~6 min average human handle time per ticket, a support team
  fielding 500 tickets/week would save roughly **35 agent-hours/week** —
  before counting faster response time for customers on the auto-resolved
  70%.
- **Escalation, not silence, on uncertainty.** The confidence threshold is
  the deliberate design choice here: a bot that guesses wrong on an
  ambiguous refund question is worse than one that says "let me get you a
  human" — this is why 6 of 20 tickets escalate rather than getting a
  possibly-wrong auto-reply.

---

## Repository

```
ai-chatbot-automation-workflow/
├── src/
│   ├── knowledge_base.py         # intents, example phrases, response templates
│   ├── chatbot.py                 # TF-IDF intent classifier + CLI demo
│   ├── simulate_conversations.py  # 20-ticket batch test + metrics
│   └── 04_charts.py               # figures
├── workflows/
│   └── n8n_support_automation.json  # n8n workflow design (webhook → classify → route → log)
└── outputs/
    ├── conversation_simulation_results.csv
    ├── simulation_summary.csv
    └── figures/
```

### Reproduce

```bash
pip install -r requirements.txt
cd src
python simulate_conversations.py   # runs the 20-ticket batch, prints + saves metrics
python 04_charts.py                # generates figures
python chatbot.py                  # interactive CLI demo — type a support message
```

## Limitations

- TF-IDF/cosine similarity is a narrow-domain classifier — it works well for
  a small, bounded intent set like this one, but would not scale to
  open-ended conversation without a real LLM in the loop.
- The n8n workflow JSON is a design artifact (hand-written, matching n8n's
  real export schema) — it has not been deployed against live Telegram,
  Slack, or Google Sheets accounts.
- The 20-ticket test set is small by design (to keep every result
  individually inspectable above) — a production evaluation would use a
  much larger, continuously-updated labeled set.
