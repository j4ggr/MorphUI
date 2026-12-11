"""
Dropdown menu and filter field widgets for MorphUI.

Dropdowns present a selectable list of options anchored below a trigger
widget. Filter field variants combine a text input with the dropdown for
in-place searchable selection.

Classes
-------
MorphDropdownList
    Scrollable list of selectable options.
MorphDropdownMenu
    Animated dropdown menu that opens below a trigger widget.
MorphDropdownFilterField
    Text field with attached dropdown for filtered selection (filled).
MorphDropdownFilterFieldOutlined
    Outlined variant of the filter field.
MorphDropdownFilterFieldRounded
    Rounded variant of the filter field.
MorphDropdownFilterFieldFilled
    Explicit filled variant of the filter field.
"""
from typing import Any
from typing import Literal

from textwrap import dedent

from kivy.lang import Builder
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.input.motionevent import MotionEvent
from kivy.uix.behaviors import FocusBehavior
from kivy.properties import ListProperty
from kivy.properties import DictProperty
from kivy.properties import AliasProperty
from kivy.properties import StringProperty
from kivy.properties import ObjectProperty

from morphui.uix.list import BaseListView
from morphui.uix.list import MorphListLayout
from morphui.uix.list import MorphListItemFlat
from morphui.uix.chip import MorphInputChip
from morphui.uix.button import MorphTextIconButton
from morphui.uix.boxlayout import MorphElevationBoxLayout
from morphui.uix.behaviors import MorphMenuMotionBehavior
from morphui.uix.behaviors import MorphSizeBoundsBehavior
from morphui.uix.behaviors import MorphRoundSidesBehavior
from morphui.uix.behaviors import MorphToggleButtonBehavior

from morphui.uix.stacklayout import MorphStackLayout

from morphui.uix.textfield import NO_ERROR
from morphui.uix.textfield import MorphTextField
from morphui.uix.textfield import MorphTextFieldFilled
from morphui.uix.textfield import MorphTextFieldRounded
from morphui.uix.textfield import MorphTextFieldOutlined


__all__ = [
    'MorphDropdownList',
    'MorphDropdownMenu',
    'MorphDropdownFilterField',
    'MorphDropdownFilterFieldOutlined',
    'MorphDropdownFilterFieldRounded',
    'MorphDropdownFilterFieldFilled',
    'MorphDropdownSelect',
    'MorphDropdownMultiselect',
    'MorphDropdownMultiselectOutlined',
    'MorphDropdownMultiselectRounded',
    'MorphDropdownMultiselectFilled',
    ]


class MorphDropdownList(
        BaseListView):
    """A dropdown list widget that combines list view with menu motion.
    
    This widget extends :class:`~morphui.uix.list.BaseListView` with
    dropdown menu capabilities, including open/dismiss animations and
    elevation effects. It's designed to work seamlessly with 
    :class:`~morphui.uix.dropdown.MorphDropdownFilterField`.
    """
    
    Builder.load_string(dedent(f'''
        <MorphDropdownList>:
            viewclass: '{MorphListItemFlat.__name__}'
            {MorphListLayout.__name__}:
        '''))

    default_data: dict[str, Any] = DictProperty(
        MorphListItemFlat.default_config.copy() | {
        'normal_leading_icon': '',
        'normal_trailing_icon': '',
        'label_text': '',
        })
    
    def _clear_focus(self) -> None:
        """Clear focus from all child items in the list.
        
        This method sets the `focus` property of all child items to
        `False`."""
        for child in self.layout_manager.children:
            child.focus = False

    def _clear_hover(self) -> None:
        """Clear hover state from all child items in the list.
        
        This method sets the `hovered` property of all child items to
        `False`."""
        for child in self.layout_manager.children:
            child.hovered = False

    def set_focus_by_text(self, text: str) -> None:
        """Set focus to the child item with the specified label text.

        Parameters
        ----------
        text : str
            The label text of the item to focus.
        """
        for child in self.layout_manager.children:
            if child.label_text == text:
                self._clear_focus()
                child.focus = True
                return
    
    def set_neighbor_focus(
            self,
            current_focus_child: Any,
            direction: Literal['up', 'down']
            ) -> None:
        """Set focus to the neighboring child item in the specified
        direction.

        Parameters
        ----------
        current_focus_child : Any
            The currently focused child item.
        direction : Literal['up', 'down']
            The direction to move focus, either 'up' or 'down'.
        """
        children = self.layout_manager.children
        n_children = len(children)
        if n_children == 0:
            return
        
        n_children_after = 0
        delta_y = float('inf')
        ref_y = current_focus_child.y
        new_child = current_focus_child
        for child in children:
            _dy = child.y - ref_y if direction == 'up' else ref_y - child.y
            if _dy <= 0 or _dy >= delta_y:
                continue
            
            n_children_after += 1
            delta_y = _dy
            new_child = child

        self._clear_focus()
        new_child.focus = True
        if n_children_after <= 2:
            self.scroll_by_item(direction, 2 - n_children_after)

    def scroll_by_item(
            self,
            direction: Literal['up', 'down'],
            n_items: int
            ) -> None:
        """Scroll the list by the specified number of items in the given
        direction.

        Parameters
        ----------
        direction : Literal['up', 'down']
            The direction to scroll, either 'up' or 'down'.
        n_items : int
            The number of items to scroll by.
        """
        total_items = len(self.data)
        if total_items == 0:
            return
        
        delta = n_items / total_items
        if direction == 'up':
            self.scroll_y = min(1, self.scroll_y + delta)
        elif direction == 'down':
            self.scroll_y = max(0, self.scroll_y - delta)
    
    def on_arrow_down_press(self) -> None:
        """Handle the arrow down key press event.

        This method is called when the arrow down key is pressed.
        It moves the focus to the next item in the list.
        """
        children = self.layout_manager.children
        n_children = len(children)
        total_items = len(self.data)
        if n_children == 0:
            return
        
        focused_child = next((c for c in children if c.focus), None)
        if focused_child is None or n_children == 1 or total_items == 1:
            children[-1].focus = True
            return
        
        self.set_neighbor_focus(focused_child, 'down')

    def on_arrow_up_press(self) -> None:
        """Handle the arrow up key press event.

        This method is called when the arrow up key is pressed.
        It moves the focus to the previous item in the list.
        """
        children = self.layout_manager.children
        n_children = len(children)
        total_items = len(self.data)
        if n_children == 0:
            return
        
        focused_child = next((c for c in children if c.focus), None)
        if focused_child is None or n_children == 1 or total_items == 1:
            children[0].focus = True
            return
        
        self.set_neighbor_focus(focused_child, 'up')
    
    def on_enter_press(self) -> None:
        """Handle the enter key press event.

        This method is called when the enter key is pressed.
        It triggers the release action on the currently focused item.
        """
        children = self.layout_manager.children
        if not children:
            return
        
        if not self.parent.is_open:
            return
        
        for child in children[::-1]:
            if child.focus:
                child.trigger_action()
                return


