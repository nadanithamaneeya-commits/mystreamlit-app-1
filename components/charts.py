"""
Plotly chart functions for MyEduAgentOS — all dark themed
"""
from __future__ import annotations

from typing import Optional
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# ─────────────────────────────────────────────
# SHARED DARK LAYOUT
# ─────────────────────────────────────────────

COLORS = {
    "cyan":   "#00d4ff",
    "blue":   "#0066ff",
    "green":  "#00ff88",
    "red":    "#ff3366",
    "orange": "#ffaa00",
    "purple": "#7b2ff7",
    "yellow": "#ffd700",
    "text":   "#e0f2ff",
    "muted":  "rgba(180,210,240,0.5)",
    "grid":   "rgba(0,212,255,0.08)",
    "bg":     "rgba(0,0,0,0)",
}


def _base_layout(title: str = "", height: int = 320) -> dict:
    return dict(
        title=dict(
            text=title,
            font=dict(family="Orbitron, monospace", size=13,
                      color=COLORS["cyan"]),
            x=0.01,
        ),
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        font=dict(family="Inter, sans-serif", color=COLORS["text"], size=12),
        margin=dict(l=40, r=20, t=40, b=40),
        height=height,
        legend=dict(
            bgcolor="rgba(5,15,35,0.7)",
            bordercolor="rgba(0,212,255,0.15)",
            borderwidth=1,
            font=dict(color=COLORS["text"], size=11),
        ),
        xaxis=dict(
            gridcolor=COLORS["grid"],
            linecolor="rgba(0,212,255,0.15)",
            tickfont=dict(color=COLORS["muted"], size=11),
            showgrid=True,
        ),
        yaxis=dict(
            gridcolor=COLORS["grid"],
            linecolor="rgba(0,212,255,0.15)",
            tickfont=dict(color=COLORS["muted"], size=11),
            showgrid=True,
        ),
        hoverlabel=dict(
            bgcolor="rgba(5,15,35,0.95)",
            bordercolor="rgba(0,212,255,0.4)",
            font=dict(color=COLORS["text"]),
        ),
    )


# ─────────────────────────────────────────────
# ATTENDANCE TREND CHART
# ─────────────────────────────────────────────

def attendance_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Area chart of present/absent/late over time."""
    fig = go.Figure()

    if df is None or df.empty:
        fig.add_annotation(
            text="No data available",
            x=0.5, y=0.5, xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"], size=14)
        )
        fig.update_layout(**_base_layout("Attendance Trend"))
        return fig

    if "date" not in df.columns:
        fig.update_layout(**_base_layout("Attendance Trend"))
        return fig

    fig.add_trace(go.Scatter(
        x=df["date"], y=df["present"],
        name="Present",
        fill="tonexty" if len(df.columns) > 1 else "tozeroy",
        fillcolor="rgba(0,255,136,0.12)",
        line=dict(color=COLORS["green"], width=2.5),
        mode="lines",
        hovertemplate="<b>Present:</b> %{y}<br><b>Date:</b> %{x}<extra></extra>",
    ))

    if "absent" in df.columns:
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["absent"],
            name="Absent",
            fill="tozeroy",
            fillcolor="rgba(255,51,102,0.10)",
            line=dict(color=COLORS["red"], width=2),
            mode="lines",
            hovertemplate="<b>Absent:</b> %{y}<br><b>Date:</b> %{x}<extra></extra>",
        ))

    if "late" in df.columns:
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["late"],
            name="Late",
            line=dict(color=COLORS["orange"], width=1.5, dash="dot"),
            mode="lines+markers",
            marker=dict(size=5, color=COLORS["orange"]),
            hovertemplate="<b>Late:</b> %{y}<br><b>Date:</b> %{x}<extra></extra>",
        ))

    layout = _base_layout("ATTENDANCE TREND", 280)
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# ATTENDANCE PIE / DONUT CHART
# ─────────────────────────────────────────────

def attendance_pie_chart(present: int, absent: int, late: int) -> go.Figure:
    """Donut chart of today's attendance breakdown."""
    labels = ["Present", "Absent", "Late"]
    values = [present, absent, late]
    colors = [COLORS["green"], COLORS["red"], COLORS["orange"]]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.62,
        marker=dict(
            colors=colors,
            line=dict(color="rgba(2,8,16,0.8)", width=3)
        ),
        textinfo="percent",
        textfont=dict(size=12, color="#fff"),
        hovertemplate="<b>%{label}:</b> %{value} (%{percent})<extra></extra>",
    ))

    total = present + absent + late
    pct = round((present + late) / total * 100, 1) if total > 0 else 0

    fig.add_annotation(
        text=f"<b>{pct}%</b>",
        x=0.5, y=0.55,
        xref="paper", yref="paper",
        showarrow=False,
        font=dict(size=22, color=COLORS["cyan"], family="Orbitron, monospace"),
    )
    fig.add_annotation(
        text="Attendance",
        x=0.5, y=0.42,
        xref="paper", yref="paper",
        showarrow=False,
        font=dict(size=11, color=COLORS["muted"]),
    )

    layout = _base_layout("TODAY'S BREAKDOWN", 260)
    layout.pop("xaxis", None)
    layout.pop("yaxis", None)
    layout["margin"] = dict(l=10, r=10, t=40, b=10)
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# WEEKLY BAR CHART
# ─────────────────────────────────────────────

