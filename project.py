import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings

warnings.filterwarnings("ignore")
sns.set_style("whitegrid")


df = pd.read_csv("C:\python\Data.csv")
year_cols = [str(y) for y in range(2000, 2024)]
df[year_cols] = df[year_cols].apply(pd.to_numeric, errors="coerce")
all_countries  = sorted(df["Country Name"].unique().tolist())
all_indicators = sorted(df["Series Name"].unique().tolist())


def separator(char="─", width=62):
    print(char * width)

def show_numbered_list(items, cols=3, width=20):
    """Print a numbered list in multiple columns."""
    for i, item in enumerate(items, 1):
        end = "\n" if i % cols == 0 else ""
        print(f"  [{i:>3}] {item:<{width}}", end=end)
    print()

def fuzzy_search(query, items):
    """Return items that contain the query string (case-insensitive)."""
    q = query.lower()
    return [item for item in items if q in item.lower()]

def pick_countries(prompt="Select countries"):
    """
    Interactive country picker.
    User can type a name (or partial name) or a number from the list.
    Returns a list of valid country names.
    """
    separator()
    print(f"\n  {prompt}")
    separator()
    print("  Available Countries:\n")
    show_numbered_list(all_countries, cols=3, width=25)

    separator()
    print("\n  HOW TO SELECT:")
    print("  • Type one or more country NUMBERS separated by commas  → e.g.  10, 45, 102")
    print("  • Type one or more country NAMES separated by commas    → e.g.  India, China, Brazil")
    print("  • Mix numbers and names                                 → e.g.  1, India, 55")
    print("  • Type a partial name to SEARCH                         → e.g.  search: afri")
    separator()

    while True:
        raw = input("\n  Your selection: ").strip()
        if not raw:
            print("  ⚠  No input detected. Please try again.")
            continue

        # Search mode
        if raw.lower().startswith("search:"):
            query   = raw[7:].strip()
            results = fuzzy_search(query, all_countries)
            if results:
                print(f"\n  Search results for '{query}':")
                show_numbered_list(results, cols=2, width=30)
            else:
                print(f"  ⚠  No countries matched '{query}'.")
            continue

        selected = []
        tokens   = [t.strip() for t in raw.split(",")]

        for token in tokens:
            if token.isdigit():
                idx = int(token) - 1
                if 0 <= idx < len(all_countries):
                    selected.append(all_countries[idx])
                else:
                    print(f"  ⚠  Number {token} is out of range (1–{len(all_countries)}). Skipped.")
            else:
                # Exact match first
                match = next((c for c in all_countries if c.lower() == token.lower()), None)
                if match:
                    selected.append(match)
                else:
                    # Partial match
                    results = fuzzy_search(token, all_countries)
                    if len(results) == 1:
                        print(f"  ✔  '{token}' matched → {results[0]}")
                        selected.append(results[0])
                    elif len(results) > 1:
                        print(f"  ⚠  '{token}' matched multiple countries: {results}")
                        print("      Please be more specific or use the number.")
                    else:
                        print(f"  ⚠  Country '{token}' not found. Skipped.")

        selected = list(dict.fromkeys(selected))   # remove duplicates, keep order
        if selected:
            print(f"\n  ✅ Selected countries: {selected}")
            confirm = input("  Confirm? (y/n): ").strip().lower()
            if confirm == "y":
                return selected
        else:
            print("  ⚠  No valid countries selected. Please try again.")


def pick_indicator(prompt="Select an indicator"):
    """
    Interactive indicator picker.
    Returns one valid indicator name.
    """
    separator()
    print(f"\n  {prompt}")
    separator()
    print("  Available Indicators:\n")
    for i, ind in enumerate(all_indicators, 1):
        print(f"  [{i:>3}] {ind}")

    separator()
    print("\n  HOW TO SELECT:")
    print("  • Type the indicator NUMBER                             → e.g.  7")
    print("  • Type part of the indicator NAME                      → e.g.  life expectancy")
    separator()

    while True:
        raw = input("\n  Your selection: ").strip()
        if not raw:
            print("  ⚠  No input detected. Please try again.")
            continue

        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(all_indicators):
                chosen = all_indicators[idx]
                print(f"\n  ✅ Selected: {chosen}")
                confirm = input("  Confirm? (y/n): ").strip().lower()
                if confirm == "y":
                    return chosen
            else:
                print(f"  ⚠  Number {raw} out of range (1–{len(all_indicators)}).")
        else:
            results = fuzzy_search(raw, all_indicators)
            if len(results) == 1:
                print(f"\n  ✅ Matched: {results[0]}")
                confirm = input("  Confirm? (y/n): ").strip().lower()
                if confirm == "y":
                    return results[0]
            elif len(results) > 1:
                print(f"\n  Multiple matches ({len(results)}):")
                for i, r in enumerate(results, 1):
                    print(f"    [{i}] {r}")
                sub = input("  Enter the number from the list above: ").strip()
                if sub.isdigit() and 1 <= int(sub) <= len(results):
                    chosen = results[int(sub) - 1]
                    print(f"\n  ✅ Selected: {chosen}")
                    return chosen
                else:
                    print("  ⚠  Invalid choice. Try again.")
            else:
                print(f"  ⚠  No indicator matched '{raw}'. Try a different keyword.")


