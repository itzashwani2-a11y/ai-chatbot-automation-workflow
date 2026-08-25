"""Generate a summary figure from the conversation simulation results."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(OUT_DIR / "conversation_simulation_results.csv")

counts = df["predicted_intent"].value_counts().sort_values()
fig, ax = plt.subplots(figsize=(8, 4.5))
colors = ["#c44e52" if i == "unknown" else "#4c72b0" for i in counts.index]
ax.barh(counts.index, counts.values, color=colors)
ax.set_xlabel("Ticket count")
ax.set_title("Simulated Support Tickets by Resolved Intent (20-ticket batch)")
fig.tight_layout()
fig.savefig(FIG_DIR / "01_tickets_by_intent.png")
plt.close(fig)

auto = (~df["escalated_to_human"]).sum()
esc = df["escalated_to_human"].sum()
fig, ax = plt.subplots(figsize=(5, 5))
ax.pie(
    [auto, esc],
    labels=[f"Auto-resolved ({auto})", f"Escalated to human ({esc})"],
    colors=["#2ca02c", "#dd8452"],
    autopct="%1.0f%%",
    startangle=90,
)
ax.set_title("Deflection Rate")
fig.tight_layout()
fig.savefig(FIG_DIR / "02_deflection_rate.png")
plt.close(fig)

print(f"Saved 2 figures to {FIG_DIR}")
