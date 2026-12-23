import pytest

pytest.importorskip('matplotlib')

from kivy.core.window import Window
from kivy.tests.common import UnitTestTouch
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from morphui.uix.visualization import MorphChart
from morphui.uix.visualization.hover import hover_boxes, hover_rows, nearest_target


@pytest.mark.parametrize('orientation', ['vertical', 'horizontal'])
def test_stacked_bar_hover_uses_individual_segment(orientation):
    fig = Figure()
    ax = fig.subplots()
    if orientation == 'vertical':
        ax.bar(['A', 'B'], [2, 4])
        top = ax.bar(['A', 'B'], [5, 6], bottom=[2, 4])
        xy, expected, category_axis = (1, 8), (1, 6), 'x'
    else:
        ax.barh(['A', 'B'], [2, 4])
        top = ax.barh(['A', 'B'], [5, 6], left=[2, 4])
        xy, expected, category_axis = (8, 1), (6, 1), 'y'
    FigureCanvasAgg(fig).draw()

    hit = nearest_target(ax, tuple(ax.transData.transform(xy)), radius=12)

    assert hit is not None
    assert hit.artist is top.patches[1]
    assert hit.index == 1
    assert hit.xy == expected
    assert dict(hover_rows(ax, hit, True, True, None))[category_axis] == 'B'


@pytest.mark.parametrize('orientation', ['vertical', 'horizontal'])
def test_boxplot_hover_reports_summary_from_whisker(orientation):
    fig = Figure()
    ax = fig.subplots()
    artists = ax.boxplot([[0, 1, 2, 3, 4], [2, 4, 6, 8, 10]],
                         orientation=orientation, tick_labels=['First', 'Second'],
                         patch_artist=orientation == 'horizontal')
    FigureCanvasAgg(fig).draw()
    horizontal = orientation == 'horizontal'
    xy = (9, 2) if horizontal else (2, 9)

    hit = nearest_target(ax, tuple(ax.transData.transform(xy)), radius=12,
                         boxes=hover_boxes(artists, horizontal))

    assert hit is not None
    assert hit.artist is artists['boxes'][1]
    assert hit.index == 1
    rows = dict(hover_rows(ax, hit, True, True, None))
    assert rows['y' if horizontal else 'x'] == 'Second'
    assert float(rows['x' if horizontal else 'y']) == 6
    assert [float(rows[key]) for key in ('Q1', 'Q3', 'Lower whisker', 'Upper whisker')] == [
        4, 8, 2, 10]
    assert hover_rows(ax, hit, not horizontal, horizontal, None) == [
        ('y' if horizontal else 'x', 'Second')]


def test_nearest_sample_respects_pixel_distance_visibility_and_radius():
    fig = Figure(figsize=(6, 3))
    ax = fig.subplots()
    ax.set(xlim=(0, 10), ylim=(0, 10))
    ax.plot([4.8, 8], [5.4, 8])
    scatter = ax.scatter([5.35, 5], [5, float('nan')])
    ax.scatter([5], [5], visible=False)
    FigureCanvasAgg(fig).draw()
    mouse = tuple(ax.transData.transform((5, 5)))

    hit = nearest_target(ax, mouse, radius=30)

    assert hit is not None
    assert hit.artist is ax.lines[0]
    assert hit.index == 0
    assert nearest_target(ax, mouse, radius=4) is None
    hit = nearest_target(ax, tuple(ax.transData.transform((5.35, 5))), radius=12)
    assert hit is not None
    assert hit.artist is scatter
    assert hit.index == 0


def test_hover_tool_toggles_tooltip_without_replacing_coordinate_locator():
    chart = MorphChart(size=(480, 350), size_hint=(None, None))
    fig = Figure()
    ax = fig.subplots()
    ax.set_xlabel('Time')
    line, = ax.plot([1, 2], [4, 5])
    chart.figure = fig
    plot = chart.plot_widget
    plot.hover_data = lambda artist, index: {'Sample': 'B'} if (artist, index) == (line, 1) else None
    controls = chart.toolbar.menu.identities
    coordinate = controls.chart_toolbar_coordinate_button
    hover = controls.chart_toolbar_hover_button
    Window.add_widget(chart)
    try:
        Window.dispatch('on_cursor_leave')
        px, py = map(float, ax.transData.transform((2, 5)))
        ox, oy = plot.to_window(*plot.pos)
        mouse = (px + ox, py + oy)

        coordinate.active = True
        plot.on_mouse_move(Window, mouse)
        assert chart.info_label.text
        assert not plot._hover_label.opacity

        hover._do_release()
        plot.on_mouse_move(Window, mouse)
        assert not coordinate.active
        assert not chart.info_label.text
        assert plot._hover_label.opacity == 1
        assert [row.split(':')[0] for row in plot._hover_label.text.splitlines()] == [
            'Time', 'y', 'Sample']

        plot.hover_show_x = plot.hover_show_y = False
        plot.on_mouse_move(Window, mouse)
        assert plot._hover_label.text == 'Sample: B'
        plot.on_mouse_move(Window, (ox, oy))
        assert not plot._hover_label.opacity

        plot.on_mouse_move(Window, mouse)
        Window.dispatch('on_cursor_leave')
        assert not plot._hover_label.opacity

        plot.on_mouse_move(Window, mouse)
        plot.on_touch_down(UnitTestTouch(*mouse))
        assert not plot._hover_label.opacity
        plot.on_touch_up(UnitTestTouch(ox - 1, oy - 1))
        plot.on_mouse_move(Window, mouse)
        assert plot._hover_label.opacity

        pan = controls.chart_toolbar_pan_button
        pan._do_release()
        assert plot.figure_canvas.widgetlock.locked()
        plot.show_hover = True
        assert hover.active and not pan.active
        assert not plot.figure_canvas.widgetlock.locked()

        plot.on_mouse_move(Window, mouse)
        chart.figure = Figure()
        assert not plot._hover_label.opacity
        assert hover.active
    finally:
        hover.active = False
        Window.remove_widget(chart)
