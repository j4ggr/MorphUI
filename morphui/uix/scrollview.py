
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

from morphui.uix.behaviors import MorphDeclarativeBehavior

__all__ = [
    'MorphScrollView', ]


class MorphScrollView(
        MorphDeclarativeBehavior,
        ScrollView):
    """A ScrollView using MorphUI declarative behaviors.

    This class combines the functionality of Kivy's ScrollView with
    MorphUI's declarative behaviors to enhance its capabilities. It 
    allows for adding child widgets in a declarative manner while 
    maintaining the standard behavior and features of a ScrollView.

    Examples
    --------
    ```python
    from morphui.app import MorphApp
    from morphui.uix.label import MorphLabel
    from morphui.uix.boxlayout import MorphBoxLayout
    from morphui.uix.scrollview import MorphScrollView

    class MyApp(MorphApp):

        def build(self) -> MorphScrollView:
            self.theme_manager.theme_mode = 'Dark'
            self.theme_manager.seed_color = 'morphui_teal'

            return MorphScrollView(
                    MorphBoxLayout(
                        MorphLabel(text='Label 1', theme_style='primary'),
                        MorphLabel(text='Label 2', theme_style='secondary'),
                        MorphLabel(text='Label 3', theme_style='tertiary'),
                        size_hint=(1, None),
                        height=1000,
                        theme_style='surface',
                        orientation='vertical',
                        identity='scroll_content'),
                    identity='scroll_view',)

    MyApp().run()
    ```

    Notes
    -----
    The :class:`~kivy.uix.scrollview.ScrollView` accepts a single child 
    widget, which is typically a layout containing multiple widgets. And
    so does the :class:`~morphui.uix.scrollview.MorphScrollView`.

    The scroll view can be used to create scrollable content areas. It
    supports both vertical and horizontal scrolling, depending on the
    layout of its child widgets. The example above demonstrates a 
    vertical scroll view containing a box layout with several labels. 
    The scroll view will allow the user to scroll through the content if 
    it exceeds the visible area.
    """

    def __init__(self, *args, **kwargs) -> None:
        self._content_size_hints: dict[int, float | None] = {}
        super().__init__(*args, **kwargs)
        self.bind(
            children=self._sync_content_axis,
            width=self._sync_content_axis,
            do_scroll_x=self._sync_content_axis)
        self._sync_content_axis()

    def _sync_content_axis(self, *args) -> None:
        """Fit content to the viewport while horizontal scrolling is off."""
        children = tuple(self.children)
        current_ids = {id(child) for child in children}
        self._content_size_hints = {
            key: value for key, value in self._content_size_hints.items()
            if key in current_ids}

        for child in children:
            key = id(child)
            if self.do_scroll_x:
                original = self._content_size_hints.pop(key, None)
                if original is not None:
                    child.size_hint_x = original
                continue

            if key not in self._content_size_hints:
                self._content_size_hints[key] = child.size_hint_x
            self._fit_child_width(child)

    def _fit_child_width(self, child: Widget) -> None:
        """Persist the viewport width against later child size updates."""
        if self.do_scroll_x:
            return
        if child.size_hint_x is not None:
            child.size_hint_x = None
        if child.width != self.width:
            child.width = self.width

        child.unbind(
            width=self._on_child_width,
            size_hint_x=self._on_child_size_hint_x)
        child.bind(
            width=self._on_child_width,
            size_hint_x=self._on_child_size_hint_x)

    def _on_child_width(self, child: Widget, width: float) -> None:
        """Reassert viewport width after a child auto-size calculation."""
        if self.do_scroll_x or width == self.width:
            return
        child.width = self.width

    def _on_child_size_hint_x(
            self,
            child: Widget,
            size_hint_x: float | None) -> None:
        """Reassert viewport sizing if auto-sizing resets the child hint."""
        if self.do_scroll_x or size_hint_x is None:
            return
        key = id(child)
        if key not in self._content_size_hints:
            self._content_size_hints[key] = size_hint_x
        child.size_hint_x = None
        child.width = self.width

    def add_widget(
            self,
            widget: Widget,
            index: int = 0,
            canvas: str | None = None) -> None:
        """Add a child and immediately synchronize the viewport axis."""
        super().add_widget(widget, index=index, canvas=canvas)
        self._sync_content_axis()