from kivy.clock import Clock
from morphui.uix.boxlayout import MorphBoxLayout
from morphui.uix.progress import MorphLinearProgress
from morphui.uix.scrollview import MorphScrollView


def settle_layout():
    for _ in range(3):
        Clock.tick()


def test_non_horizontal_scroll_content_tracks_viewport_width():
    progress = MorphLinearProgress()
    content = MorphBoxLayout(
        progress,
        orientation='vertical',
        size_hint=(1, None),
        auto_size=(False, True))
    scroll = MorphScrollView(
        content,
        do_scroll_x=False,
        size=(320, 200))
    settle_layout()

    assert content.width == scroll.width
    assert progress.width == content.width

    scroll.width = 480
    settle_layout()
    assert content.width == 480
    assert progress.width == content.width


def test_horizontal_scroll_restores_content_size_hint():
    content = MorphBoxLayout(size_hint=(0.5, None), height=100)
    scroll = MorphScrollView(content, size=(320, 200), do_scroll_x=False)
    assert content.width == scroll.width

    scroll.do_scroll_x = True
    assert content.size_hint_x == 0.5

