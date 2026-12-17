from kivy.clock import Clock
from morphui.uix.progress import MorphLinearProgress


def test_linear_progress_canvas_tracks_width_changes():
    progress = MorphLinearProgress(value=0.5, size=(100, 8))
    for _ in range(3):
        Clock.tick()
    initial_right = progress._track_line.points[2]

    progress.width = 300
    for _ in range(3):
        Clock.tick()

    expected_right = progress.right - progress.thickness / 2
    assert initial_right < expected_right
    assert progress._track_line.points[2] == expected_right
    assert progress._indicator_line.points[2] == (
        progress.x + progress.thickness / 2
        + (progress.width - progress.thickness) * progress.value)
