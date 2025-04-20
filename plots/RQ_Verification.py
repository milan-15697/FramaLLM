import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import pandas as pd

your_data_corrected = {
    "loop-new": {"Fully Verified": 3, "Partially Verified": 4, "Non Verified": 0, "Total Programs": 7},
    "loop-invariants": {"Fully Verified": 5, "Partially Verified": 1, "Non Verified": 2, "Total Programs": 8},
    "loop-invgen": {"Fully Verified": 0, "Partially Verified": 3, "Non Verified": 0, "Total Programs": 3},
    "loop-simple": {"Fully Verified": 1, "Partially Verified": 0, "Non Verified": 0, "Total Programs": 1},
    "loops": {"Fully Verified": 4, "Partially Verified": 7, "Non Verified": 0, "Total Programs": 13},
    "loop-industry-pat": {"Fully Verified": 0, "Partially Verified": 1, "Non Verified": 0, "Total Programs": 1},
    "loop-crafted": {"Fully Verified": 0, "Partially Verified": 1, "Non Verified": 1, "Total Programs": 2},
}

paper_data_relevant = {
    "loop-invariants": 3,
    "loop-new": 1,
    "loop-invgen": 0,
    "loop-simple": 1,
    "loops": 5,
    "loop-industry-pat": 0,
    "loop-crafted": 0
}

categories = list(your_data_corrected.keys())

fig1, ax1 = plt.subplots(figsize=(12, 8))
y_pos = np.arange(len(categories))
bar_width = 0.2
approaches_your = ["Fully Verified", "Partially Verified", "Non Verified"]
colors_your = ["#2ecc71", "#f39c12", "#e74c3c"]
color_paper = "#3498db"

for i, approach in enumerate(approaches_your):
    values = [your_data_corrected[cat][approach] for cat in categories]
    ax1.barh(y_pos + i * bar_width - bar_width, values, height=bar_width, color=colors_your[i], label=f"Result - {approach}")

paper_values = [paper_data_relevant.get(cat, 0) for cat in categories]
ax1.barh(y_pos + bar_width * 2, paper_values, height=bar_width, color=color_paper, label="Paper (Janßen et al.) - GPT Verified")

ax1.set_yticks(y_pos + bar_width / 2)
ax1.set_yticklabels([f"{cat} (Total: {your_data_corrected[cat]['Total Programs']})" for cat in categories])
ax1.invert_yaxis()
ax1.set_xlabel("Number of Programs")
ax1.set_title("Comparison of Verification Results")
ax1.legend(fontsize='small')
ax1.grid(axis='x', linestyle='--', alpha=0.6)
plt.tight_layout()

fig4, ax4 = plt.subplots(figsize=(12, 8))
your_verified_total = [your_data_corrected[cat]["Fully Verified"] + your_data_corrected[cat]["Partially Verified"] for cat in categories]
your_verified_fully = [your_data_corrected[cat]["Fully Verified"] for cat in categories]
paper_verified = [paper_data_relevant.get(cat, 0) for cat in categories]

ax4.plot(categories, your_verified_total, marker='o', linestyle='-', color="#5dade2", label='Result (Fully + Partially Verified)')
ax4.plot(categories, your_verified_fully, marker='s', linestyle='--', color="#2ecc71", label='Result (Fully Verified)')
ax4.plot(categories, paper_verified, marker='x', linestyle='--', color="#a569bd", label='Paper (Janßen et al.) - GPT Verified')

ax4.set_xlabel("Benchmark Category")
ax4.set_ylabel("Number of Verified Programs")
ax4.set_title("Comparison of Verified Programs")
ax4.legend(fontsize='small')
ax4.grid(axis='y', linestyle='--', alpha=0.6)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.show()