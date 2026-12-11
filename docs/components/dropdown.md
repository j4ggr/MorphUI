# Dropdown

<!-- ![Dropdown demo](../../assets/gifs/dropdown.gif) -->

Dropdowns present a list of options that appear below a trigger element. Filter field variants combine a text field with a dropdown for searchable selection.

## Variants

| Class | Description |
|---|---|
| `MorphDropdownList` | Scrollable option list |
| `MorphDropdownMenu` | Full dropdown menu with animation |
| `MorphDropdownFilterField` | Text field + dropdown for filtered selection |
| `MorphDropdownFilterFieldOutlined` | Outlined variant |
| `MorphDropdownFilterFieldRounded` | Rounded variant |
| `MorphDropdownFilterFieldFilled` | Filled variant |
| `MorphDropdownMultiselect` | Filtered multiselect with selected options displayed as chips |
| `MorphDropdownMultiselectOutlined` | Outlined multiselect variant |
| `MorphDropdownMultiselectRounded` | Rounded multiselect variant |
| `MorphDropdownMultiselectFilled` | Filled multiselect variant |

## Usage

```python
from morphui.uix.dropdown import MorphDropdownFilterField

field = MorphDropdownFilterField(
    heading_text="Select category",
    items=[
        {'label_text': category}
        for category in ['Electronics', 'Clothing', 'Books', 'Food']],
)
```

## Multiselect

```python
from morphui.uix.dropdown import MorphDropdownMultiselectOutlined

field = MorphDropdownMultiselectOutlined(
    heading_text="Select categories",
    items=[
        {'label_text': category}
        for category in ['Electronics', 'Clothing', 'Books', 'Food']],
)
```

- Click an option to add it as a chip and close the menu.
- Hold **Ctrl** while clicking to toggle individual options without closing the menu or losing the scroll position.
- Selections update immediately. Selected options display a checkmark; deselecting restores any custom trailing icon.
- Shift-click behaves like an ordinary click; range selection is not supported.
- Remove a chip using its close icon, or call `clear()` to remove all chips and clear the filter.
- Read the current selection using `selected_options`. Use `add_selected_option("Books")` to add an option programmatically, or `select_all()` to select all options matching the current filter.

---

::: morphui.uix.dropdown