class MorphDropdownMenu(
        MorphMenuMotionBehavior,
        MorphSizeBoundsBehavior,
        MorphElevationBoxLayout,):
    """A base dropdown menu class with color theme, surface layer,
    elevation, and menu motion behaviors.
    """

    dropdown_list: MorphDropdownList = ObjectProperty(None)
    """The dropdown list associated with this menu.

    This property holds a reference to the :class:`MorphDropdownList`
    instance that is linked to this filter field.

    :attr:`dropdown` is a :class:`~kivy.properties.ObjectProperty` and
    defaults to `None`.
    """
    
    items: list[dict[str, Any]] = AliasProperty(
        lambda self: self.dropdown_list._get_items(),
        lambda self, items: self.dropdown_list._set_items(items),)
    """The list of items in the dropdown menu.

    This property provides access to the items displayed in the
    dropdown list. It allows getting and setting the list of items.

    :attr:`items` is a :class:`~kivy.properties.AliasProperty`.
    """
    
    item_release_callback: Any = AliasProperty(
        lambda self: self.dropdown_list.item_release_callback,
        lambda self, callback: setattr(
            self.dropdown_list, 'item_release_callback', callback),)
    """Callback function for item release events.

    This property allows getting and setting the callback function that
    is called when an item in the dropdown list is released.

    :attr:`items_release_callback` is a
    :class:`~kivy.properties.AliasProperty`.
    """

    layout_manager: MorphListLayout = ObjectProperty(None)
    """The layout manager for the dropdown list.

    This property holds a reference to the layout manager used by the
    dropdown list to arrange its items. It is set during initialization.

    :attr:`layout_manager` is a :class:`~kivy.properties.ObjectProperty`
    and defaults to `None`.
    """
    
    default_config: dict[str, Any] = dict(
            theme_style='surface_container_highest',
            size_lower_bound=(150, 100),
            size_hint=(None, None),
            radius=[0, 0, dp(8), dp(8)],
            padding=dp(8),
            elevation=2,
            same_width_as_caller=True,)
    """Default configuration for the MorphDropdownMenu."""
    
    def __init__(self, **kwargs) -> None:
        self.dropdown_list = MorphDropdownList()
        super().__init__(**kwargs)
        self.layout_manager = self.dropdown_list.layout_manager
        self.add_widget(self.dropdown_list)

    def _update_caller_bindings(self, *args) -> None:
        """Update bindings to the caller button's position and size.

        This method binds to the caller button's `pos` and `size`
        properties to adjust the tooltip position whenever the caller
        changes. If there is no caller set, it does nothing.
        """
        if self.caller is None:
            return
        
        super()._update_caller_bindings()
    
    def on_pre_open(self, *args) -> None:
        """Handle actions before the dropdown menu opens.

        This method is called just before the dropdown menu is opened.
        It sets the focus in the dropdown list based on the caller's
        current text value.
        """
        text = getattr(self.caller, 'text', '')
        if text in self.dropdown_list.available_texts:
            self.dropdown_list.set_focus_by_text(text)
        self.dropdown_list.refresh_from_data()

    def on_dismiss(self, *args) -> None:
        """Handle actions after the dropdown menu is dismissed.

        This method is called just after the dropdown menu is
        dismissed. It clears the focus and hover states from all items
        in the dropdown list.
        """
        self.dropdown_list._clear_focus()
        self.dropdown_list._clear_hover()
    
    def on_is_open(self, instance: Any, value: bool) -> None:
        """Handle changes to the `is_open` property.

        This method is called whenever the `is_open` property changes.
        It updates the `key_press_enabled` property of the dropdown list
        to match the new state of `is_open`.

        Parameters
        ----------
        instance : Any
            The instance of the dropdown menu where the change occurred.
        value : bool
            The new value of the `is_open` property.
        """
        self.dropdown_list.key_press_enabled = value


