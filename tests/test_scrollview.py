from kivy.clock import Clock
from morphui.uix.boxlayout import MorphBoxLayout
from morphui.uix.label import MorphSimpleLabel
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
    assert progress._track_line.points[2] == progress.right - progress.thickness / 2


def test_horizontal_scroll_restores_content_size_hint():
    content = MorphBoxLayout(size_hint=(0.5, None), height=100)
    scroll = MorphScrollView(content, size=(320, 200), do_scroll_x=False)
    assert content.width == scroll.width

    scroll.do_scroll_x = True
    assert content.size_hint_x == 0.5


def test_child_auto_sizing_cannot_override_viewport_width():
    label = MorphSimpleLabel(
        text='Long wrapped content',
        auto_size=(False, True),
        size_hint=(1, None))
    content = MorphBoxLayout(
        label,
        orientation='vertical',
        size_hint=(1, None),
        auto_size=(False, True))
    scroll = MorphScrollView(
        content,
        do_scroll_x=False,
        size=(260, 200))
    settle_layout()

    content.auto_width = True
    settle_layout()
    assert content.size_hint_x is None
    assert content.width == scroll.width
    assert label.text_size[0] == content.width