def weekly_bar_chart(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart for weekly present/absent/late."""
    fig = go.Figure()

    if df is None or df.empty:
        fig.add_annotation(
            text="No weekly data", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"], size=13)
        )
        fig.update_layout(**_base_layout("Weekly Overview"))
        return fig

    x_dates = df["date"].astype(str) if "date" in df.columns else list(range(len(df)))

    fig.add_trace(go.Bar(
        x=x_dates, y=df.get("present", []),
        name="Present",
        marker=dict(
            color=COLORS["green"],
            opacity=0.85,
            line=dict(color=COLORS["green"], width=0),
        ),
        hovertemplate="<b>Present:</b> %{y}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=x_dates, y=df.get("absent", []),
        name="Absent",
        marker=dict(
            color=COLORS["red"],
            opacity=0.75,
        ),
        hovertemplate="<b>Absent:</b> %{y}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=x_dates, y=df.get("late", []),
        name="Late",
        marker=dict(color=COLORS["orange"], opacity=0.8),
        hovertemplate="<b>Late:</b> %{y}<extra></extra>",
    ))

    layout = _base_layout("WEEKLY OVERVIEW", 280)
    layout["barmode"] = "group"
    layout["bargap"] = 0.25
    layout["bargroupgap"] = 0.08
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# STUDENT ATTENDANCE HORIZONTAL BAR
# ─────────────────────────────────────────────

def student_attendance_bar(pct_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart colored by attendance percentage."""
    fig = go.Figure()

    if pct_df is None or pct_df.empty:
        fig.add_annotation(
            text="No student data", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"], size=13)
        )
        fig.update_layout(**_base_layout("Student Attendance"))
        return fig

    df = pct_df.copy()
    if "name" not in df.columns or "pct" not in df.columns:
        fig.update_layout(**_base_layout("Student Attendance"))
        return fig

    df = df.sort_values("pct")

    bar_colors = []
    for pct in df["pct"]:
        if pct < 75:
            bar_colors.append(COLORS["red"])
        elif pct < 85:
            bar_colors.append(COLORS["orange"])
        else:
            bar_colors.append(COLORS["green"])

    fig.add_trace(go.Bar(
        y=df["name"],
        x=df["pct"],
        orientation="h",
        marker=dict(
            color=bar_colors,
            opacity=0.85,
            line=dict(color="rgba(0,0,0,0)", width=0),
        ),
        text=[f"{v:.1f}%" for v in df["pct"]],
        textposition="outside",
        textfont=dict(color=COLORS["muted"], size=11),
        hovertemplate="<b>%{y}:</b> %{x:.1f}%<extra></extra>",
    ))

    # 75% reference line
    fig.add_vline(
        x=75,
        line=dict(color=COLORS["orange"], width=1.5, dash="dash"),
        annotation_text="75% Min",
        annotation_font_color=COLORS["orange"],
        annotation_font_size=10,
    )

    height = max(280, len(df) * 35 + 60)
    layout = _base_layout("STUDENT ATTENDANCE %", min(height, 600))
    layout["xaxis"]["range"] = [0, 110]
    layout["yaxis"]["tickfont"] = dict(size=11, color=COLORS["text"])
    layout["margin"]["l"] = 140
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# RISK GAUGE CHART
# ─────────────────────────────────────────────

def risk_gauge(score: float) -> go.Figure:
    """Gauge chart for a risk score 0–100."""
    if score >= 60:
        bar_color = COLORS["red"]
    elif score >= 30:
        bar_color = COLORS["orange"]
    else:
        bar_color = COLORS["green"]

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(
            suffix="",
            font=dict(size=36, color=bar_color, family="Orbitron, monospace"),
        ),
        gauge=dict(
            axis=dict(
                range=[0, 100],
                tickwidth=1,
                tickcolor="rgba(0,212,255,0.3)",
                tickfont=dict(color=COLORS["muted"], size=10),
                dtick=25,
            ),
            bar=dict(color=bar_color, thickness=0.25),
            bgcolor="rgba(0,0,0,0.3)",
            borderwidth=0,
            steps=[
                dict(range=[0, 30], color="rgba(0,255,136,0.08)"),
                dict(range=[30, 60], color="rgba(255,170,0,0.08)"),
                dict(range=[60, 100], color="rgba(255,51,102,0.08)"),
            ],
            threshold=dict(
                line=dict(color="rgba(255,255,255,0.5)", width=2),
                thickness=0.75,
                value=score,
            ),
        ),
        domain=dict(x=[0, 1], y=[0, 1]),
    ))

    layout = _base_layout("", 200)
    layout.pop("xaxis", None)
    layout.pop("yaxis", None)
    layout["margin"] = dict(l=20, r=20, t=20, b=20)
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# MONTHLY HEATMAP
# ─────────────────────────────────────────────