class MorphDropdownSelect(
        MorphToggleButtonBehavior,
        MorphTextIconButton):
    """This is a simple dropdown select button that can be used to 
    trigger a dropdown menu.

    This button displays an icon that changes depending on whether
    the dropdown menu is open or closed. It is designed to work with
    :class:`~morphui.uix.dropdown.MorphDropdownMenu`.

    Examples
    --------
    Basic usage with a simple list of items:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownSelect

    class MyApp(MorphApp):
    
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            layout = MorphFloatLayout(
                MorphDropdownSelect(
                    identity='dropdown_button',
                    items=[
                        {'label_text': f'Item {i}'} for i in range(10)],
                    pos_hint={'center_x': 0.5, 'center_y': 0.9},))
            self.dropdown_button = layout.identities.dropdown_button
            return layout

    if __name__ == '__main__':
        MyApp().run()
    ```
    """

    normal_icon: str = StringProperty('chevron-down')
    """Icon for the normal (closed) state of the dropdown filter field.

    This property holds the icon name used when the dropdown is in its
    normal (closed) state.

    :attr:`normal_icon` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'chevron-down'`.
    """

    active_icon: str | None  = StringProperty('chevron-up')
    """Icon for the focused (open) state of the dropdown filter field.

    This property holds the icon name used when the dropdown is in its
    focused (open) state.
    
    :attr:`active_icon` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'chevron-up'`.
    """

    dropdown_menu: MorphDropdownMenu = ObjectProperty(None)
    """The dropdown menu associated with this filter field.

    This property holds a reference to the :class:`MorphDropdownMenu`
    instance that is linked to this filter field.

    :attr:`dropdown_menu` is a :class:`~kivy.properties.ObjectProperty` and
    defaults to `None`.
    """

    default_config = (
        MorphTextIconButton.default_config.copy() | dict(
        auto_size=(False, True),
        size_hint_x=None,
        width=dp(150),))
    
    __events__ = (
        'on_item_release',)

    def __init__(self, kw_dropdown: dict[str, Any] = {}, **kwargs) -> None:
        kw_dropdown = dict(
            caller=self,
            items=kwargs.pop('items', []),
            item_release_callback=kwargs.pop(
                'item_release_callback',
                lambda item, index: self.dispatch('on_item_release', item, index))
                ) | kw_dropdown
        self.dropdown_menu = MorphDropdownMenu(**kw_dropdown)
        super().__init__(**kwargs)
        self.label_widget.auto_width = False
        self.dropdown_menu.bind(is_open=self.setter('active'))
    
    def on_release(self) -> None:
        """Toggle the dropdown menu when the button is released."""
        self.dropdown_menu.toggle()

    def clear(self) -> None:
        """Clear the selected dropdown label."""
        self.label_widget.text = ''
        self._label_text = ''

    def on_item_release(
            self,
            item: Any,
            index: int) -> None:
        """Event handler for item release events.

        This method is called when an item in the dropdown list is
        released. It can be overridden to provide custom behavior when
        an item is selected.

        Parameters
        ----------
        item : Any
            The item that was released.
        index : int
            The index of the released item in the dropdown list.
        
        Notes
        -----
        This method is not called if an `item_release_callback` is 
        provided during initialization.
        """
        self.label_text = getattr(
            item, 'label_text', getattr(item, 'text', str(item)))
        self.trigger_action()


