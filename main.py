import random
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

from final_project.city import City

SEED = 42
SIZE = 10
STEPS = 180  # 15 años x 12 meses
AREA_RATES = {0: (100, 200), 1: (50, 250), 2: (250, 350), 3: (150, 450)}
REPORTS = Path(__file__).parent / "reports"

AREA_COLORS = {0: "tab:blue", 1: "tab:orange", 2: "tab:green", 3: "tab:red"}
AREA_NAMES = {
    0: "Area 0 (bottom-left)",
    1: "Area 1 (bottom-right)",
    2: "Area 2 (top-left)",
    3: "Area 3 (top-right)",
}


def current_price(place):
    """Most recent sale price of a place."""
    return place.price[max(place.price)]


def mean_prices(city):
    """Mean current price of the places of each area at this step."""
    rows = []
    for area in AREA_RATES:
        prices = [current_price(p) for p in city.places if p.area == area]
        rows.append({"step": city.step, "area": area,
                     "mean_price": sum(prices) / len(prices)})
    return rows


def run_simulation(bid_rule="v0"):
    """Run the simulation and record the mean current price of each area."""

    random.seed(SEED)  # misma semilla = mismos resultados
    city = City(SIZE, AREA_RATES, bid_rule=bid_rule)
    city.initialize()

    history = mean_prices(city)
    for _ in range(STEPS):
        city.iterate()
        history.extend(mean_prices(city))

    return city, pd.DataFrame(history)


def compute_wealth(city):
    """Wealth = current profits + most recent sale price of every asset."""

    rows = []
    for host in city.hosts:
        property_value = sum(current_price(city.places[pid]) for pid in host.assets)
        rows.append({
            "host_id": host.host_id,
            "area": host.area,
            "n_assets": len(host.assets),
            "wealth": host.profits + property_value,
        })
    return pd.DataFrame(rows)


def plot_graph1(wealth):
    """Vertical bar chart of host wealth, sorted, coloured by area of origin."""

    df = wealth.sort_values("wealth").reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(18, 6))
    ax.bar(range(len(df)), df["wealth"], color=df["area"].map(AREA_COLORS))
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(df["host_id"], rotation=90, fontsize=6)
    ax.set_xlim(-0.6, len(df) - 0.4)
    ax.set_xlabel("Host ID (sorted by wealth)")
    ax.set_ylabel("Total wealth (profits + value of properties)")
    ax.set_title(f"Host wealth after {STEPS} months ({STEPS // 12} years)")
    ax.legend(
        handles=[Patch(color=c, label=AREA_NAMES[a]) for a, c in AREA_COLORS.items()],
        title="Host's area of origin",
    )

    fig.tight_layout()
    fig.savefig(REPORTS / "graph1.png", dpi=200)
    plt.close(fig)


def plot_graph2(history, version, ylim):
    """Mean current property price per area over time (log scale)."""

    rule = {
        "v0": "original rule: buyer bids all its profits",
        "v1": "modified rule: buyer bids asking price + 10%",
    }[version]

    fig, ax = plt.subplots(figsize=(10, 6))
    for area, data in history.groupby("area"):
        growth = data["mean_price"].iloc[-1] / data["mean_price"].iloc[0]
        ax.plot(data["step"], data["mean_price"], color=AREA_COLORS[area],
                label=f"{AREA_NAMES[area]}: x{growth:.1f}")

    ax.set_yscale("log")
    ax.set_ylim(*ylim)
    ax.set_xlim(0, STEPS)
    ax.set_xlabel("Month")
    ax.set_ylabel("Mean property price in the area (log scale)")
    ax.set_title(f"How property prices evolve ({version}: {rule})")
    ax.legend(title="Area: final price / initial price", loc="upper left")
    ax.grid(True, which="major", alpha=0.3)

    fig.tight_layout()
    fig.savefig(REPORTS / f"graph2_{version}.png", dpi=200)
    plt.close(fig)


def main():
    REPORTS.mkdir(exist_ok=True)

    # Regla original: graph1 y graph2_v0
    city_v0, history_v0 = run_simulation("v0")
    wealth_v0 = compute_wealth(city_v0)
    plot_graph1(wealth_v0)

    # Regla modificada: graph2_v1 (para comparar en la diapositiva 2)
    city_v1, history_v1 = run_simulation("v1")

    # Mismo eje Y en las dos versiones para que se puedan comparar
    both = pd.concat([history_v0, history_v1])
    ylim = (both["mean_price"].min() * 0.8, both["mean_price"].max() * 1.5)
    plot_graph2(history_v0, "v0", ylim)
    plot_graph2(history_v1, "v1", ylim)

    for name, city in [("v0", city_v0), ("v1", city_v1)]:
        owners = sum(1 for h in city.hosts if h.assets)
        print(f"{name}: {owners} hosts still own at least one place")
    print(f"Graphs saved in {REPORTS}")


if __name__ == "__main__":
    main()