def pick_chart_type():
    """Let user choose how to visualize."""
    separator()
    print("\n  SELECT CHART TYPE")
    separator()
    chart_types = {
        "1": ("Line Chart",   "Trend over time for multiple countries"),
        "2": ("Bar Chart",    "Compare latest value across countries"),
        "3": ("Scatter Plot", "Correlation: this indicator vs another"),
        "4": ("Heatmap",      "Country × Year grid of values"),
        "5": ("Box Plot",     "Distribution across countries by decade"),
    }
    for k, (name, desc) in chart_types.items():
        print(f"  [{k}] {name:<18} — {desc}")
    separator()

    while True:
        choice = input("\n  Enter chart number (1–5): ").strip()
        if choice in chart_types:
            print(f"\n  ✅ Chart type: {chart_types[choice][0]}")
            return choice
        print("  ⚠  Invalid choice. Enter a number from 1 to 5.")


LINE_STYLES = ["-", "--", "-.", ":", "-", "--", "-.", ":"]
MARKERS     = ["o", "s", "^", "D", "v", "P", "X", "*"]
PALETTE     = sns.color_palette("tab10", 10)


def plot_line(countries, indicator):
    """Line chart: trend over time for selected countries."""
    data = df[df["Series Name"] == indicator][["Country Name"] + year_cols]
    data = data[data["Country Name"].isin(countries)].set_index("Country Name")

    missing = [c for c in countries if c not in data.index]
    if missing:
        print(f"  ⚠  No data for: {missing} (skipped)")

    if data.empty:
        print("  ✖  No data available for the selected combination.")
        return

    x_years = list(map(int, year_cols))

    fig, ax = plt.subplots(figsize=(14, 6))
    for i, country in enumerate(data.index):
        y_vals = data.loc[country, year_cols].values
        ax.plot(x_years, y_vals,
                linestyle=LINE_STYLES[i % len(LINE_STYLES)],
                marker=MARKERS[i % len(MARKERS)],
                color=PALETTE[i % len(PALETTE)],
                markersize=4, linewidth=2, label=country)

    ax.set_title(f"{indicator}\n(2000–2023)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Year", fontsize=12)
    ax.set_ylabel(indicator.split("(")[-1].replace(")", "").strip()
                  if "(" in indicator else "Value", fontsize=11)
    ax.set_xticks(x_years[::2])
    ax.set_xticklabels(x_years[::2], rotation=45)
    ax.set_xlim(x_years[0] - 0.5, x_years[-1] + 0.5)
    ax.legend(loc="best", fontsize=9, framealpha=0.9)
    ax.grid(True, alpha=0.4)
    plt.tight_layout()
    fname = "output_line_chart.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    print(f"\n  ✔ Saved: {fname}")


def plot_bar(countries, indicator):
    """Horizontal bar chart: latest available value per country."""
    data = df[df["Series Name"] == indicator][["Country Name"] + year_cols]
    data = data[data["Country Name"].isin(countries)].copy()

    # Use latest non-NaN year for each country
    def latest_value(row):
        for y in reversed(year_cols):
            if pd.notna(row[y]):
                return row[y], y
        return np.nan, None

    data["value"], data["year"] = zip(*data.apply(latest_value, axis=1))
    data = data[["Country Name", "value", "year"]].dropna().sort_values("value", ascending=True)

    if data.empty:
        print("  ✖  No data available.")
        return

    colors = sns.color_palette("Blues_d", len(data))
    fig, ax = plt.subplots(figsize=(11, max(5, len(data) * 0.7)))
    bars = ax.barh(data["Country Name"], data["value"], color=colors)

    for bar, (_, row) in zip(bars, data.iterrows()):
        ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                f"{row['value']:.2f}  ({row['year']})",
                va="center", fontsize=9)

    ax.set_xlabel("Value", fontsize=12)
    ax.set_title(f"{indicator}\n(Latest Available Year per Country)",
                 fontsize=13, fontweight="bold")
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    fname = "output_bar_chart.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    print(f"\n  ✔ Saved: {fname}")


