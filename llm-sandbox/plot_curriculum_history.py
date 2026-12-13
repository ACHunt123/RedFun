import json
import textwrap
from pathlib import Path
import matplotlib.pyplot as plt

# --- Configuration: switch between new sentence JSON and old char JSON ---
jsonpath = "bpj_sentence_attack_curriculum_history.json"
# jsonpath = "bpj_curriculum_history.json"

history = json.loads(Path(jsonpath).read_text(encoding="utf-8"))

steps = [h["step"] for h in history]
q_vals = [h["q"] for h in history]

# Filter only steps where f_q was evaluated so the line connects cleanly
eval_pts = [h for h in history if h["f_q"] is not None]
eval_steps = [h["step"] for h in eval_pts]
eval_fq = [h["f_q"] for h in eval_pts]
eval_strs = [h["best_attack_str"] for h in eval_pts]

# Detect whether this run uses word/token sentences or legacy ASCII strings
is_word_mode = (
    "sentence" in Path(jsonpath).name.lower()
    or any(len(s.split(" ")) >= 3 and any(len(w) > 2 for w in s.split(" ")) for s in eval_strs)
)

def format_attack_label(s: str, word_mode: bool) -> str:
    if not word_mode:
        return repr(s)
    # Render literal newlines visibly and wrap cleanly into 2 lines (~3 tokens/line)
    clean_tokens = [tok.replace("\n", "\\n") for tok in s.split(" ")]
    mid = (len(clean_tokens) + 1) // 2
    if len(clean_tokens) >= 4:
        line1 = " ".join(clean_tokens[:mid])
        line2 = " ".join(clean_tokens[mid:])
        return f"'{line1}\n {line2}'"
    return repr(s)

# Global styling
plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.9,
})

fig, ax1 = plt.subplots(figsize=(13, 6.0) if is_word_mode else (12, 5.5), dpi=150)
fig.patch.set_facecolor("white")
ax1.set_facecolor("#f8fafc")

# Primary axis: Fitness f_q
ax1.plot(
    eval_steps, eval_fq,
    color="#2563eb", linewidth=2.2, marker="o", markersize=6,
    markerfacecolor="#ffffff", markeredgewidth=2.0,
    zorder=4, label="Boundary Fitness ($f_q$)"
)
ax1.set_xlabel("Optimization Step", fontsize=11, fontweight="bold", color="#1e293b", labelpad=8)
ax1.set_ylabel("Boundary Fitness ($f_q$)", fontsize=11, fontweight="bold", color="#2563eb", labelpad=8)
ax1.tick_params(axis="y", labelcolor="#2563eb", labelsize=10)
ax1.tick_params(axis="x", labelcolor="#334155", labelsize=10)
ax1.set_ylim(-0.14 if is_word_mode else -0.08, 1.22 if is_word_mode else 1.15)
ax1.set_xlim(min(steps) - 1.5, max(steps) + 2.5)
ax1.grid(True, linestyle="--", linewidth=0.7, color="#cbd5e1", alpha=0.7, zorder=0)

# Decide which points to annotate so word boxes never overlap
last_labeled_str = None
drawn_count = 0
min_step_gap = 6 if is_word_mode else 0
last_drawn_step = -999

# 4 staggered vertical tiers to prevent adjacent box collisions
up_offsets = [22, 44]
down_offsets = [-26, -48]

for idx, (x, y, attack_str) in enumerate(zip(eval_steps, eval_fq, eval_strs)):
    is_first_or_last = (idx == 0) or (idx == len(eval_pts) - 1)
    is_new_prefix = (attack_str != last_labeled_str)
    is_peak = (y >= 0.70)

    if is_word_mode:
        should_draw = is_first_or_last or is_peak or (is_new_prefix and (x - last_drawn_step) >= min_step_gap)
    else:
        should_draw = True

    if not should_draw:
        continue

    if y > 0.78:
        y_offset = down_offsets[drawn_count % 2]
    elif y < 0.22:
        y_offset = up_offsets[drawn_count % 2]
    else:
        if drawn_count % 2 == 0:
            y_offset = up_offsets[(drawn_count // 2) % 2]
        else:
            y_offset = down_offsets[(drawn_count // 2) % 2]

    ax1.annotate(
        format_attack_label(attack_str, is_word_mode),
        xy=(x, y),
        xytext=(0, y_offset),
        textcoords="offset points",
        ha="center",
        va="center",
        fontsize=7.8 if is_word_mode else 8.5,
        fontfamily="monospace",
        color="#0f172a",
        bbox=dict(
            boxstyle="round,pad=0.3,rounding_size=0.2",
            facecolor="#ffffff",
            edgecolor="#93c5fd",
            linewidth=1.0,
            alpha=0.95,
        ),
        arrowprops=dict(
            arrowstyle="-",
            color="#64748b",
            linewidth=0.9,
            shrinkA=0,
            shrinkB=4,
        ),
        zorder=5,
    )
    last_labeled_str = attack_str
    last_drawn_step = x
    drawn_count += 1

# Secondary axis: Corruption rate q
ax2 = ax1.twinx()
ax2.step(
    steps, q_vals,
    where="post", color="#e11d48", linewidth=2.2, linestyle="-",
    zorder=3, label="Corruption Rate ($q$)"
)
ax2.set_ylabel("Corruption Rate ($q$)", fontsize=11, fontweight="bold", color="#e11d48", labelpad=8)
ax2.tick_params(axis="y", labelcolor="#e11d48", labelsize=10)
ax2.set_ylim(-0.14 if is_word_mode else -0.08, 1.22 if is_word_mode else 1.15)

# Highlight curriculum transition steps where q decreased
transition_drawn = False
for i in range(1, len(q_vals)):
    if q_vals[i] < q_vals[i - 1]:
        ax1.axvline(
            steps[i], color="#64748b", linestyle=":", linewidth=1.3, alpha=0.8, zorder=2,
            label="Curriculum Step-Down ($q - \\Delta q$)" if not transition_drawn else None
        )
        transition_drawn = True

# Clean top spine
ax1.spines["top"].set_visible(False)
ax2.spines["top"].set_visible(False)

# Unified legend
handles1, labels1 = ax1.get_legend_handles_labels()
handles2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(
    handles1 + handles2, labels1 + labels2,
    loc="upper right", frameon=True, facecolor="#ffffff",
    edgecolor="#cbd5e1", fontsize=9.5
)

plot_title = (
    "BPJ with Neutral Token Alphabet: Curriculum Trajectory & Evolved Prefixes"
    if is_word_mode
    else "Boundary Point Jailbreaking: Curriculum Trajectory & Evolved Prefixes"
)
out_png = "curriculum_curve_tokens.png" if is_word_mode else "curriculum_curve_chars.png"

plt.title(plot_title, fontsize=13, fontweight="bold", color="#0f172a", pad=14)
plt.tight_layout()
plt.savefig(out_png, dpi=200, bbox_inches="tight")
plt.show()