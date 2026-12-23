"""Illustrative 3D asteroid models and distance diagrams for the dashboard."""

import numpy as np
import plotly.graph_objects as go


def asteroid_model(neo_id: str) -> go.Figure:
    """Build a repeatable, stylized rocky surface for an object ID.

    NeoWs does not provide a shape model. Geometry is illustrative and does
    not represent the asteroid's measured shape, spin, or surface.
    """
    seed = sum((i + 1) * byte for i, byte in enumerate(str(neo_id).encode("utf-8")))
    rng = np.random.default_rng(seed)
    longitude, latitude = np.meshgrid(np.linspace(0, 2 * np.pi, 91),
                                      np.linspace(0, np.pi, 61))
    ux = np.sin(latitude) * np.cos(longitude)
    uy = np.sin(latitude) * np.sin(longitude)
    uz = np.cos(latitude)
    relief = np.zeros_like(ux)
    for frequency, amplitude in [(2, 0.11), (5, 0.055), (11, 0.024), (23, 0.012)]:
        direction = rng.normal(size=3)
        direction /= np.linalg.norm(direction)
        phase = rng.uniform(0, 2 * np.pi)
        relief += amplitude * np.sin(frequency * (direction[0] * ux +
                                     direction[1] * uy + direction[2] * uz) + phase)
    for _ in range(28):
        center = rng.normal(size=3)
        center /= np.linalg.norm(center)
        distance = np.sqrt(np.maximum(0, 2 - 2 * (center[0] * ux +
                                    center[1] * uy + center[2] * uz)))
        width = rng.uniform(0.07, 0.27)
        relief -= 0.075 * np.exp(-(distance / width) ** 2)
        relief += 0.025 * np.exp(-((distance - width) / (width * 0.25)) ** 2)
    radius = 1 + relief
    fig = go.Figure(go.Surface(
        x=ux * radius * 1.22, y=uy * radius * 0.88, z=uz * radius * 0.96,
        surfacecolor=relief, colorscale=[
            [0, "#272b35"], [0.25, "#474957"], [0.5, "#77717a"],
            [0.75, "#a69a91"], [1, "#d8c6ac"]],
        showscale=False, hoverinfo="skip",
        lighting={"ambient": 0.48, "diffuse": 0.85, "specular": 0.22,
                  "roughness": 0.85, "fresnel": 0.12},
        lightposition={"x": 80, "y": 30, "z": 100},
    ))
    fig.update_layout(
        template=None, paper_bgcolor="rgba(0,0,0,0)", height=430,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        scene={"xaxis": {"visible": False}, "yaxis": {"visible": False},
               "zaxis": {"visible": False}, "bgcolor": "rgba(0,0,0,0)",
               "aspectmode": "data",
               "camera": {"eye": {"x": 1.45, "y": 1.45, "z": 1.05}}},
        uirevision=str(neo_id),
    )
    return fig


def distance_diagram(lunar_distances: float) -> go.Figure:
    """Draw a radial distance comparison, with no implied orbital direction."""
    extent = max(1.25, lunar_distances * 1.2)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[0, max(1, lunar_distances)], y=[0, 0], mode="lines",
        line={"color": "#546485", "width": 2, "dash": "dot"}, hoverinfo="skip"))
    fig.add_trace(go.Scatter(
        x=[0, 1, lunar_distances], y=[0, 0, 0], mode="markers+text",
        marker={"size": [20, 10, 14], "color": ["#44b8ff", "#c7d4e8", "#ffb454"]},
        text=["Earth", "Moon", "NEO"], textposition=["top center", "bottom center", "top center"],
        hovertemplate="%{text}: %{x:.2f} LD<extra></extra>",
    ))
    fig.update_layout(
        template=None, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#c9d7ee"}, height=145, showlegend=False,
        margin={"l": 25, "r": 25, "t": 22, "b": 30},
        xaxis={"title": "Distance from Earth (LD)", "range": [-extent * 0.06, extent],
               "gridcolor": "#26344f", "zeroline": False},
        yaxis={"visible": False, "range": [-1, 1], "fixedrange": True},
    )
    return fig