class MorphDropdownFilterField(MorphTextField):
    """A text field used for filtering items in a dropdown list.

    Inherits from :class:`~morphui.uix.textfield.MorphTextField` and
    is designed to be used within dropdown lists to provide
    filtering capabilities.

    Examples
    --------
    Basic usage with a simple list of items:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownFilterField

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            icon_items = [
                {
                    'label_text': icon_name,
                    'leading_icon': icon_name,}
                for icon_name in sorted(self.typography.icon_map.keys())]
            layout = MorphFloatLayout(
                MorphDropdownFilterField(
                    identity='icon_picker',
                    items=icon_items,
                    item_release_callback=self.icon_selected_callback,
                    heading_text='Search icons...',
                    leading_icon='magnify',
                    pos_hint={'center_x': 0.5, 'center_y': 0.9},
                    size_hint=(0.8, None),))
            self.icon_picker = layout.identities.icon_picker
            return layout

        def icon_selected_callback(self, item, index):
            self.icon_picker.text = item.label_text
            self.icon_picker.leading_icon = item.label_text

    if __name__ == '__main__':
        MyApp().run()
    ```

    Advanced example - Icon picker with all available icons:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownFilterField

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            icon_items = [
                {
                    'label_text': icon_name,
                    'leading_icon': icon_name,}
                for icon_name in sorted(self.typography.icon_map.keys())]
            layout = MorphFloatLayout(
                MorphDropdownFilterField(
                    identity='icon_picker',
                    items=icon_items,
                    item_release_callback=self.icon_selected_callback,
                    heading_text='Search icons...',
                    trailing_icon='magnify',
                    pos_hint={'center_x': 0.5, 'center_y': 0.9},
                    size_hint=(0.8, None),))
            self.icon_picker = layout.identities.icon_picker
            return layout

        def icon_selected_callback(self, item, index):
            self.icon_picker.text = item.label_text
            self.icon_picker.leading_icon = item.label_text
            self.icon_picker.dropdown.dismiss()

    if __name__ == '__main__':
        MyApp().run()
    ```
    """

    normal_trailing_icon: str = StringProperty('chevron-down')
    """Icon for the normal (closed) state of the dropdown filter field.

    This property holds the icon name used when the dropdown is in its
    normal (closed) state.

    :attr:`normal_trailing_icon` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'chevron-down'`.
    """

    focus_trailing_icon: str = StringProperty('chevron-up')
    """Icon for the focused (open) state of the dropdown filter field.

    This property holds the icon name used when the dropdown is in its
    focused (open) state.

    :attr:`focus_trailing_icon` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'chevron-up'`.
    """

    dropdown_menu: MorphDropdownMenu = ObjectProperty(None)
    """The dropdown menu associated with this filter field.

    This property holds a reference to the :class:`MorphDropdownMenu`
    instance that is linked to this filter field.

    :attr:`dropdown_menu` is a :class:`~kivy.properties.ObjectProperty` and
    defaults to `None`.
    """

    default_config: dict[str, Any] = (
        MorphTextField.default_config.copy() | dict())
    """Default configuration for the MorphDropdownFilterField."""

    __events__ = (
        'on_item_release',)

    def __init__(self, kw_dropdown: dict[str, Any] = {}, **kwargs) -> None:
        kw_dropdown = dict(
            caller=self,
            items=kwargs.pop('items', []),
            item_release_callback=kwargs.pop(
                'item_release_callback',
                lambda item, index: self.dispatch('on_item_release', item, index))
                ) | kw_dropdown
        self.dropdown_menu = MorphDropdownMenu(**kw_dropdown)
        kwargs['trailing_icon'] = kwargs.get(
            'trailing_icon', self.normal_trailing_icon)
        super().__init__(**kwargs)
        self.bind(
            text=self._on_text_changed,
            focus=self._on_focus_changed,
            width=self.dropdown_menu.setter('width'),
            normal_trailing_icon=self.trailing_widget.setter('normal_icon'),
            focus_trailing_icon=self.trailing_widget.setter('focus_icon'),)
        self.trailing_widget.normal_icon = self.normal_trailing_icon
        self.trailing_widget.focus_icon = self.focus_trailing_icon
        self.trailing_widget.bind(
            on_release=self._on_trailing_release)
        self._on_text_changed(self, self.text)
        self._on_focus_changed(self, self.focus)
        
    def _on_text_changed(
            self,
            instance: 'MorphDropdownFilterField',
            text: str) -> None:
        """Handle changes to the text property.

        This method is called whenever the text in the filter field
        changes. It updates the associated dropdown list's filter value
        accordingly.

        Parameters
        ----------
        instance : MorphDropdownFilterField
            The instance of the filter field where the change occurred.
        text : str
            The new text value of the filter field.
        """
        items = self.dropdown_menu.dropdown_list._source_items
        full_texts = [item['label_text'] for item in items]
        filter_value = '' if text in full_texts else text.strip()
        self.dropdown_menu.dropdown_list.filter_value = filter_value
    
    def _on_focus_changed(
            self,
            instance: 'MorphDropdownFilterField',
            focus: bool
            ) -> None:
        """Handle changes to the focus property.

        This method is called whenever the focus state of the filter
        field changes. It opens or closes the associated dropdown list
        based on the focus state.
-
        Parameters
        ----------
        instance : MorphDropdownFilterField
            The instance of the filter field where the change occurred.
        focus : bool
            The new focus state of the filter field.
        """
        self.trailing_widget.focus = focus
        if focus:
            self.dropdown_menu.open()
        else:
            self.dropdown_menu.dismiss()
    
    def _on_trailing_release(self, *args) -> None:
        """Handle the release event of the trailing widget.

        This method is called when the trailing widget (typically an
        icon button) is released. If the dropdown is not open, it sets
        focus to the filter field, thereby opening the dropdown.
        Otherwise, it does nothing.
        """
        if not self.dropdown_menu.is_open:
            self.focus = True

    def on_item_release(
            self,
            item: Any,
            index: int) -> None:
        """Event handler for item release events.

        This method is called when an item in the dropdown list is
        released. It can be overridden to provide custom behavior when
        an item is selected.

        Parameters
        ----------
        item : Any
            The item that was released.
        index : int
            The index of the released item in the dropdown list.
        
        Notes
        -----
        This method is not called if an `item_release_callback` is 
        provided during initialization.
        """
        pass


