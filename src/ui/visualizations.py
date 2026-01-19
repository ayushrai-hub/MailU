"""
Data visualization utilities for MailU Streamlit interface.

This module provides advanced visualizations including:
- Email volume over time
- Category trends
- Sender network graphs (optional)
- Response time heatmaps
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from src.models.email_models import Email
from sqlalchemy.orm import Session
from sqlalchemy import func


def plot_email_volume_over_time(
    emails: List[Email],
    time_unit: str = "day",
    show_trend: bool = True,
    interactive: bool = True
) -> go.Figure:
    """
    Plot email volume over time with interactive features.
    
    Args:
        emails: List of Email objects
        time_unit: Time unit for grouping ('day', 'week', 'month')
        show_trend: Whether to show trend line
        interactive: Whether chart should be interactive
        
    Returns:
        Plotly figure object
    """
    if not emails:
        # Return empty figure
        fig = go.Figure()
        fig.add_annotation(
            text="No email data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Convert emails to DataFrame
    df = pd.DataFrame([
        {
            "date": email.date.date() if email.date and isinstance(email.date, datetime) else None,
            "count": 1
        }
        for email in emails if email.date
    ])
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No email data with dates available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Group by time unit
    df["date"] = pd.to_datetime(df["date"])
    
    if time_unit == "day":
        df_grouped = df.groupby(df["date"].dt.date).agg({"count": "sum"}).reset_index()
        df_grouped.columns = ["date", "count"]
    elif time_unit == "week":
        df["week"] = df["date"].dt.to_period("W").dt.start_time
        df_grouped = df.groupby("week").agg({"count": "sum"}).reset_index()
        df_grouped.columns = ["date", "count"]
    elif time_unit == "month":
        df["month"] = df["date"].dt.to_period("M").dt.start_time
        df_grouped = df.groupby("month").agg({"count": "sum"}).reset_index()
        df_grouped.columns = ["date", "count"]
    else:
        raise ValueError(f"Invalid time_unit: {time_unit}. Must be 'day', 'week', or 'month'")
    
    # Create figure
    fig = go.Figure()
    
    # Main line
    fig.add_trace(go.Scatter(
        x=df_grouped["date"],
        y=df_grouped["count"],
        mode="lines+markers",
        name="Email Count",
        line=dict(color="#1f77b4", width=2),
        marker=dict(size=8),
        hovertemplate="<b>Date:</b> %{x}<br><b>Count:</b> %{y}<extra></extra>"
    ))
    
    # Trend line if requested
    if show_trend and len(df_grouped) > 1:
        z = np.polyfit(range(len(df_grouped)), df_grouped["count"], 1)
        p = np.poly1d(z)
        fig.add_trace(go.Scatter(
            x=df_grouped["date"],
            y=p(range(len(df_grouped))),
            mode="lines",
            name="Trend",
            line=dict(color="#ff9800", width=2, dash="dash"),
            hovertemplate="<b>Trend:</b> %{y:.1f}<extra></extra>"
        ))
    
    # Update layout
    fig.update_layout(
        title=f"Email Volume Over Time (by {time_unit})",
        xaxis_title="Date",
        yaxis_title="Number of Emails",
        hovermode="x unified",
        template="plotly_white",
        showlegend=show_trend
    )
    
    return fig


def plot_category_trends(
    emails: List[Email],
    time_unit: str = "day",
    top_categories: Optional[int] = None
) -> go.Figure:
    """
    Plot category distribution over time with stacked area chart.
    
    Args:
        emails: List of Email objects
        time_unit: Time unit for grouping ('day', 'week', 'month')
        top_categories: Limit to top N categories (None for all)
        
    Returns:
        Plotly figure object
    """
    if not emails:
        fig = go.Figure()
        fig.add_annotation(
            text="No email data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Convert to DataFrame
    df = pd.DataFrame([
        {
            "date": email.date.date() if email.date and isinstance(email.date, datetime) else None,
            "category": email.category or "uncategorized"
        }
        for email in emails if email.date
    ])
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No email data with dates available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Group by date and category
    df["date"] = pd.to_datetime(df["date"])
    
    if time_unit == "day":
        df["time_key"] = df["date"].dt.date
    elif time_unit == "week":
        df["time_key"] = df["date"].dt.to_period("W").dt.start_time
    elif time_unit == "month":
        df["time_key"] = df["date"].dt.to_period("M").dt.start_time
    else:
        raise ValueError(f"Invalid time_unit: {time_unit}")
    
    # Count by time and category
    df_grouped = df.groupby(["time_key", "category"]).size().reset_index(name="count")
    
    # Get top categories if specified
    if top_categories:
        top_cats = df.groupby("category").size().nlargest(top_categories).index.tolist()
        df_grouped = df_grouped[df_grouped["category"].isin(top_cats)]
    
    # Pivot for stacked area
    df_pivot = df_grouped.pivot(index="time_key", columns="category", values="count").fillna(0)
    
    # Create figure
    fig = go.Figure()
    
    # Add area for each category
    colors = px.colors.qualitative.Set3
    for i, category in enumerate(df_pivot.columns):
        fig.add_trace(go.Scatter(
            x=df_pivot.index,
            y=df_pivot[category],
            mode="lines",
            name=category,
            stackgroup="one",
            fillcolor=colors[i % len(colors)],
            line=dict(width=0.5, color=colors[i % len(colors)]),
            hovertemplate=f"<b>{category}:</b> %{{y}}<extra></extra>"
        ))
    
    # Update layout
    fig.update_layout(
        title=f"Category Distribution Over Time (by {time_unit})",
        xaxis_title="Date",
        yaxis_title="Number of Emails",
        hovermode="x unified",
        template="plotly_white",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig


def plot_response_time_heatmap(
    emails: List[Email],
    show_weekend: bool = True
) -> go.Figure:
    """
    Plot email activity heatmap by time of day and day of week.
    
    Args:
        emails: List of Email objects
        show_weekend: Whether to include weekends
        
    Returns:
        Plotly figure object
    """
    if not emails:
        fig = go.Figure()
        fig.add_annotation(
            text="No email data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Extract time data
    data = []
    for email in emails:
        if not email.date or not isinstance(email.date, datetime):
            continue
        
        hour = email.date.hour
        day_of_week = email.date.strftime("%A")
        
        if not show_weekend and day_of_week in ["Saturday", "Sunday"]:
            continue
        
        data.append({"hour": hour, "day": day_of_week})
    
    if not data:
        fig = go.Figure()
        fig.add_annotation(
            text="No email data with timestamps available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Count emails by hour and day
    df_grouped = df.groupby(["day", "hour"]).size().reset_index(name="count")
    
    # Order days
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    if not show_weekend:
        day_order = [d for d in day_order if d not in ["Saturday", "Sunday"]]
    
    df_grouped["day"] = pd.Categorical(df_grouped["day"], categories=day_order, ordered=True)
    
    # Pivot for heatmap
    df_pivot = df_grouped.pivot(index="day", columns="hour", values="count").fillna(0)
    
    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=df_pivot.values,
        x=[f"{h:02d}:00" for h in range(24)],
        y=df_pivot.index,
        colorscale="YlOrRd",
        hovertemplate="<b>Day:</b> %{y}<br><b>Hour:</b> %{x}<br><b>Count:</b> %{z}<extra></extra>",
        colorbar=dict(title="Email Count")
    ))
    
    # Update layout
    fig.update_layout(
        title="Email Activity Heatmap (Hour of Day vs Day of Week)",
        xaxis_title="Hour of Day",
        yaxis_title="Day of Week",
        template="plotly_white",
        height=400
    )
    
    return fig


def plot_sender_network_graph(
    emails: List[Email],
    top_senders: int = 20,
    min_connections: int = 2
) -> Optional[go.Figure]:
    """
    Plot network graph of sender relationships (optional visualization).
    
    Note: This is a simplified version. For full network graphs,
    consider using networkx and plotly together.
    
    Args:
        emails: List of Email objects
        top_senders: Number of top senders to include
        min_connections: Minimum connections required to show a node
        
    Returns:
        Plotly figure object or None if insufficient data
    """
    if not emails or len(emails) < min_connections:
        return None
    
    # Count emails by sender
    sender_counts = {}
    for email in emails:
        sender = email.from_email
        if sender:
            sender_counts[sender] = sender_counts.get(sender, 0) + 1
    
    if not sender_counts:
        return None
    
    # Get top senders
    top_sender_list = sorted(sender_counts.items(), key=lambda x: x[1], reverse=True)[:top_senders]
    
    if len(top_sender_list) < 2:
        return None
    
    # Create nodes and edges (simplified - based on co-occurrence in threads)
    nodes = [{"name": sender, "count": count} for sender, count in top_sender_list]
    node_names = [n["name"] for n in nodes]
    
    # Simple edge calculation: senders in same thread
    edges = []
    thread_senders = {}
    for email in emails:
        if email.thread_id and email.from_email in node_names:
            if email.thread_id not in thread_senders:
                thread_senders[email.thread_id] = set()
            thread_senders[email.thread_id].add(email.from_email)
    
    # Create edges from thread connections
    edge_counts = {}
    for thread_id, senders in thread_senders.items():
        sender_list = list(senders)
        for i in range(len(sender_list)):
            for j in range(i + 1, len(sender_list)):
                edge = tuple(sorted([sender_list[i], sender_list[j]]))
                edge_counts[edge] = edge_counts.get(edge, 0) + 1
    
    # Filter edges by minimum connections
    edges = [
        {"source": s1, "target": s2, "weight": w}
        for (s1, s2), w in edge_counts.items()
        if w >= min_connections
    ]
    
    if not edges:
        return None
    
    # For now, return a simple bar chart instead of full network graph
    # Full network graph requires networkx which may not be installed
    df = pd.DataFrame([
        {"sender": n["name"], "email_count": n["count"]}
        for n in nodes
    ])
    
    fig = px.bar(
        df,
        x="sender",
        y="email_count",
        title=f"Top {top_senders} Senders (Network Preview)",
        labels={"sender": "Sender Email", "email_count": "Email Count"},
        color="email_count",
        color_continuous_scale="Blues"
    )
    
    fig.update_layout(
        template="plotly_white",
        xaxis_tickangle=-45,
        height=500
    )
    
    return fig


def render_dashboard_visualizations(
    db_session: Session,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> None:
    """
    Render all dashboard visualizations in one place.
    
    Args:
        db_session: Database session
        start_date: Start date for filtering
        end_date: End date for filtering
    """
    # Build query
    query = db_session.query(Email)
    if start_date:
        query = query.filter(Email.date >= start_date)
    if end_date:
        query = query.filter(Email.date <= end_date)
    
    emails = query.all()
    
    if not emails:
        st.warning("No emails found for the selected date range.")
        return
    
    # Email volume over time
    st.subheader("📈 Email Volume Over Time")
    time_unit = st.selectbox("Time Unit", ["day", "week", "month"], key="volume_time_unit")
    volume_fig = plot_email_volume_over_time(emails, time_unit=time_unit)
    st.plotly_chart(volume_fig, use_container_width=True)
    
    # Category trends
    st.subheader("📊 Category Trends")
    category_fig = plot_category_trends(emails, time_unit=time_unit)
    st.plotly_chart(category_fig, use_container_width=True)
    
    # Response time heatmap
    st.subheader("🔥 Email Activity Heatmap")
    heatmap_fig = plot_response_time_heatmap(emails)
    st.plotly_chart(heatmap_fig, use_container_width=True)
    
    # Sender network (optional)
    with st.expander("🌐 Sender Network Graph"):
        top_senders = st.slider("Top Senders", 5, 50, 20, key="top_senders_slider")
        network_fig = plot_sender_network_graph(emails, top_senders=top_senders)
        if network_fig:
            st.plotly_chart(network_fig, use_container_width=True)
        else:
            st.info("Insufficient data for network graph visualization.")
