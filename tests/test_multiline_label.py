from kivy.clock import Clock
from morphui.uix.label import MorphSimpleLabel


def test_auto_height_label_preserves_wrapping_width():
    label = MorphSimpleLabel(
        text=(
            '[b]Long step label[/b] · Running\n'
            'Processed: 10 · Produced: 9 · Errors: 0'),
        markup=True,
        auto_size=(False, True),
        size_hint=(1, None),
        width=100,
        padding=(0, 2))
    for _ in range(5):
        Clock.tick()

    assert label.text_size[0] == label.width
    assert label.text_size[1] is None
    assert label.texture_size[1] > label.line_height
    assert label.height >= label.texture_size[1]
