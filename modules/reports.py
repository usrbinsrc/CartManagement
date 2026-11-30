import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

FIG_SIZE = (6.4, 3.7)
PALETTE = {
    "accent": "#9a8c98", "orange": "#8d5524", "soft": "#c9ada7",
    "ink": "#2b2d42", "grid": "#9a8c98", "axis": "#9a8c98",
}


def _style(ax, pal):
    """Render a transparent chart that matches the CHASE IT palette."""
    ax.set_facecolor("none")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(pal["axis"])
    ax.tick_params(colors=pal["ink"], labelsize=8)
    ax.grid(axis="y", color=pal["grid"], linewidth=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(pal["ink"])
    ax.yaxis.label.set_color(pal["ink"])


def _figure():
    fig, ax = plt.subplots(figsize=FIG_SIZE)
    fig.patch.set_alpha(0)
    return fig, ax


def orders_dataframe(orders):
    rows = []
    for order in orders:
        rows.append({
            "Order ID": order.get("order_id"),
            "Customer": order.get("username"),
            "Date": order.get("date"),
            "Total": order.get("total", 0),
            "Items": sum(item.get("quantity", 0) for item in order.get("items", []))
        })
    return pd.DataFrame(rows)


def sales_by_day_chart(orders):
    pal = PALETTE
    df = orders_dataframe(orders)
    if df.empty:
        return None
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"])
    if df.empty:
        return None
    daily = df.groupby(df["Date"].dt.date)["Total"].sum()
    labels = [d.strftime("%d %b") for d in daily.index]
    fig, ax = _figure()
    ax.plot(labels, daily.values, color=pal["accent"], marker="o", markerfacecolor=pal["orange"],
            markeredgecolor=pal["ink"], linewidth=2.2, markersize=7)
    ax.fill_between(labels, daily.values, color=pal["soft"], alpha=0.6)
    ax.set_ylabel("Sales (PKR)")
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(lambda value, _: f"{value:,.0f}")
    _style(ax, pal)
    fig.tight_layout()
    return fig


def top_products_chart(orders):
    pal = PALETTE
    counts = {}
    for order in orders:
        for item in order.get("items", []):
            counts[item["name"]] = counts.get(item["name"], 0) + item["quantity"]
    if not counts:
        return None
    top = pd.Series(counts).sort_values(ascending=False).head(5).sort_values()
    fig, ax = _figure()
    labels = [name if len(name) <= 24 else name[:23] + "…" for name in top.index]
    ax.barh(labels, top.values, color=pal["orange"], height=0.55)
    ax.set_xlabel("Quantity sold")
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    _style(ax, pal)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=pal["grid"], linewidth=0.8)
    fig.tight_layout()
    return fig
