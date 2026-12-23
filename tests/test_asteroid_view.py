"""Tests for the illustrative observatory visualizations."""

from src.asteroid_view import asteroid_model, distance_diagram


def test_model_is_repeatable_and_varies_by_id():
    """An ID produces a stable illustration with rotatable 3D geometry."""
    first = asteroid_model("123")
    assert first.data[0].type == "surface"
    assert first.to_json() == asteroid_model("123").to_json()
    assert first.to_json() != asteroid_model("456").to_json()


def test_distance_diagram_uses_lunar_distance():
    """The radial comparison places the Moon at one LD."""
    fig = distance_diagram(2.5)
    assert list(fig.data[1].x) == [0, 1, 2.5]
    assert fig.to_json()