class MorphDropdownFilterFieldOutlined(
    MorphDropdownFilterField):
    """An outlined text field used for filtering items in a dropdown 
    menu.

    Uses same default configuration as
    :class:`~morphui.uix.textfield.MorphTextFieldOutlined`
    """

    default_config: dict[str, Any] = (
        MorphTextFieldOutlined.default_config.copy() | dict())
    """Default configuration for the
    :class:`MorphDropdownFilterFieldOutlined`."""


class MorphDropdownFilterFieldRounded(
        MorphRoundSidesBehavior,
        MorphDropdownFilterField):
    """A rounded text field used for filtering items in a dropdown 
    menu.

    Uses same default configuration as
    :class:`~morphui.uix.textfield.MorphTextFieldRounded`
    """

    default_config: dict[str, Any] = (
        MorphTextFieldRounded.default_config.copy() | dict())
    """Default configuration for the
    :class:`MorphDropdownFilterFieldRounded`."""


class MorphDropdownFilterFieldFilled(
    MorphDropdownFilterField):
    """A filled text field used for filtering items in a dropdown 
    menu.

    Uses same default configuration as
    :class:`~morphui.uix.textfield.MorphTextFieldFilled`
    """

    default_config: dict[str, Any] = (
        MorphTextFieldFilled.default_config.copy() | dict())
    """Default configuration for the
    :class:`MorphDropdownFilterFieldFilled`."""


