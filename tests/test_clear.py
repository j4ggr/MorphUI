from datetime import date
from types import SimpleNamespace

import pytest

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.tests.common import UnitTestTouch

from morphui.uix.boxlayout import MorphBoxLayout
from morphui.uix.dropdown import MorphDropdownFilterFieldOutlined
from morphui.uix.dropdown import MorphDropdownMultiselectOutlined
from morphui.uix.dropdown import MorphDropdownSelect
from morphui.uix.floatlayout import MorphFloatLayout
from morphui.uix.pickers import MorphDockedDatePickerFieldOutlined
from morphui.uix.textfield import MorphTextFieldOutlined


def test_textfield_clear_removes_text() -> None:
    field = MorphTextFieldOutlined(text='content')

    field.clear()

    assert field.text == ''


def test_dropdown_select_clear_removes_selected_label() -> None:
    dropdown = MorphDropdownSelect(label_text='Selected item')

    dropdown.clear()

    assert dropdown.label_text == ''


def test_dropdown_filter_field_clear_removes_text_and_filter() -> None:
    dropdown = MorphDropdownFilterFieldOutlined(
        items=[
            {'label_text': 'First'},
            {'label_text': 'Second'},],
        text='Fir',)

    dropdown.clear()

    assert dropdown.text == ''
    assert dropdown.dropdown_menu.dropdown_list.filter_value == ''


def test_dropdown_multiselect_clear_removes_all_state() -> None:
    dropdown = MorphDropdownMultiselectOutlined(
        items=[
            {'label_text': 'First'},
            {'label_text': 'Second'},],)
    dropdown.add_selected_option('First')
    dropdown.add_selected_option('Second')
    dropdown._text_input.text = 'unfinished'

    dropdown.clear()

    assert dropdown.selected_options == []
    assert dropdown.text == ''
    assert dropdown._options_container.children == [dropdown._text_input]

def test_dropdown_multiselect_ctrl_click_toggles_option() -> None:
    dropdown = MorphDropdownMultiselectOutlined(
        items=[
            {'label_text': 'First'},
            {'label_text': 'Second'},],)
    dropdown.dropdown_menu.scale_enabled = False
    dropdown.focus = True
    dropdown.add_selected_option('First')
    dropdown._update_chips()
    dropdown.dropdown_menu.dropdown_list.modifiers = ['ctrl']

    dropdown.on_item_release(SimpleNamespace(label_text='First'), 0)
    dropdown._update_chips()
    dropdown._update_selection_indicators()

    assert dropdown.selected_options == []
    assert (
        dropdown.dropdown_menu.dropdown_list._source_items[0]
        ['normal_trailing_icon'] == '')
    assert dropdown.focus
    assert dropdown.dropdown_menu.is_open
    assert dropdown._text_input.parent is dropdown._options_container

    dropdown.on_item_release(SimpleNamespace(label_text='Second'), 1)
    dropdown._update_chips()
    assert dropdown.selected_options == ['Second']
    dropdown._update_selection_indicators()
    assert (
        dropdown.dropdown_menu.dropdown_list._source_items[1]
        ['normal_trailing_icon'] == 'check')

    dropdown.focus = False


def test_dropdown_multiselect_plain_click_closes_menu() -> None:
    dropdown = MorphDropdownMultiselectOutlined(
        items=[{'label_text': 'First'}],)
    dropdown.dropdown_menu.scale_enabled = False
    dropdown.focus = True
    assert dropdown.dropdown_menu.is_open

    dropdown.on_item_release(SimpleNamespace(label_text='First'), 0)

    assert not dropdown.focus
    assert not dropdown.dropdown_menu.is_open


def test_dropdown_multiselect_chip_layout_settles(caplog) -> None:
    dropdown = MorphDropdownMultiselectOutlined(
        items=[{'label_text': str(i)} for i in range(3)],
        size_hint=(1, None),)
    root = MorphBoxLayout(dropdown)
    Window.add_widget(root)
    dropdown.dropdown_menu.scale_enabled = False
    try:
        dropdown.focus = True
        dropdown.dropdown_menu.dropdown_list.modifiers = ['ctrl']
        for i in range(3):
            dropdown.on_item_release(SimpleNamespace(label_text=str(i)), i)
            Clock.tick()
            Clock.tick_draw()

        children = list(reversed(dropdown._options_container.children))
        assert children[-1] is dropdown._text_input
        assert [chip.label_text for chip in children[:-1]] == ['0', '1', '2']
        for _ in range(5):
            Clock.tick()
            Clock.tick_draw()

        assert not Clock.get_before_frame_events()
        assert 'too much iteration' not in caplog.text
        assert dropdown.focus
        assert dropdown.dropdown_menu.is_open
    finally:
        dropdown.focus = False
        Window.remove_widget(root)


def _advance_frames(count: int = 25) -> None:
    for _ in range(count):
        Clock.tick()
        Clock.tick_draw()


@pytest.fixture(params=[False, True], ids=['no-animation', 'animated'])
def open_multiselect(request):
    dropdown = MorphDropdownMultiselectOutlined(
        items=[
            {
                'label_text': str(i),
                'ripple_enabled': False,
                'min_state_time': 0,}
            for i in range(40)],
        size_hint=(None, None),
        width=450,
        pos=(100, Window.height - 150),)
    root = MorphFloatLayout(dropdown)
    Window.add_widget(root)
    dropdown.dropdown_menu.scale_enabled = request.param
    try:
        dropdown.add_selected_option('0')
        dropdown.focus = True
        _advance_frames()
        dropdown.dropdown_menu.dropdown_list.scroll_y = 0.5
        _advance_frames(5)
        yield dropdown
    finally:
        dropdown.focus = False
        dropdown.dropdown_menu.dismiss()
        Window.remove_widget(root)
        _advance_frames(5)


