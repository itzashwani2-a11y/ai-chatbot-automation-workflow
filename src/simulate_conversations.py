"""Run a batch of synthetic support tickets through the chatbot and report
deflection rate, escalation rate, and per-intent accuracy — the metrics a
support-automation business case is actually built on.

Portfolio project — synthetic test set. Ticket phrasing is written by hand to
be realistic paraphrases distinct from the classifier's training examples in
knowledge_base.py.
"""
from pathlib import Path
import pandas as pd
from chatbot import SupportChatbot

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# (message, true_intent) — phrased differently from knowledge_base.py examples
TEST_TICKETS = [
    ("hey can you tell me where my package is right now", "order_status"),
    ("still waiting on delivery, any news?", "order_status"),
    ("order #4471 hasn't moved in 5 days", "order_status"),
    ("I'd like to send this jacket back, wrong size", "returns"),
    ("what's your return window", "returns"),
    ("item arrived broken, how do I get a replacement or return", "returns"),
    ("do you deliver outside the US", "shipping"),
    ("what's the cost to ship to Canada", "shipping"),
    ("is next-day delivery a thing here", "shipping"),
    ("I returned my item two weeks ago, no refund yet", "refund"),
    ("checking on the status of my money back", "refund"),
    ("please cancel order 8823 before it ships", "cancel_order"),
    ("can this purchase still be stopped", "cancel_order"),
    ("hello", "greeting"),
    ("good afternoon!", "greeting"),
    ("let me talk to someone real please", "human_handoff"),
    ("this bot isn't helping, transfer me to support staff", "human_handoff"),
    ("do you sell gift cards", "unknown"),
    ("what's the weather like today", "unknown"),
    ("can I get a discount code", "unknown"),
]

bot = SupportChatbot()
rows = []
for message, true_intent in TEST_TICKETS:
    reply = bot.classify(message)
    predicted = "unknown" if reply.escalate and reply.intent == "unknown" else reply.intent
    correct = predicted == true_intent
    rows.append(
        dict(
            message=message,
            true_intent=true_intent,
            predicted_intent=reply.intent,
            confidence=round(reply.confidence, 3),
            escalated_to_human=reply.escalate,
            correct=correct,
        )
    )

df = pd.DataFrame(rows)
df.to_csv(OUT_DIR / "conversation_simulation_results.csv", index=False)

total = len(df)
accuracy = df["correct"].mean() * 100
auto_handled = (~df["escalated_to_human"]).sum()
escalated = df["escalated_to_human"].sum()
deflection_rate = auto_handled / total * 100

AVG_HUMAN_HANDLE_MINUTES = 6
minutes_saved = auto_handled * AVG_HUMAN_HANDLE_MINUTES

summary = pd.DataFrame(
    [
        dict(
            total_tickets=total,
            intent_accuracy_pct=round(accuracy, 1),
            auto_handled=int(auto_handled),
            escalated_to_human=int(escalated),
            deflection_rate_pct=round(deflection_rate, 1),
            agent_minutes_saved=int(minutes_saved),
        )
    ]
)
summary.to_csv(OUT_DIR / "simulation_summary.csv", index=False)

print(df.to_string(index=False))
print("\n=== SUMMARY ===")
print(summary.to_string(index=False))
print(
    f"\nAt {deflection_rate:.0f}% deflection and ~{AVG_HUMAN_HANDLE_MINUTES} min/ticket "
    f"average human handle time, this batch alone represents "
    f"~{minutes_saved} minutes of agent time saved."
)