class MorphDropdownMultiselect(
        MorphDropdownFilterField):
    """Morph Dropdown Multiselect component.

    A multiselect dropdown allows users to select multiple items from a
    dropdown list. Selected items are displayed as chips within the
    dropdown field.
    A click selects an option and closes the menu. Ctrl-click toggles an
    individual option immediately while keeping the menu open.
    
    This component combines various behaviors to provide a rich user
    experience, including theming, typography, and interaction layers. 
    It is designed to be used in conjunction with a dropdown menu that
    provides the list of selectable items.
    
    Examples
    --------
    Basic usage with a simple list of items:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownMultiselect

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            return MorphFloatLayout(
                MorphDropdownMultiselect(
                    identity='my_widget',
                    heading_text='Select Items',
                    items=[
                        {'label_text': i} 
                        for i in ['Item 1', 'Item 2', 'Item 3']],
                    required=True,
                    pos_hint={'center_x': 0.5, 'center_y': 0.5},),
                theme_color_bindings=dict(
                    normal_surface_color='background_color'),)

    if __name__ == '__main__':
        MyApp().run()
    ```

    Different kinds of the dropdown multiselect:
    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownMultiselectOutlined
    from morphui.uix.dropdown import MorphDropdownMultiselectRounded
    from morphui.uix.dropdown import MorphDropdownMultiselectFilled

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            items = [
                {'label_text': f'Item {i}'}
                for i in range(1, 6)]

            return MorphFloatLayout(
                MorphDropdownMultiselectOutlined(
                    heading_text='Outlined Multiselect',
                    leading_icon='database-check',
                    identity='outlined',
                    items=items,
                    pos_hint={'center_x': 0.5, 'center_y': 0.9},
                    size_hint=(0.8, None),),
                MorphDropdownMultiselectRounded(
                    heading_text='Rounded Multiselect',
                    leading_icon='email-check',
                    identity='rounded',
                    items=items,
                    pos_hint={'center_x': 0.5, 'center_y': 0.7},
                    size_hint=(0.8, None),),
                MorphDropdownMultiselectFilled(
                    heading_text='Filled Multiselect',
                    leading_icon='filter-check',
                    identity='filled',
                    items=items,
                    pos_hint={'center_x': 0.5, 'center_y': 0.5},
                    size_hint=(0.8, None),),
                theme_color_bindings=dict(
                    normal_surface_color='background_color'),)
    
    if __name__ == '__main__':
        MyApp().run()
    """

    normal_trailing_icon: str = StringProperty('check-all')
    """Icon for the normal state of the dropdown filter field.

    This property holds the icon name used when the dropdown is in it's
    normal state, typically indicating that no options are selected.

    :attr:`normal_trailing_icon` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'check-all'`.
    """

    active_trailing_icon: str = StringProperty('close')
    """Icon for the active state of the dropdown filter field.

    This property holds the icon name used when the dropdown is in its
    active state, typically indicating that some options are selected.

    :attr:`active_trailing_icon` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'close-circle-multiple-outline'`.
    """

    active: bool = AliasProperty(
        lambda self: bool(self.selected_options) and not bool(self.text),
        None,
        bind=['selected_options', 'text'],)
    """Whether the dropdown filter field is active (read-only).

    This property indicates whether the dropdown filter field is active,
    which is determined by whether there are any selected options. It is
    read-only and cannot be set directly.

    :attr:`active` is a :class:`~kivy.properties.AliasProperty` and
    is bound to the `selected_options` property, updating automatically
    whenever the selected options change.
    """

    _chips: list[MorphInputChip] = ListProperty([])
    """Internal list of chips representing selected options.

    This property holds the list of 
    :class:`~morphui.uix.chip.MorphInputChip` instances that represent 
    the currently selected options in the multiselect dropdown.

    :attr:`_chips` is a :class:`~kivy.properties.ListProperty` and
    defaults to an empty list.
    """

    def _get_selected_options(self) -> list[str]:
        """Get the list of currently selected options in the multiselect 
        dropdown."""
        return [c.label_text for c in self._chips]

    selected_options: list[str] = AliasProperty(
        _get_selected_options,
        None,
        bind=['_chips'])
    """List of currently selected options in the multiselect dropdown.

    This property holds the list of options that are currently selected 
    in the multiselect dropdown. It can be used to get or set the selected
    options programmatically.

    :attr:`selected_options` is a :class:`~kivy.properties.AliasProperty` 
    and defaults to an empty list.
    """

    engaged: bool = AliasProperty(
        lambda self: self.focus or bool(self.selected_options),
        None,
        bind=['focus', 'selected_options'],
        cache=True)
    """Indicates whether the dropdown filter field is engaged.

    This property returns True if the dropdown filter field is either
    focused or has any selected options. It is read-only and cannot be
    set directly.

    :attr:`engaged` is a :class:`~kivy.properties.AliasProperty` and
    is bound to the `focus` and `selected_options` properties.
    """

    _options_container: MorphStackLayout = ObjectProperty(None)
    """Internal container for selected option chips.

    This property holds a reference to the internal stack layout that
    contains the chips representing the selected options in the
    multiselect dropdown.

    :attr:`_options_container` is a 
    :class:`~kivy.properties.ObjectProperty` and defaults to `None`.
    """

    @property
    def input_widget(self) -> MorphStackLayout:
        """The internal text input widget (read-only).

        This property provides access to the internal 
        :class:`MorphStackLayout` widget that is used for handling user 
        input. It allows external code to interact with the stack layout
        widget directly if needed. Internal it is used to bind 
        properties for bidirectional updates and to set properties like 
        padding and maximum height.

        Returns
        -------
        MorphStackLayout
            The internal stack layout widget.
        """
        return self._options_container

    default_config: dict[str, Any] = (
        MorphDropdownFilterField.default_config.copy() | dict(
        focus_trailing_icon='',
        ))

    __events__ = (
        'on_selection_change',
        'on_enter_press',)

    def __init__(self, **kwargs) -> None:
        if '_options_container' not in kwargs:
            kwargs['_options_container'] = MorphStackLayout(
                theme_style='transparent',
                orientation='lr-tb',
                spacing=dp(4),
                auto_size=(False, True),
                size_hint=(None, None),)
        super().__init__(**kwargs)
        self._text_input.padding = MorphInputChip.default_config['padding']
        self._options_container.add_widget(self._text_input)
        self._options_container.bind(
            children=self.on_options_container_children,
            size=self._adjust_text_input_width,)
        self._text_input.bind(
            on_text_validate=self.on_enter_press,)
        self.dropdown_menu.bind(on_touch_down=self._on_dropdown_touch_down)
        self._option_trailing_icons: dict[str, dict[str, str | None]] = {}
        self._update_chips()
        self._adjust_text_input_width()

    def _on_dropdown_touch_down(
            self, menu: MorphDropdownMenu, touch: MotionEvent) -> None:
        """Preserve focus for modified menu clicks before mouse-up."""
        if not menu.collide_point(*touch.pos) or touch.is_mouse_scrolling:
            return

        modifiers = tuple(menu.dropdown_list.modifiers)
        touch.ud[self] = modifiers
        for row in menu.layout_manager.children:
            if row.collide_point(*row.to_widget(*touch.pos)):
                # The row may be recycled before its delayed release.
                touch.ud[self, 'option'] = row.label_text
                break
        if 'ctrl' in modifiers:
            # Item release is delayed until after Kivy's focus cleanup.
            if touch not in FocusBehavior.ignored_touch:
                FocusBehavior.ignored_touch.append(touch)

    def on_options_container_children(
            self, instance: MorphStackLayout, children: list[object]) -> None:
        """Handle changes to the children of the options container.
        
        This method is called whenever the children of the options 
        container change, such as when a new chip is added or an 
        existing chip is removed. It checks if the internal text input 
        is still a child of the options container before dispatching the
        :method:`on_selection_change` event, ensuring that the event is 
        only triggered when the text input is present.

        Notes
        -----
        The selected options are synchronized immediately.
        The event is dispatched using `Clock.schedule_once` to ensure 
        that it is executed in the next frame, allowing the UI to update
        before the event is handled. This is important to allow the 
        addition or removal of chips to be reflected in the UI before 
        any further processing occurs.
        """
        if self._text_input not in children:
            return

        self._update_chips()
        Clock.schedule_once(lambda dt: self.dispatch('on_selection_change'))

    def on_selection_change(self, *args) -> None:
        """Event handler for selection change events.

        This method is called whenever the selection of options changes,
        such as when a new option is added or an existing option is 
        removed. It can be overridden to provide custom behavior when the
        selection changes.
        """
        self._update_chips()
        self._update_selection_indicators()
        self._adjust_text_input_width()
        self._update_layout()

    def _update_chips(self, *args) -> None:
        """Update the internal list of chips based on the current 
        children of the options container.
        
        This method is called to refresh the internal list of chips 
        whenever the children of the options container change.
        """
        self._chips = sorted(
            (c for c in getattr(self._options_container, 'children', [])
            if isinstance(c, MorphInputChip)),
            key=lambda c: (c.top, -c.right))

    def _update_selection_indicators(self) -> None:
        """Show selected options with a trailing check icon."""
        list_view = self.dropdown_menu.dropdown_list
        selected_options = set(self.selected_options)
        icon_properties = (
            'normal_trailing_icon',
            'focus_trailing_icon',
            'active_trailing_icon',
            'disabled_trailing_icon',)

        for item in list_view._source_items:
            option = item['label_text']
            original_icons = self._option_trailing_icons.setdefault(
                option,
                {name: item.get(name, '') for name in icon_properties})
            icon = 'check' if option in selected_options else None
            for name in icon_properties:
                item[name] = (
                    icon if icon is not None else original_icons[name])

        list_view.refresh_from_data()
        
    def _adjust_text_input_width(self, *args) -> None:
        """Adjust the width of the internal text input based on the 
        available space in the options container.
        
        This method calculates the available width for the text input
        based on the width of the options container and the space taken
        by the chips. It then sets the width of the text input to fit
        within the remaining space."""
        if self._options_container is None:
            return
        
        self._text_input.width = self._text_input.minimum_width
        l_padding = self._options_container.padding[0]
        r_padding = self._options_container.padding[2]
        h_spacing = self._options_container.spacing[0]

        available_width = (
            self._options_container.width
            - (self._chips[0].right + h_spacing if self._chips else l_padding)
            - r_padding)
        if available_width < self._text_input.minimum_width:
            available_width = (
                self._options_container.width
                - l_padding
                - r_padding)
        self._text_input.width = available_width
    
    def _on_trailing_release(self, *args) -> None:
        """Handle the release event of the trailing widget.

        This method is called when the trailing widget (typically an
        icon button) is released."""
        if self.active:
            self.clear()
        else:
            self.select_all()

    def clear(self) -> None:
        """Clear the selected options and the text input."""
        super().clear()
        self._options_container.clear_widgets()
        self._options_container.add_widget(self._text_input)
        self._update_chips()
        self._update_selection_indicators()

    def select_all(self) -> None:
        """Select all available options in the dropdown."""
        for item in self.dropdown_menu.items:
            self.add_selected_option(item['label_text'])

    def on_enter_press(self, *args) -> None:
        """Handle the event when the user presses Enter in the text 
        input.

        This method is called when the user presses the Enter key while
        the text input is focused. It can be overridden to provide custom
        behavior when the user submits their input.

        Notes
        -----
        The entered text is stripped of newline characters before being
        added as a selected option. If the resulting text is empty, it
        will not be added. A simple \n character occurs when the user 
        selects a suggestion from the dropdown by pressing Enter.
        """
        entered_text = self._text_input.text.strip('\n') # TODO: This is a workaround for handling the newline character added when selecting a suggestion from the dropdown.
        if not entered_text:
            return
        
        self.add_selected_option(entered_text)

    def on_item_release(
            self,
            item: Any,
            index: int) -> None:
        """Event handler for item release events.

        This method is called when an item in the dropdown list is
        released. It can be overridden to provide custom behavior when
        an item is selected.

        Parameters
        ----------
        item : Any
            The item that was released.
        index : int
            The index of the released item in the dropdown list.
        """
        option = item.label_text
        modifiers = self.dropdown_menu.dropdown_list.modifiers
        touch = getattr(item, 'last_touch', None)
        if touch is not None:
            modifiers = touch.ud.get(self, modifiers)
            option = touch.ud.get((self, 'option'), option)

        if 'ctrl' in modifiers and option in self.selected_options:
            self._remove_selected_option(option)
        else:
            self.add_selected_option(option)
        if 'ctrl' not in modifiers:
            self.focus = False

    def _remove_selected_option(self, option: str) -> None:
        """Remove a selected option from the dropdown."""
        chip = next(
            (chip for chip in self._chips if chip.label_text == option),
            None)
        if chip is not None:
            self._options_container.remove_widget(chip)

    def add_selected_option(self, option: str) -> None:
        """Add an option to the list of selected options.

        This method adds a new option to the list of selected options in
        the multiselect dropdown. It creates a new chip for the option
        and adds it to the internal stack layout.

        Parameters
        ----------
        option : str
            The option to be added to the list of selected options.
        """
        self._text_input.text = ''
        if option in self.selected_options:
            return
        
        chip = MorphInputChip(label_text=option)
        self._text_input.width = self._text_input.minimum_width
        self._options_container.remove_widget(self._text_input)
        self._options_container.add_widget(chip)
        self._options_container.add_widget(self._text_input)

        items = self.dropdown_menu.items
        if option not in [i['label_text'] for i in items]:
            self.dropdown_menu.items = items + [{'label_text': option}]
    
    def validate(self, text: str) -> bool:
        """Validate the current text input.

        This method checks the current text input against the defined
        validation rules and updates the error state accordingly.

        Returns
        -------
        bool
            True if the input is valid, False otherwise.
        """
        error = False
        error_type = NO_ERROR
        if self.required and not self.selected_options:
            error = True
            error_type = 'required'
        
        self.error = error
        self.error_type = error_type
        return not error