def monthly_heatmap(df: pd.DataFrame) -> go.Figure:
    """Calendar heatmap of daily attendance rates."""
    fig = go.Figure()

    if df is None or df.empty:
        fig.add_annotation(
            text="No monthly data", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"], size=13)
        )
        fig.update_layout(**_base_layout("Monthly Heatmap", 300))
        return fig

    try:
        # Pivot to get daily totals
        present_df = df[df["status"] == "Present"].copy()
        total_df = df.groupby("date")["count"].sum().reset_index()
        total_df.columns = ["date", "total"]
        pres_df = present_df.groupby("date")["count"].sum().reset_index()
        pres_df.columns = ["date", "present"]
        merged = total_df.merge(pres_df, on="date", how="left").fillna(0)
        merged["pct"] = (merged["present"] / merged["total"] * 100).clip(0, 100)
        merged["date"] = pd.to_datetime(merged["date"])
        merged["day"] = merged["date"].dt.day
        merged["month"] = merged["date"].dt.strftime("%b")

        fig.add_trace(go.Scatter(
            x=merged["date"],
            y=merged["pct"],
            mode="lines+markers",
            line=dict(color=COLORS["cyan"], width=2),
            marker=dict(
                size=8,
                color=merged["pct"],
                colorscale=[
                    [0.0, COLORS["red"]],
                    [0.5, COLORS["orange"]],
                    [0.75, COLORS["cyan"]],
                    [1.0, COLORS["green"]],
                ],
                cmin=0, cmax=100,
                showscale=True,
                colorbar=dict(
                    title="Att%",
                    titlefont=dict(color=COLORS["muted"], size=10),
                    tickfont=dict(color=COLORS["muted"]),
                    thickness=10,
                    len=0.8,
                ),
            ),
            fill="tozeroy",
            fillcolor="rgba(0,212,255,0.05)",
            hovertemplate="<b>%{x}</b><br>Attendance: %{y:.1f}%<extra></extra>",
        ))

        fig.add_hline(
            y=75,
            line=dict(color=COLORS["orange"], width=1.5, dash="dash"),
            annotation_text="75% min",
            annotation_font_color=COLORS["orange"],
            annotation_font_size=10,
        )
    except Exception:
        fig.add_annotation(
            text="Unable to render heatmap", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"], size=13)
        )

    layout = _base_layout("MONTHLY ATTENDANCE TREND", 300)
    layout["yaxis"]["range"] = [0, 110]
    layout["yaxis"]["ticksuffix"] = "%"
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# SECTION COMPARISON BAR
# ─────────────────────────────────────────────

def section_comparison_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing attendance by section."""
    fig = go.Figure()
    if df is None or df.empty:
        fig.add_annotation(
            text="No section data", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"])
        )
        fig.update_layout(**_base_layout("Section Comparison", 280))
        return fig

    for status, color in [("present", COLORS["green"]),
                          ("absent", COLORS["red"]),
                          ("late", COLORS["orange"])]:
        if status in df.columns:
            fig.add_trace(go.Bar(
                x=df["section"], y=df[status],
                name=status.capitalize(),
                marker=dict(color=color, opacity=0.8),
                hovertemplate=f"<b>%{{x}}</b><br>{status.capitalize()}: %{{y}}<extra></extra>",
            ))

    layout = _base_layout("SECTION COMPARISON", 280)
    layout["barmode"] = "group"
    fig.update_layout(**layout)
    return fig


# ─────────────────────────────────────────────
# DAY-OF-WEEK ANALYSIS
# ─────────────────────────────────────────────

def day_of_week_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart of average attendance by day of week."""
    fig = go.Figure()

    if df is None or df.empty:
        fig.add_annotation(
            text="No data", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"])
        )
        fig.update_layout(**_base_layout("Day Analysis", 260))
        return fig

    try:
        df2 = df.copy()
        df2["date"] = pd.to_datetime(df2["date"])
        df2["dow"] = df2["date"].dt.day_name()
        order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        df2 = df2[df2["dow"].isin(order)]
        group = df2.groupby("dow")[["present", "absent", "late"]].mean().reindex(order).fillna(0)

        fig.add_trace(go.Bar(
            x=group.index, y=group["present"],
            name="Present",
            marker=dict(color=COLORS["cyan"], opacity=0.8),
        ))
        fig.add_trace(go.Bar(
            x=group.index, y=group["absent"],
            name="Absent",
            marker=dict(color=COLORS["red"], opacity=0.7),
        ))
    except Exception:
        fig.add_annotation(
            text="Processing error", x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False, font=dict(color=COLORS["muted"])
        )

    layout = _base_layout("AVG BY DAY OF WEEK", 260)
    layout["barmode"] = "group"
    fig.update_layout(**layout)
    return fig
