"""
analytics/analytics.py
------------------------
Reusable Plotly chart builders for the psychologist and admin dashboards.
Each function accepts a pandas DataFrame (typically produced by querying the
database via SQLAlchemy + pd.read_sql) and returns a Plotly Figure.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

THEME_COLORS = ["#2563EB", "#0D9488", "#60A5FA", "#5EEAD4", "#1E3A8A", "#99F6E4"]


def _empty_figure(message: str = "No data available yet") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(size=16, color="#64748B"))
    fig.update_layout(xaxis=dict(visible=False), yaxis=dict(visible=False),
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       height=300)
    return fig


def revenue_trend_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: date, revenue"""
    if df.empty:
        return _empty_figure()
    fig = px.area(df, x="date", y="revenue", markers=True,
                   color_discrete_sequence=[THEME_COLORS[1]])
    fig.update_layout(title="Revenue Trend", xaxis_title="Date", yaxis_title="Revenue (USD)",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def daily_appointments_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: date, count"""
    if df.empty:
        return _empty_figure()
    fig = px.bar(df, x="date", y="count", color_discrete_sequence=[THEME_COLORS[0]])
    fig.update_layout(title="Daily Appointments", xaxis_title="Date", yaxis_title="Appointments",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def monthly_appointments_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: month, count"""
    if df.empty:
        return _empty_figure()
    fig = px.line(df, x="month", y="count", markers=True,
                   color_discrete_sequence=[THEME_COLORS[4]])
    fig.update_layout(title="Monthly Appointments", xaxis_title="Month", yaxis_title="Appointments",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def active_users_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: date, active_users"""
    if df.empty:
        return _empty_figure()
    fig = px.line(df, x="date", y="active_users", markers=True,
                   color_discrete_sequence=[THEME_COLORS[2]])
    fig.update_layout(title="Active Users Over Time", plot_bgcolor="rgba(0,0,0,0)",
                       paper_bgcolor="rgba(0,0,0,0)")
    return fig


def most_booked_psychologists_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: name, bookings"""
    if df.empty:
        return _empty_figure()
    df = df.sort_values("bookings", ascending=True)
    fig = px.bar(df, x="bookings", y="name", orientation="h",
                 color_discrete_sequence=[THEME_COLORS[3]])
    fig.update_layout(title="Most Booked Psychologists", xaxis_title="Bookings", yaxis_title="",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def popular_specialties_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: specialty, count"""
    if df.empty:
        return _empty_figure()
    fig = px.pie(df, names="specialty", values="count", hole=0.45,
                 color_discrete_sequence=THEME_COLORS)
    fig.update_layout(title="Most Popular Specialties")
    return fig


def gender_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: gender, count"""
    if df.empty:
        return _empty_figure()
    fig = px.pie(df, names="gender", values="count", hole=0.45,
                 color_discrete_sequence=THEME_COLORS)
    fig.update_layout(title="Gender Distribution")
    return fig


def age_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: age_group, count"""
    if df.empty:
        return _empty_figure()
    fig = px.bar(df, x="age_group", y="count", color_discrete_sequence=[THEME_COLORS[0]])
    fig.update_layout(title="Age Distribution", xaxis_title="Age Group", yaxis_title="Users",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def ratings_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: rating, count"""
    if df.empty:
        return _empty_figure()
    fig = px.bar(df, x="rating", y="count", color_discrete_sequence=[THEME_COLORS[1]])
    fig.update_layout(title="Ratings Distribution", xaxis_title="Rating (stars)",
                       yaxis_title="Number of Reviews",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def active_psychologists_chart(df: pd.DataFrame) -> go.Figure:
    """df columns: date, active_psychologists"""
    if df.empty:
        return _empty_figure()
    fig = px.line(df, x="date", y="active_psychologists", markers=True,
                   color_discrete_sequence=[THEME_COLORS[5]])
    fig.update_layout(title="Active Psychologists Over Time",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig
