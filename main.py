import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

SEED = 42
STEPS = 180
AREA_RATES = {0: (100, 200), 1: (50, 250), 2: (250, 350), 3: (150, 450)}
REPORTS = Path(__file__).parent / "reports"


def run_simulation():
    from final_project.city import City

    random.seed(SEED)
    np.random.seed(SEED)
    city = City(10, AREA_RATES)
    city.initialize()
    for _ in range(STEPS):
        city.iterate()
    return city


def compute_wealth(city):
    rows = []
    for host in city.hosts:
        property_value = 0
        for pid in host.assets:
            prices = city.places[pid].price
            property_value += prices[max(prices)]  # precio más reciente
        rows.append({
            "host_id": host.host_id,
            "area": host.area,
            "wealth": host.profits + property_value,
        })
    return pd.DataFrame(rows)


def plot_graph1(df):
    df = df.sort_values("wealth")
    colors = {0: "tab:blue", 1: "tab:orange", 2: "tab:green", 3: "tab:red"}

    fig, ax = plt.subplots(figsize=(18, 6))
    ax.bar(range(len(df)), df["wealth"], color=df["area"].map(colors))
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(df["host_id"], rotation=90, fontsize=6)
    ax.set_xlabel("Host ID")
    ax.set_ylabel("Total wealth")
    ax.set_title("Host wealth after 180 months")
    ax.legend(handles=[Patch(color=c, label=f"Area {a}") for a, c in colors.items()])

    REPORTS.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(REPORTS / "graph1.png", dpi=200)
    plt.close(fig)


def main():
    # Datos inventados, solo para probar el gráfico
    test_data = pd.DataFrame({
        "host_id": range(8),
        "area": [0, 1, 2, 3, 0, 1, 2, 3],
        "wealth": [50, 20, 80, 40, 10, 70, 30, 60],
    })
    plot_graph1(test_data)


if __name__ == "__main__":
    main()