class MorphDropdownMultiselectOutlined(
    MorphDropdownMultiselect):
    """An outlined version of the MorphDropdownMultiselect component.

    Uses same default configuration as
    :class:`~morphui.uix.textfield.MorphTextFieldOutlined`

    Examples
    --------
    Basic usage with a simple list of items:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownMultiselectOutlined

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            return MorphFloatLayout(
                MorphDropdownMultiselectOutlined(
                    identity='my_widget',
                    heading_text='Select Items',
                    items=[
                        {'label_text': i} 
                        for i in ['Item 1', 'Item 2', 'Item 3']],
                    required=True,
                    pos_hint={'center_x': 0.5, 'center_y': 0.5},),
                theme_color_bindings=dict(
                    normal_surface_color='background_color'),)
    
    if __name__ == '__main__':
        MyApp().run()
    """

    default_config: dict[str, Any] = (
        MorphDropdownMultiselect.default_config.copy()
        | MorphTextFieldOutlined.default_config.copy())
    """Default configuration for the
    :class:`MorphDropdownMultiselectOutlined`."""


class MorphDropdownMultiselectRounded(
        MorphRoundSidesBehavior,
        MorphDropdownMultiselect):
    """A rounded version of the MorphDropdownMultiselect component.

    Uses same default configuration as
    :class:`~morphui.uix.textfield.MorphTextFieldRounded`

    Examples
    --------
    Basic usage with a simple list of items:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownMultiselectRounded

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            return MorphFloatLayout(
                MorphDropdownMultiselectRounded(
                    identity='my_widget',
                    heading_text='Select Items',
                    items=[
                        {'label_text': i} 
                        for i in ['Item 1', 'Item 2', 'Item 3']],
                    required=True,
                    pos_hint={'center_x': 0.5, 'center_y': 0.5},),
                theme_color_bindings=dict(
                    normal_surface_color='background_color'),)
    
    if __name__ == '__main__':
        MyApp().run()
    """

    default_config: dict[str, Any] = (
        MorphDropdownMultiselect.default_config.copy()
        | MorphTextFieldRounded.default_config.copy())
    """Default configuration for the
    :class:`MorphDropdownMultiselectRounded`."""