def _visible_menu_item(dropdown):
    view = dropdown.dropdown_menu.dropdown_list
    children = [
        child for child in view.layout_manager.children
        if view.collide_point(*child.to_window(*child.center))]
    return children[len(children) // 2]


def test_ctrl_mouse_click_never_dismisses_menu(open_multiselect) -> None:
    dropdown = open_multiselect
    menu = dropdown.dropdown_menu
    view = menu.dropdown_list
    item = _visible_menu_item(dropdown)
    option = item.label_text
    lifecycle = []
    menu.bind(
        on_pre_dismiss=lambda *_: lifecycle.append('dismiss'),
        on_pre_open=lambda *_: lifecycle.append('open'))
    dropdown.bind(focus=lambda _, value: lifecycle.append(('focus', value)))
    scroll_y = view.scroll_y
    view.modifiers = ['ctrl']
    touch = UnitTestTouch(*item.to_window(*item.center))

    touch.touch_down()
    touch.touch_up()
    assert dropdown.focus
    assert menu.is_open
    assert not lifecycle

    # Releasing the key must not change the delayed click's meaning.
    view.modifiers = []
    _advance_frames()

    expected = {'0', option}
    assert set(dropdown.selected_options) == expected
    assert len(dropdown.selected_options) == len(expected)
    assert view.scroll_y == pytest.approx(scroll_y)
    assert not lifecycle
    assert dropdown.focus
    assert menu.is_open

    item = next(
        child for child in view.layout_manager.children
        if child.label_text == option)
    view.modifiers = ['ctrl']
    touch = UnitTestTouch(*item.to_window(*item.center))
    touch.touch_down()
    touch.touch_up()
    _advance_frames()
    assert dropdown.selected_options == ['0']
    assert not lifecycle
    assert view.scroll_y == pytest.approx(scroll_y)


@pytest.mark.parametrize('mode', ['plain', 'shift', 'outside'])
def test_mouse_click_still_dismisses_menu(open_multiselect, mode) -> None:
    dropdown = open_multiselect
    menu = dropdown.dropdown_menu
    view = menu.dropdown_list
    item = _visible_menu_item(dropdown)
    option = item.label_text
    if mode == 'outside':
        view.modifiers = ['ctrl']
        position = (Window.width - 1, Window.height - 1)
    else:
        view.modifiers = ['shift'] if mode == 'shift' else []
        position = item.to_window(*item.center)

    touch = UnitTestTouch(*position)
    touch.touch_down()
    touch.touch_up()
    _advance_frames()

    assert not dropdown.focus
    assert not menu.is_open
    assert set(dropdown.selected_options) == (
        {'0'} if mode == 'outside' else {'0', option})


def test_multiselect_checks_follow_selection_and_recycling(open_multiselect):
    dropdown = open_multiselect
    view = dropdown.dropdown_menu.dropdown_list
    option = _visible_menu_item(dropdown).label_text
    dropdown.add_selected_option(option)
    _advance_frames()

    def assert_visible_checks():
        for row in view.layout_manager.children:
            expected = 'check' if row.label_text in dropdown.selected_options else ''
            assert row.trailing_widget.icon == expected

    assert_visible_checks()
    view.scroll_y = 0
    _advance_frames()
    assert_visible_checks()
    view.scroll_y = 0.5
    _advance_frames()
    assert_visible_checks()
    dropdown._remove_selected_option(option)
    _advance_frames()
    assert_visible_checks()


def test_multiselect_check_restores_custom_icon_when_deselected(open_multiselect):
    dropdown = open_multiselect
    view = dropdown.dropdown_menu.dropdown_list
    view.items = [{'label_text': 'Custom', 'normal_trailing_icon': 'star'}]
    _advance_frames()
    dropdown.add_selected_option('Custom')
    _advance_frames()
    row = view.layout_manager.children[0]
    assert row.trailing_widget.icon == 'check'

    dropdown._remove_selected_option('Custom')
    _advance_frames()
    assert row.trailing_widget.icon == 'star'


def test_plain_selection_after_ctrl_uses_pressed_option_not_recycled_row(
        open_multiselect):
    dropdown = open_multiselect
    view = dropdown.dropdown_menu.dropdown_list
    view.modifiers = ['ctrl']
    item = _visible_menu_item(dropdown)
    first_option = item.label_text
    touch = UnitTestTouch(*item.to_window(*item.center))
    touch.touch_down()
    touch.touch_up()
    _advance_frames()
    assert set(dropdown.selected_options) == {'0', first_option}

    item = next(
        row for row in view.layout_manager.children
        if row.label_text == str(int(first_option) + 1))
    option = item.label_text
    item.ripple_enabled = True
    view.modifiers = []
    touch = UnitTestTouch(*item.to_window(*item.center))
    touch.touch_down()
    _advance_frames()
    assert item.last_touch is touch
    touch.touch_up()
    new_index = (item.rv_index + 5) % len(view.data)
    item.refresh_view_attrs(view, new_index, view.data[new_index])
    assert item.label_text != option
    _advance_frames(80)

    assert set(dropdown.selected_options) == {'0', first_option, option}
    assert not dropdown.dropdown_menu.is_open


def test_datepicker_clear_removes_text_and_selected_dates() -> None:
    field = MorphDockedDatePickerFieldOutlined()
    field.calendar_view.selected_dates = [date(2026, 12, 9)]
    assert field.text == '09.12.2026'

    field.clear()

    assert field.text == ''
    assert field.calendar_view.selected_dates == []


def test_datepicker_single_or_range_selection_resets_after_range() -> None:
    field = MorphDockedDatePickerFieldOutlined(kind='single-or-range')
    calendar = field.calendar_view
    assert field.validator == 'date_or_daterange'

    calendar._on_day_button_active(
        SimpleNamespace(date_value=date(2026, 12, 9)), True)
    assert calendar.selected_dates == [date(2026, 12, 9)]
    assert field.text == '09.12.2026'
    assert field.validate(field.text)

    calendar._on_day_button_active(
        SimpleNamespace(date_value=date(2026, 12, 12)), True)
    assert calendar.selected_dates == [
        date(2026, 12, 9), date(2026, 12, 12)]
    assert field.text == '09.12.2026 - 12.12.2026'
    assert field.validate(field.text)

    calendar._on_day_button_active(
        SimpleNamespace(date_value=date(2026, 12, 15)), True)
    assert calendar.selected_dates == [date(2026, 12, 15)]
    assert field.text == '15.12.2026'
