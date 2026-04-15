import os
import json
import matplotlib.pyplot as plt
import numpy as np

def setup_publication_style():
    """Forces Matplotlib to use native LaTeX-style Computer Modern fonts."""
    plt.rcParams.update({
        "font.family": "serif",
        "mathtext.fontset": "cm",
        "axes.labelsize": 12,
        "font.size": 10,
        "legend.fontsize": 10,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "figure.figsize": (7, 4.5),
        "figure.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02
    })

def extract_time_from_json(filepath):
    """Safely extracts the final optimization time from the JSON."""
    if not os.path.exists(filepath):
        return None # File missing implies a crash/timeout

    with open(filepath, 'r') as f:
        data = json.load(f)

    # Check final_state first (Gradient Descent format)
    if 'final_state' in data and 'total_optimization_time_seconds' in data['final_state']:
        return data['final_state']['total_optimization_time_seconds']

    # Fallback to the last recorded iteration (Black-box format)
    if 'iteration_history' in data and len(data['iteration_history']) > 0:
        return data['iteration_history'][-1].get('time_elapsed_seconds', None)

    return None

def generate_scaling_barchart(save_path="optimization_scaling_bars.pdf"):
    setup_publication_style()

    resolutions = ["scalar", "2", "4", "8", "16", "32", "64"]
    param_counts = [1, 4, 16, 64, 256, 1024, 4096]

    methods = ["grad", "cma", "powell"]
    labels = ["Ours (Adjoint GD)", "CMA-ES", "Powell (SciPy)"]
    colors = ["tab:blue", "tab:orange", "tab:green"]

    data_matrix = {m: [] for m in methods}

    for res in resolutions:
        for m in methods:
            # --- EXPLICIT OVERRIDES ---
            # Force a timeout for runs we know failed/timed-out,
            # even if a JSON was partially written.
            if m == "cma" and res == "64":
                t = None
            else:
                filepath = f"{m}_{res}.json"
                t = extract_time_from_json(filepath)

            data_matrix[m].append(t)

    # Determine Y-axis limits based ONLY on valid data
    all_valid_times = [t for m in methods for t in data_matrix[m] if t is not None]
    max_valid_time = max(all_valid_times) if all_valid_times else 600

    # Cap the chart slightly above the highest successful run
    y_cap = max_valid_time * 1.15

    fig, ax = plt.subplots()

    x = np.arange(len(param_counts))
    width = 0.25
    offsets = [-width, 0, width]

    for i, m in enumerate(methods):
        x_pos = x + offsets[i]
        y_vals = []
        is_timeout = []

        for t in data_matrix[m]:
            if t is None:
                y_vals.append(y_cap)
                is_timeout.append(True)
            else:
                y_vals.append(t)
                is_timeout.append(False)

        bars = ax.bar(x_pos, y_vals, width, label=labels[i], color=colors[i], alpha=0.9, zorder=3)

        for bar, timeout in zip(bars, is_timeout):
            if timeout:
                bar.set_hatch('////')
                bar.set_edgecolor('white')
                bar.set_alpha(0.4)

                ax.text(bar.get_x() + bar.get_width()/2, y_cap * 0.95, 'Timeout',
                        ha='center', va='top', rotation=90, fontsize=8, color='black', alpha=0.8, zorder=4)

    # Style Adjustments
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.set_xlabel('Parameter Count ($N$)')
    ax.set_ylabel('Time to Convergence (Seconds)')

    ax.set_xticks(x)
    ax.set_xticklabels([f"{n}" for n in param_counts])
    ax.set_ylim(0, y_cap)

    ax.grid(axis='y', linestyle=':', alpha=0.6, zorder=0)
    ax.legend(loc='upper left', frameon=False)

    plt.savefig(save_path, format='pdf', transparent=True)
    plt.close(fig)
    print(f"\nScaling bar chart successfully saved to: {save_path}")

if __name__ == "__main__":
    generate_scaling_barchart()