class MorphDropdownMultiselectFilled(
    MorphDropdownMultiselect):
    """A filled version of the MorphDropdownMultiselect component.

    Uses same default configuration as
    :class:`~morphui.uix.textfield.MorphTextFieldFilled`

    Examples
    --------
    Basic usage with a simple list of items:

    ```python
    from morphui.app import MorphApp
    from morphui.uix.floatlayout import MorphFloatLayout
    from morphui.uix.dropdown import MorphDropdownMultiselectFilled

    class MyApp(MorphApp):
        def build(self) -> MorphFloatLayout:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'
            return MorphFloatLayout(
                MorphDropdownMultiselectFilled(
                    identity='my_widget',
                    heading_text='Select Items',
                    items=[
                        {'label_text': i} 
                        for i in ['Item 1', 'Item 2', 'Item 3']],
                    required=True,
                    pos_hint={'center_x': 0.5, 'center_y': 0.5},),
                theme_color_bindings=dict(
                    normal_surface_color='background_color'),)
    
    if __name__ == '__main__':
        MyApp().run()
    """

    default_config: dict[str, Any] = (
        MorphDropdownMultiselect.default_config.copy()
        | MorphTextFieldFilled.default_config.copy())
    """Default configuration for the
    :class:`MorphDropdownMultiselectFilled`."""