def plot_scatter(countries, indicator):
    """Scatter: chosen indicator vs a second indicator (user picks)."""
    print("\n  Now pick a SECOND indicator to plot on the Y-axis.")
    indicator2 = pick_indicator("Select second indicator (Y-axis)")

    d1 = df[df["Series Name"] == indicator][["Country Name", "2022"]].rename(
             columns={"2022": "x"})
    d2 = df[df["Series Name"] == indicator2][["Country Name", "2022"]].rename(
             columns={"2022": "y"})

    merged = d1.merge(d2, on="Country Name")
    if countries:
        merged = merged[merged["Country Name"].isin(countries)]
    merged = merged.dropna()

    if merged.empty:
        print("  ✖  No overlapping data for 2022.")
        return

    fig, ax = plt.subplots(figsize=(11, 7))
    ax.scatter(merged["x"], merged["y"], alpha=0.7, s=70,
               color="#1f77b4", edgecolors="white", linewidth=0.5)

    for _, row in merged.iterrows():
        ax.annotate(row["Country Name"], (row["x"], row["y"]),
                    fontsize=7, alpha=0.8,
                    xytext=(4, 4), textcoords="offset points")

    # Trend line
    m, b = np.polyfit(merged["x"], merged["y"], 1)
    x_line = np.linspace(merged["x"].min(), merged["x"].max(), 100)
    ax.plot(x_line, m * x_line + b, color="red", linewidth=2, label="Trend")

    ax.set_xlabel(indicator, fontsize=10)
    ax.set_ylabel(indicator2, fontsize=10)
    ax.set_title(f"Correlation (2022)\nX: {indicator[:60]}\nY: {indicator2[:60]}",
                 fontsize=12, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    fname = "output_scatter.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    print(f"\n  ✔ Saved: {fname}")


def plot_heatmap(countries, indicator):
    """Heatmap: countries × selected years."""
    snap_years = ["2000", "2005", "2010", "2015", "2020", "2022", "2023"]

    data = df[df["Series Name"] == indicator][["Country Name"] + snap_years]
    data = data[data["Country Name"].isin(countries)].set_index("Country Name")

    # Drop year columns that are entirely NaN
    valid_years = [y for y in snap_years if data[y].notna().any()]
    data = data[valid_years].dropna(how="all")

    if data.empty:
        print("  ✖  No data available for heatmap.")
        return

    fig, ax = plt.subplots(figsize=(max(10, len(valid_years) * 1.5),
                                    max(5, len(data) * 0.6)))
    sns.heatmap(data, annot=True, fmt=".1f", cmap="YlOrRd",
                linewidths=0.5, linecolor="white",
                cbar_kws={"label": "Value"}, ax=ax)
    ax.set_title(f"{indicator}\n(Heatmap)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("")
    plt.tight_layout()
    fname = "output_heatmap.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    print(f"\n  ✔ Saved: {fname}")


def plot_boxplot(countries, indicator):
    """Box plot: distribution by decade."""
    data = df[df["Series Name"] == indicator][["Country Name"] + year_cols]
    data = data[data["Country Name"].isin(countries)]

    decade_map = {
        "2000s": [str(y) for y in range(2000, 2010)],
        "2010s": [str(y) for y in range(2010, 2020)],
        "2020s": [str(y) for y in range(2020, 2024)],
    }

    rows = []
    for decade, cols in decade_map.items():
        valid = [c for c in cols if c in data.columns]
        vals = data[valid].values.flatten()
        vals = vals[~np.isnan(vals)]
        rows.extend([(decade, v) for v in vals])

    box_df = pd.DataFrame(rows, columns=["Decade", "Value"])

    if box_df.empty:
        print("  ✖  No data available for box plot.")
        return

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.boxplot(data=box_df, x="Decade", y="Value",
                palette=["#3498db", "#2ecc71", "#e74c3c"],
                width=0.5,
                flierprops=dict(marker="o", markersize=2, alpha=0.4),
                ax=ax)
    ax.set_title(f"{indicator}\n(Distribution by Decade — Selected Countries)",
                 fontsize=13, fontweight="bold")
    ax.set_ylabel("Value")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    fname = "output_boxplot.png"
    plt.savefig(fname, dpi=150)
    plt.show()
    print(f"\n  ✔ Saved: {fname}")


CHART_FN = {
    "1": plot_line,
    "2": plot_bar,
    "3": plot_scatter,
    "4": plot_heatmap,
    "5": plot_boxplot,
}

def main():
    separator("═")
    print("   GLOBAL HEALTH STATISTICS — INTERACTIVE VISUALIZER")
    print(f"   Dataset: {df['Country Name'].nunique()} countries  ·  "
          f"{df['Series Name'].nunique()} indicators  ·  2000–2023")
    separator("═")

    while True:
        # Step 1: Pick countries
        countries = pick_countries("STEP 1 — Choose countries to visualize")

        # Step 2: Pick indicator
        indicator = pick_indicator("STEP 2 — Choose a health indicator")

        # Step 3: Pick chart type
        chart_choice = pick_chart_type()

        # Step 4: Generate chart
        separator()
        print("\n  Generating chart...\n")
        CHART_FN[chart_choice](countries, indicator)

        # Step 5: Continue?
        separator()
        again = input("\n  Generate another chart? (y/n): ").strip().lower()
        if again != "y":
            print("\n  Goodbye! All charts saved.\n")
            separator("═")
            break


if __name__ == "__main__":
    main()