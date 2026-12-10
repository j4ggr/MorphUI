from datetime import date

from morphui.uix.dropdown import MorphDropdownFilterFieldOutlined
from morphui.uix.dropdown import MorphDropdownMultiselectOutlined
from morphui.uix.dropdown import MorphDropdownSelect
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


def test_datepicker_clear_removes_text_and_selected_dates() -> None:
    field = MorphDockedDatePickerFieldOutlined()
    field.calendar_view.selected_dates = [date(2026, 12, 9)]
    assert field.text == '09.12.2026'

    field.clear()

    assert field.text == ''
    assert field.calendar_view.selected_dates == []
