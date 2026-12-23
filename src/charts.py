"""Plotly figures for the normalized NeoWs feed."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def distance_diameter_chart(frame: pd.DataFrame) -> go.Figure:
    """Plot miss distance against estimated diameter with its full range."""
    fig = go.Figure(go.Scatter(
        x=frame["miss_km"], y=frame["diameter_mid_m"], mode="markers",
        text=frame["name"],
        customdata=frame[["diameter_min_m", "diameter_max_m", "lunar_distances",
                          "speed_kmh", "hazardous"]].to_numpy(),
        marker={"color": frame["hazardous"].map({True: "#e45756", False: "#4c9fdb"}),
                "size": 9, "opacity": 0.8},
        error_y={"type": "data", "symmetric": False,
                 "array": frame["diameter_max_m"] - frame["diameter_mid_m"],
                 "arrayminus": frame["diameter_mid_m"] - frame["diameter_min_m"]},
        hovertemplate=("%{text}<br>Miss: %{x:,.1f} km (%{customdata[2]:.2f} LD)"
                       "<br>Diameter midpoint: %{y:,.1f} m"
                       "<br>Range: %{customdata[0]:,.1f}–%{customdata[1]:,.1f} m"
                       "<br>Speed: %{customdata[3]:,.1f} km/h"
                       "<br>Potentially hazardous: %{customdata[4]}<extra></extra>"),
    ))
    fig.update_layout(xaxis_title="Miss distance (km)", yaxis_title="Estimated diameter (m)",
                      margin={"l": 10, "r": 10, "t": 20, "b": 10})
    return fig


def lunar_distribution_chart(frame: pd.DataFrame) -> go.Figure:
    """Show the distribution of approaches in lunar-distance bins."""
    fig = px.histogram(frame, x="lunar_distances", nbins=30,
                       labels={"lunar_distances": "Miss distance (LD)"})
    fig.update_traces(hovertemplate="Miss distance: %{x} LD<br>Approaches: %{y}<extra></extra>")
    fig.update_layout(yaxis_title="Approaches (count)", bargap=0.08,
                      margin={"l": 10, "r": 10, "t": 20, "b": 10})
    return fig
