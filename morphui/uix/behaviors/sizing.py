"""Comprehensive sizing behaviors for Kivy widgets.

This module provides all size-related functionality through three main behaviors:
- Size bounds/constraints (minimum and maximum size limits)
- Interactive resizing (drag to resize with mouse)
- Auto-sizing (content-driven automatic sizing)

The sizing behaviors support:
- Lower and upper bound size constraints
- Edge and corner resizing with visual feedback
- Automatic sizing based on content and children
- Cursor changes and hover effects for resize
- Aspect ratio preservation
- Event system for resize and auto-size operations
"""
from typing import Any

from kivy.clock import Clock
from kivy.event import EventDispatcher
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.properties import ListProperty
from kivy.properties import AliasProperty
from kivy.properties import StringProperty
from kivy.properties import BooleanProperty
from kivy.properties import NumericProperty
from kivy.properties import VariableListProperty
from kivy.core.window import Window
from kivy.input.motionevent import MotionEvent

from morphui.constants import NAME

from morphui.utils import clamp
from morphui.utils import FrozenGeometry

from .hover import MorphHoverEnhancedBehavior
from .layer import MorphOverlayLayerBehavior


__all__ = [
    'MorphSizeBoundsBehavior',
    'MorphAutoSizingBehavior', 
    'MorphResizeBehavior',
]


class MorphSizeBoundsBehavior(EventDispatcher):
    """A behavior that provides size constraint functionality.
    
    This behavior adds lower and upper bound properties for constraining
    widget dimensions. It automatically resolves these bounds considering
    the widget's inherent minimum and maximum dimensions, providing a
    clean interface for size constraint enforcement.
    
    Features
    --------
    - **Lower Bounds**: Minimum size constraints with fallback to inherent minimums
    - **Upper Bounds**: Maximum size constraints with infinity fallback
    - **Automatic Resolution**: Computed properties handle constraint logic
    - **Flexible Configuration**: Disable constraints with negative values
    
    Properties
    ----------
    - :attr:`size_lower_bound`: Minimum width and height constraints
    - :attr:`size_upper_bound`: Maximum width and height constraints
    - :attr:`_resolved_size_lower_bound`: Computed lower bounds (read-only)
    - :attr:`_resolved_size_upper_bound`: Computed upper bounds (read-only)
    
    Examples
    --------
    Basic size-constrained widget:
    
    ```python
    from kivy.uix.widget import Widget
    from morphui.uix.behaviors.sizing import MorphSizeBoundsBehavior
    
    class ConstrainedWidget(MorphSizeBoundsBehavior, Widget):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            # Set minimum size to 100x50, maximum size to 500x300
            self.size_lower_bound = [100, 50]
            self.size_upper_bound = [500, 300]
            
        def constrain_size(self, new_size):
            from morphui.utils import clamp
            width = clamp(new_size[0], 
                         self._resolved_size_lower_bound[0],
                         self._resolved_size_upper_bound[0])
            height = clamp(new_size[1],
                          self._resolved_size_lower_bound[1], 
                          self._resolved_size_upper_bound[1])
            return (width, height)
    ```
    
    Using with negative values to disable constraints:
    
    ```python
    # Only constrain width, not height
    widget.size_lower_bound = [100, -1]  # Min width 100, no min height
    widget.size_upper_bound = [500, -1]  # Max width 500, no max height
    ```
    """

    size_lower_bound = VariableListProperty([-1, -1], length=2)
    """Lower bound size constraints [width, height].
    
    Prevents the widget from being resized smaller than these dimensions.
    Useful for maintaining usability and preventing widgets from becoming
    too small to interact with. Use [0, 0] to disable minimum size
    constraints. If a negative value is specified for a dimension, the 
    widget's inherent minimum size will be used.
    
    :attr:`size_lower_bound` is a :class:`~kivy.properties.VariableListProperty`
    and defaults to [-1, -1].
    """

    def _resolve_size_lower_bound(self) -> tuple[float, float]:
        """Compute the effective lower bound size considering minimums.
        
        This method calculates the resolved lower bound size by
        combining :attr:`size_lower_bound` with the widget's inherent
        minimum dimensions (`minimum_width` and `minimum_height`). If a
        dimension in :attr:`size_lower_bound` is negative, the widget's
        corresponding minimum dimension is used instead.
        
        Returns
        -------
        Tuple[float, float]
            The resolved lower bound size (width, height)
        """
        w, h = self.size_lower_bound
        if w < 0:
            w = getattr(self, 'minimum_width', 0)
        if h < 0:
            h = getattr(self, 'minimum_height', 0)
        return (w, h)

    _resolved_size_lower_bound = AliasProperty(
        _resolve_size_lower_bound,
        bind=['size_lower_bound'],
        cache=True)
    """Resolved lower bound size considering widget's minimum dimensions
    (read-only).

    This property computes the effective minimum size by combining
    :attr:`size_lower_bound` with the widget's inherent minimum dimensions
    (`minimum_width` and `minimum_height`). It ensures that the widget
    cannot be resized below its functional limits if no explicit minimum
    size is set.

    :attr:`_resolved_size_lower_bound` is a
    :class:`~kivy.properties.AliasProperty` and is bound to
    :attr:`size_lower_bound`.
    """

    size_upper_bound = VariableListProperty([-1, -1], length=2)
    """Upper bound size constraints [width, height].
    
    Prevents the widget from being resized larger than these dimensions.
    Use [-1, -1] to disable maximum size constraints.
    
    :attr:`size_upper_bound` is a :class:`~kivy.properties.VariableListProperty`
    and defaults to [-1, -1].
    """

    def _resolve_size_upper_bound(self) -> tuple[float, float]:
        """Compute the effective upper bound size considering maximums.
        
        This method calculates the resolved upper bound size by
        combining :attr:`size_upper_bound` with the widget's inherent
        maximum dimensions (`maximum_width` and `maximum_height`). If a
        dimension in :attr:`size_upper_bound` is negative, infinity is
        used for that dimension, effectively disabling the constraint.
        
        Returns
        -------
        Tuple[float, float]
            The resolved upper bound size (width, height)
        """
        w, h = self.size_upper_bound
        if w < 0:
            w = getattr(self, 'maximum_width', float('inf'))
        if h < 0:
            h = getattr(self, 'maximum_height', float('inf'))

        lower_w, lower_h = self._resolved_size_lower_bound
        w = max(w, lower_w)
        h = max(h, lower_h)
        return (w, h)

    _resolved_size_upper_bound = AliasProperty(
        _resolve_size_upper_bound,
        bind=['size_upper_bound'],
        cache=True)
    """Resolved upper bound size considering widget's maximum dimensions
    (read-only).

    This property gets the effective maximum size by combining
    :attr:`size_upper_bound` with infinity for any dimension not 
    explicitly set. It ensures that there is no upper limit on resizing
    if no maximum size is defined.

    :attr:`_resolved_size_upper_bound` is a
    :class:`~kivy.properties.AliasProperty` and is bound to
    :attr:`size_upper_bound`.
    """

    def __init__(self, **kwargs) -> None:
        # Bind to minimum/maximum properties if they exist on the widget
        super().__init__(**kwargs)
        self.bind(
            size_lower_bound=self._update_constrained_size,
            size_upper_bound=self._update_constrained_size,
            size=self._update_constrained_size,)
        self._update_constrained_size()

    def _update_constrained_size(self, *args) -> None:
        """Enforce size constraints when size changes.

        This method clamps the widget's size to be within the resolved
        size bounds whenever the size property changes. It is bound to
        the `size` property to automatically enforce constraints.
        """
        self.size = self.constrain_size(self.size)
    
    def constrain_size(self, size: tuple[float, float]) -> tuple[float, float]:
        """Apply size bounds constraints to a given size.
        
        This convenience method applies both lower and upper bound constraints
        to a size tuple, returning the constrained dimensions.
        
        Parameters
        ----------
        size : Tuple[float, float]
            The size to constrain (width, height)
            
        Returns
        -------
        Tuple[float, float]
            The constrained size (width, height)
            
        Examples
        --------
        ```python
        # Constrain a proposed size
        new_size = (80, 600)  # Too small width, too large height
        constrained = self.constrain_size(new_size)
        # Returns (100, 300) if bounds are [100, 50] to [500, 300]
        ```
        """
        lower_w, lower_h = self._resolved_size_lower_bound
        upper_w, upper_h = self._resolved_size_upper_bound
        width = clamp(size[0], lower_w, upper_w)
        height = clamp(size[1], lower_h, upper_h)
        return (width, height)
    

class MorphAutoSizingBehavior(EventDispatcher):
    """Behavior for automatic widget sizing based on content.
    
    This behavior provides three boolean properties that enable automatic 
    sizing of widgets based on their content and children. It can 
    automatically adjust width, height, or both dimensions to fit the 
    minimum required size.
    
    Features
    --------
    - **Auto Width**: Automatically adjust width to fit content
    - **Auto Height**: Automatically adjust height to fit content  
    - **Combined Auto Size**: Automatically adjust both dimensions
    - **Text Integration**: Special handling for text-based widgets
    - **Content Adaptation**: Adapts to minimum/maximum size constraints
    
    Properties
    ----------
    - :attr:`auto_width`: Enable automatic width adjustment
    - :attr:`auto_height`: Enable automatic height adjustment
    - :attr:`auto_size`: Enable both width and height adjustment
    
    Examples
    --------
    Auto-sizing label:
    
    ```python
    from kivy.uix.label import Label
    from morphui.uix.behaviors.sizing import MorphAutoSizingBehavior
    
    class AutoLabel(MorphAutoSizingBehavior, Label):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.auto_size = True  # Adjust both width and height
    ```
    
    Auto-width button:
    
    ```python
    from kivy.uix.button import Button
    from morphui.uix.behaviors.sizing import MorphAutoSizingBehavior
    
    class AutoButton(MorphAutoSizingBehavior, Button):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.auto_width = True  # Only adjust width
    ```
    """

    auto_width: bool = BooleanProperty(False)
    """Automatically adjust widget width to minimum required size.
    
    When True, the widget's width will be automatically calculated and 
    set to the minimum size required to accommodate all its content and 
    children. This is useful for creating widgets that adapt their width 
    based on their packed content, such as buttons that resize based on 
    text length or containers that fit their child widgets.
    
    :attr:`auto_width` is a :class:`~kivy.properties.BooleanProperty` 
    and defaults to False.
    """

    auto_height: bool = BooleanProperty(False)
    """Automatically adjust widget height to minimum required size.
    
    When True, the widget's height will be automatically calculated and 
    set to the minimum size required to accommodate all its content and 
    children. This is useful for creating widgets that adapt their 
    height based on their packed content, such as labels that resize 
    based on text height or containers that fit their child widgets 
    vertically.
    
    :attr:`auto_height` is a :class:`~kivy.properties.BooleanProperty` 
    and defaults to False.
    """

    def _get_auto_size(self) -> tuple[bool, bool]:
        """Get combined auto size as a tuple or single bool.
        
        This method returns the combined auto size state. The return
        value is a tuple of two booleans representing
        (:attr:`auto_width`, :attr:`auto_height`). This method is used
        by the AliasProperty.
        """
        return (self.auto_width, self.auto_height)
    
    def _set_auto_size(self, value: bool | tuple[bool, bool]) -> None:
        """Set combined auto size from a tuple or single bool.
        
        This method sets both auto_width and auto_height based on the
        provided value. If a single boolean is given, both dimensions
        are set to that value. If a tuple is provided, the first element
        sets auto_width and the second sets auto_height. The method
        is internal and used by the AliasProperty.
        """
        value = (value, value) if isinstance(value, bool) else value
        assert len(value) == 2, "auto_size must be a bool or tuple of two bools"
        self.auto_width, self.auto_height = value

    auto_size: tuple[bool, bool] = AliasProperty(
        _get_auto_size,
        _set_auto_size,
        bind=('auto_width', 'auto_height'))
    """Automatically adjust both width and height to minimum required 
    size.
    
    When True, both the widget's width and height will be automatically 
    calculated and set to the minimum size required to accommodate all 
    its content and children. This is useful for creating widgets that 
    fully adapt their size based on their packed content.

    Note that setting :attr:`auto_size` to True will set both 
    :attr:`auto_width` and :attr:`auto_height` to True. Conversely,
    setting :attr:`auto_size` to False will set both :attr:`auto_width` 
    and :attr:`auto_height` to False. You can also set :attr:`auto_size`
    to a tuple of two booleans to independently control width and 
    height.

    :attr:`auto_size` is a :class:`~kivy.properties.AliasProperty` and 
    defaults to (False, False).
    """

    _original_size_hint: tuple[float | None, float | None] = (1.0, 1.0)
    """Internal storage for the original size_hint before auto sizing.
    This is used to restore the size_hint when auto sizing is disabled.
    """

    _original_size : tuple[float, float] = (0, 0)
    """Internal storage for the original size before auto sizing.
    This is used to restore the size when auto sizing is disabled.
    """

    _has_text_layout: bool | None = None
    """Internal flag to determine if the widget has both texture_size
    and text_size attributes (i.e. uses Kivy's text layout system).
    Initialized on demand to avoid unnecessary attribute checks.
    """

    _auto_sizing_active: bool = False
    """Re-entrancy guard. Prevents nested calls to :meth:`apply_auto_sizing`
    that would otherwise be triggered by intermediate property changes
    (e.g. setting text_size fires texture_size which fires minimum_width).
    """

    __events__ = (
        'on_auto_size_updated',)

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        
        self._original_size_hint = tuple(self.size_hint)
        self._original_size = tuple(self.size)

        if self.has_text_layout:
            self.bind(text=self._update_auto_sizing)
            self.fbind('width', self._update_auto_sizing)

        if hasattr(self, 'minimum_width') and hasattr(self, 'minimum_height'):
            self.fbind('minimum_width', self._update_auto_sizing)
            self.fbind('minimum_height', self._update_auto_sizing)
        elif self.has_text_layout:
            self.fbind('texture_size', self._update_auto_sizing)

        for prop in (
                'auto_width',
                'auto_height',
                'maximum_width',
                'maximum_height',
                'identities'):
            if hasattr(self, prop):
                self.fbind(prop, self._update_auto_sizing)
        Clock.schedule_once(lambda dt: self.refresh_auto_sizing(), 0)
    
    @property
    def has_text_layout(self) -> bool:
        """Check if the widget uses Kivy's text layout system.

        Returns True if the widget has both ``texture_size`` and
        ``text_size`` attributes, which is the case for text-based
        widgets like Label. Used to decide whether to measure and
        constrain text dimensions during auto sizing.
        """
        if self._has_text_layout is None:
            self._has_text_layout = (
                hasattr(self, 'texture_size')
                and hasattr(self, 'text_size'))
        return self._has_text_layout

    def _update_auto_sizing(self, *args) -> None:
        """Update auto sizing based on property changes.

        This method is called whenever the relevant size properties
        change, ensuring that the widget's size remains consistent with
        its content. The re-entrancy guard prevents recursive calls
        triggered by intermediate property changes inside
        :meth:`apply_auto_sizing`.
        """
        if self._auto_sizing_active:
            return
        self.apply_auto_sizing(self.auto_width, self.auto_height)

    def apply_auto_sizing(self, auto_width: bool, auto_height: bool) -> None:
        """Enforce auto sizing based on provided flags. This will
        not change the property values, but will apply the sizing
        adjustments as if the properties were set.

        This method is responsible for applying the appropriate sizing
        adjustments to the widget based on the provided flags. It stores
        the original size and size_hint before making any changes,
        allowing for restoration when auto sizing is disabled. It uses 
        :attr:`texture_size` if available, otherwise falls back to
        :attr:`minimum_width` and :attr:`minimum_height`.

        Parameters
        ----------
        auto_width : bool
            Whether to apply auto width sizing.
        auto_height : bool
            Whether to apply auto height sizing.

        Notes
        -----
        For text-based widgets, :attr:`text_size` is temporarily set to
        (None, None) to allow the texture to update to its natural
        (unconstrained) size before applying the new dimensions. This
        prevents a previously set text_size from wrapping longer text
        before we have a chance to measure the natural width.
        """
        text_width = None
        if self.has_text_layout and not auto_width:
            text_width = self.width

        self._auto_sizing_active = True
        try:
            width, height = self._original_size

            if (auto_width or auto_height) and self.has_text_layout:
                self.text_size = (text_width, None)
                self.texture_update()

            if auto_width:
                self.size_hint_x = None
                if self.has_text_layout:
                    width = self.texture_size[0]
                self.width = min(
                    getattr(self, 'minimum_width', width),
                    getattr(self, 'maximum_width', float('inf')),)
                if self.has_text_layout:
                    self.text_size = (self.width, self.text_size[1])
            else:
                self.size_hint_x = self._original_size_hint[0]

            if auto_height:
                self.size_hint_y = None
                if self.has_text_layout:
                    height = self.texture_size[1]
                self.height = min(
                    getattr(self, 'minimum_height', height),
                    getattr(self, 'maximum_height', float('inf')),)
                if self.has_text_layout:
                    self.text_size = (self.text_size[0], self.height)
            else:
                self.size_hint_y = self._original_size_hint[1]

            if self.has_text_layout:
                self.text_size = (text_width, None)
                self.texture_update()
        finally:
            self._auto_sizing_active = False

        self.dispatch('on_auto_size_updated')

    def refresh_auto_sizing(self) -> None:
        """Re-apply the current auto sizing settings.

        This method can be called to refresh the auto sizing behavior,
        for example after dynamic changes to the widget that may affect
        sizing. It re-applies the sizing adjustments based on the current
        values of :attr:`auto_width` and :attr:`auto_height`.

        This method preserves the original size and size_hint
        before re-applying the sizing adjustments, ensuring that the
        widget can return to its original size if needed.
        """
        self.apply_auto_sizing(self.auto_width, self.auto_height)

    def on_auto_size_updated(self, *args) -> None:
        """Event fired after auto sizing has been applied or refreshed.

        This event can be used to perform additional actions after the
        widget's size has been adjusted based on its content. It is
        triggered at the end of the :meth:`apply_auto_sizing` method.
        """
        pass


class MorphResizeBehavior(
        MorphSizeBoundsBehavior,
        MorphHoverEnhancedBehavior,
        MorphOverlayLayerBehavior):
    """A behavior that enables widgets to be resized by dragging edges 
    and corners.
    
    This behavior combines size bounds, enhanced hover detection, and overlay 
    layer functionality to provide interactive resizing capabilities. It
    automatically detects when the mouse is over resizable edges or
    corners and provides visual feedback through edge highlighting and
    cursor changes.
    
    Features
    --------
    - **Edge Resizing**: Resize by dragging left, right, top, or bottom
      edges
    - **Corner Resizing**: Resize diagonally by dragging corners
    - **Visual Feedback**: Highlighted edges and appropriate cursor
      changes
    - **Size Constraints**: Minimum and maximum size limits via inheritance
    - **Aspect Ratio**: Optional aspect ratio preservation
    - **Collapse/Expand**: Optional snap-shut collapsing below a
      percentage of the lower bound, reopening past another threshold,
      animated and with fading content
    - **Animation**: Smooth transitions for visual feedback
    - **Events**: Comprehensive event system for resize operations
    
    Events
    ------
    - :meth:`on_resize_start`: Fired when resize operation begins
    - :meth:`on_resize_progress`: Fired during resize (real-time updates)
    - :meth:`on_resize_end`: Fired when resize operation completes
    - :meth:`on_collapse`: Fired when a dimension snaps entirely shut
    - :meth:`on_expand`: Fired when a collapsed dimension pops back open
    
    Properties
    ----------
    - :attr:`resize_enabled`: Enable/disable resize functionality
    - :attr:`resizable_edges`: List of edges that can be resized
    - :attr:`size_lower_bound`: Minimum width and height constraints (inherited)
    - :attr:`size_upper_bound`: Maximum width and height constraints (inherited)
    - :attr:`preserve_aspect_ratio`: Whether to maintain aspect ratio
    - :attr:`collapsible`: Enable collapse-on-resize behavior
    - :attr:`collapse_threshold`: Fraction of lower bound that triggers collapse
    - :attr:`expand_threshold`: Fraction of lower bound that triggers re-expand
    - :attr:`collapsed_size`: Size to snap to while collapsed
    - :attr:`collapsed`: Whether the widget is currently collapsed
    - :attr:`collapse_animation_duration`: Duration of the collapse/expand transition
    - :attr:`collapse_animation_transition`: Easing used for the collapse/expand transition
    - :attr:`content_collapse_opacity`: Opacity direct children fade to while collapsed
    
    Methods
    -------
    - :meth:`collapse`: Programmatically collapse an axis (e.g. from a button)
    - :meth:`expand`: Programmatically expand an axis back to its pre-collapse size
    - :meth:`toggle_collapse`: Collapse or expand an axis depending on its current state
    
    Examples
    --------
    Basic resizable widget:
    
    ```python
    from kivy.uix.widget import Widget
    from morphui.uix.behaviors.sizing import MorphResizeBehavior
    
    class ResizableWidget(MorphResizeBehavior, Widget):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.size = (200, 150)
            self.pos = (100, 100)
            # Set size constraints
            self.size_lower_bound = [50, 50]
            self.size_upper_bound = [400, 300]
            
        def on_resize_start(self, edge_or_corner):
            print(f"Starting resize from {edge_or_corner}")
            
        def on_resize_end(self, edge_or_corner):
            print(f"Finished resizing")
    ```
    
    Resizable widget with aspect ratio preservation:
    
    ```python
    class AspectResizableWidget(MorphResizeBehavior, Widget):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.preserve_aspect_ratio = True
            self.size_lower_bound = [100, 75]  # 4:3 ratio minimum
    ```
    
    Collapsible sidebar that snaps shut when dragged small and pops
    back open past a reveal threshold:
    
    ```python
    class CollapsibleSidebar(MorphResizeBehavior, Widget):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.resizable_edges = ['right']
            self.size_lower_bound = [200, -1]
            self.collapsible = True
            self.collapse_threshold = 0.4  # collapse below 40% of 200px
            self.expand_threshold = 0.6    # reopen past 60% of 200px
    ```
    
    Toggling collapse/expand from a button instead of dragging, e.g. a
    hamburger icon that shows/hides the sidebar above:
    
    ```python
    toggle_button.bind(on_release=lambda *a: sidebar.toggle_collapse())
    ```
    """

    resize_enabled: bool = BooleanProperty(True)
    """Enable or disable resize functionality.
    
    When set to False, the widget will not respond to resize operations,
    but hover detection and visual feedback will still work. This is useful
    for temporarily disabling resize while maintaining visual consistency.
    
    :attr:`resize_enabled` is a :class:`~kivy.properties.BooleanProperty`
    and defaults to True.
    """

    resizable_edges: list[str] = ListProperty(NAME.EDGES)
    """List of edges that can be used for resizing.
    
    Controls which edges of the widget can be dragged to resize. Can contain
    any combination of 'left', 'right', 'top', 'bottom'. Corner resizing
    is automatically enabled when two adjacent edges are both resizable.
    
    :attr:`resizable_edges` is a :class:`~kivy.properties.ListProperty`
    and defaults to all edges (left, right, top, bottom).
    """

    preserve_aspect_ratio: bool = BooleanProperty(False)
    """Whether to preserve the widget's aspect ratio during resize.
    
    When True, the widget will maintain its width-to-height ratio during
    resize operations. This is particularly useful for images, video players,
    or other content where aspect ratio is important.
    
    :attr:`preserve_aspect_ratio` is a :class:`~kivy.properties.BooleanProperty`
    and defaults to False.
    """

    resizing: bool = BooleanProperty(False)
    """Indicates whether a resize operation is currently in progress.

    This property is True while the user is actively dragging an edge or
    corner to resize the widget, and False otherwise. It can be used to
    conditionally change behavior or appearance during resize 
    operations. For example, you might want to disable certain 
    interactions while resizing is happening.
    The :class:`morphui.uix.behaviors.states.MorphStateBehavior` 
    listens to this property and so does the 
    :class:`morphui.uix.behaviors.layer.MorphOverlayLayerBehavior`.

    :attr:`resizing` is a :class:`~kivy.properties.BooleanProperty` 
    and defaults to False.
    """

    collapsible: bool = BooleanProperty(False)
    """Enable collapse-on-resize behavior.
    
    When True, dragging a dimension below :attr:`collapse_threshold`
    (a fraction of its resolved lower bound) snaps that dimension
    entirely shut to :attr:`collapsed_size` instead of stopping at the
    lower bound. A collapsed dimension only reopens once dragged back
    past :attr:`expand_threshold`, at which point it pops back open to
    its lower bound size.
    
    :attr:`collapsible` is a :class:`~kivy.properties.BooleanProperty`
    and defaults to False.
    """

    collapse_threshold: float = NumericProperty(0.5)
    """Fraction of the resolved lower bound below which a dimension
    collapses entirely.
    
    While dragging, once a dimension's size drops to or below
    ``_resolved_size_lower_bound * collapse_threshold``, that dimension
    snaps to :attr:`collapsed_size`. Has no effect unless
    :attr:`collapsible` is True.
    
    :attr:`collapse_threshold` is a 
    :class:`~kivy.properties.NumericProperty` and defaults to 0.5.
    """

    expand_threshold: float = NumericProperty(0.5)
    """Fraction of the resolved lower bound above which a collapsed
    dimension expands again.
    
    Once a dimension is collapsed, it remains at :attr:`collapsed_size`
    until dragged back past
    ``_resolved_size_lower_bound * expand_threshold``, at which point it
    pops back open to its lower bound size. Set this higher than
    :attr:`collapse_threshold` to create a dead zone between collapsing
    and expanding, preventing rapid flicker near the threshold. Has no
    effect unless :attr:`collapsible` is True.
    
    :attr:`expand_threshold` is a 
    :class:`~kivy.properties.NumericProperty`and defaults to 0.5.
    """

    collapsed_size = VariableListProperty([0, 0], length=2)
    """Size [width, height] a dimension snaps to once collapsed.
    
    :attr:`collapsed_size` is a
    :class:`~kivy.properties.VariableListProperty` and defaults to
    [0, 0].
    """

    collapsed_width: bool = BooleanProperty(False)
    """Whether the width is currently collapsed (read-only).
    
    :attr:`collapsed_width` is a :class:`~kivy.properties.BooleanProperty`
    and defaults to False.
    """

    collapsed_height: bool = BooleanProperty(False)
    """Whether the height is currently collapsed (read-only).
    
    :attr:`collapsed_height` is a :class:`~kivy.properties.BooleanProperty`
    and defaults to False.
    """

    def _get_collapsed(self) -> bool:
        """Get whether either dimension is currently collapsed."""
        return self.collapsed_width or self.collapsed_height

    collapsed: bool = AliasProperty(
        _get_collapsed,
        bind=('collapsed_width', 'collapsed_height'),
        cache=True)
    """Whether the widget is currently collapsed along any dimension
    (read-only).
    
    :attr:`collapsed` is a :class:`~kivy.properties.AliasProperty` and
    is bound to :attr:`collapsed_width` and :attr:`collapsed_height`.
    """

    collapse_animation_duration: float = NumericProperty(0.2)
    """Duration in seconds of the collapse/expand transition.
    
    Whenever a dimension snaps shut or pops back open (see
    :attr:`collapsible`), that dimension animates to its target size
    over this duration instead of jumping there instantly. The same
    duration is also used to fade the widget's direct children in and
    out alongside the size transition. Has no effect unless
    :attr:`collapsible` is True.
    
    :attr:`collapse_animation_duration` is a
    :class:`~kivy.properties.NumericProperty` and defaults to 0.2.
    """

    collapse_animation_transition: str = StringProperty('out_quad')
    """Transition type for the collapse/expand animation.
    
    This should be a valid Kivy transition name. See
    :class:`~kivy.animation.Animation` for available transitions.
    
    :attr:`collapse_animation_transition` is a
    :class:`~kivy.properties.StringProperty` and defaults to
    `'out_quad'`.
    """

    content_collapse_opacity: float = NumericProperty(0.0)
    """Opacity applied to the widget's direct children while collapsed.
    
    While :attr:`collapsed` is True, each of this widget's direct
    children fades to this opacity (in sync with the size transition)
    so that content doesn't appear squeezed or clipped as the widget
    snaps shut. Children fade back to fully opaque when the widget
    expands again.
    
    :attr:`content_collapse_opacity` is a
    :class:`~kivy.properties.NumericProperty` and defaults to 0.0.
    """

    _resize_reference_geometry: FrozenGeometry
    """Frozen reference geometry for mouse movements when resize 
    operation started."""

    _start_touch_pos: tuple[float, float] = (0, 0)
    """The mouse position where the resize operation started."""

    _original_size_hint : tuple[float | None, float | None] = (1.0, 1.0)
    """Internal storage for the original size_hint before resizing.
    This is used to restore the size_hint after resizing."""

    _resize_edge_or_corner: str | None = None
    """The edge or corner being used for current resize operation."""

    _resize_in_progress: bool = False
    """Internal flag indicating if a resize operation is in progress."""

    _collapse_animations: dict[str, Animation]
    """Internal registry of in-progress collapse/expand size animations,
    keyed by axis ('width' or 'height')."""

    _pre_collapse_size: dict[str, float]
    """Internal storage of the size an axis had right before it
    collapsed, keyed by axis ('width' or 'height'). Used by
    :meth:`expand` to restore the previous size instead of only
    reopening to the resolved lower bound."""

    __events__ = (
        'on_resize_start',
        'on_resize_progress',
        'on_resize_end',
        'on_collapse',
        'on_expand',)

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._collapse_animations = {}
        self._pre_collapse_size = {}
        
        self.bind(
            hovered_edges=self._update_resize_feedback,
            hovered_corner=self._update_resize_feedback,
            overlay_edge_width=self._update_edge_detection_size,
            overlay_edge_inside=self._update_edge_detection_size,
            collapsed=self._animate_content_collapse,)
        
        self._update_edge_detection_size()

    @property
    def resize_edge_or_corner(self) -> str | None:
        """The edge or corner currently being used for resize operation
        (read-only).
        
        This property is set when a resize operation starts and cleared
        when it ends. It indicates which edge ('left', 'right', 'top',
        'bottom') or corner ('top-left', 'top-right', 'bottom-left',
        'bottom-right') is being dragged to resize the widget.
        If no resize operation is in progress, this will be None.
        """
        return self._resize_edge_or_corner
    
    @property
    def hovered_resizable_edges(self) -> list[str]:
        """List of currently hovered edges that are resizable.
        
        Only edges present in :attr:`resizable_edges` will be included.
        If resize is disabled, this will always be an empty list."""
        if not self.resize_enabled:
            return []
        
        return [e for e in self.hovered_edges if e in self.resizable_edges]
    
    @property
    def hovered_resizable_corner(self) -> str | None:
        """Currently hovered corner if it is resizable, else None."""
        if not self.resize_enabled or self.hovered_corner is None:
            return
        
        corner_edges = self.hovered_corner.split(NAME.SEP_CORNER)
        if all(edge in self.resizable_edges for edge in corner_edges):
            return self.hovered_corner
    
    def _update_edge_detection_size(self, *args) -> None:
        """Update edge detection size based on current overlay edge width.
        
        This method ensures that the area used for detecting hover over
        edges is always in sync with the visual overlay edge width.
        It is called automatically when the overlay edge width changes.
        """
        if self.overlay_edge_inside:
            self.edge_detection_size = dp(self.overlay_edge_width * 2)
        else:
            self.edge_detection_size = dp(self.overlay_edge_width)

    def _update_resize_feedback(self, *args) -> None:
        """Update visual feedback based on current hover state.
        
        This method updates edge highlighting and mouse cursor based on
        which edges or corners are currently hovered and resizable.
        It is called automatically when hover state changes.
        The cursor is only updated if no resize operation is in progress.
        
        Notes
        -----
        If resize is disabled, no edges will be highlighted and the
        cursor will always be the default arrow.
        Available cursors depend on the operating system, so some
        cursors may not be supported everywhere. For more details, see:
        [Kivy Documentation](https://kivy.org/doc/stable/api-kivy.core.window.html#kivy.core.window.WindowBase.set_system_cursor)
        """
        if not self.resize_enabled:
            return
        
        if self._resize_in_progress:
            self.resizing = True
        else:
            self.resizing = bool(self.hovered_resizable_edges)
            self.visible_edges = self.hovered_resizable_edges
        
        cursor = 'arrow'
        if self.hovered_resizable_corner is not None:
            cursor = 'size_all'
        elif self.hovered_resizable_edges:
            edge = self.hovered_resizable_edges[0]
            if edge in NAME.HORIZONTAL_EDGES:
                cursor = 'size_ns'
            elif edge in NAME.VERTICAL_EDGES:
                cursor = 'size_we'
        Window.set_system_cursor(cursor)

    def on_touch_down(self, touch: MotionEvent) -> bool:
        """Handle touch down events for resize operations.

        This method initiates a resize operation if the touch occurs
        over a resizable edge or corner. It sets up the necessary state
        for the resize operation to proceed.

        Returns
        -------
        bool
            True if touch was handled for resize
        """
        if any((
                not self.resize_enabled,
                not self.hovered_resizable_edges,
                self._resize_in_progress,)):
            return super().on_touch_down(touch)
        touch.grab(self)
        touch.ud[self] = True
        self._start_resize(touch.pos)
        return True

    def _start_resize(self, touch_pos: tuple[float, float]) -> None:
        """Internal method to handle the start of a resize operation.
        
        This method sets the resizing state to True. It is called when a
        resize operation is initiated. It also stores the initial
        geometry for reference during the resize.

        Parameters
        ----------
        touch_pos : Tuple[float, float]
            The mouse position where the resize started.
        """
        self._resize_in_progress = True
        self._original_size_hint = self.size_hint
        self._resize_reference_geometry = FrozenGeometry.from_widget(self)
        self._start_touch_pos = touch_pos
        
        if self.hovered_resizable_corner is not None:
            self._resize_edge_or_corner = self.hovered_resizable_corner
        else:
            self._resize_edge_or_corner = self.hovered_resizable_edges[0]

        assert self.resize_edge_or_corner is not None
        edges = self.resize_edge_or_corner.split(NAME.SEP_CORNER)
        resizes_width = (
            any(edge in NAME.VERTICAL_EDGES for edge in edges)
            or self.preserve_aspect_ratio)
        resizes_height = (
            any(edge in NAME.HORIZONTAL_EDGES for edge in edges)
            or self.preserve_aspect_ratio)
        self.size_hint = (
            None if resizes_width else self._original_size_hint[0],
            None if resizes_height else self._original_size_hint[1],)
        self.dispatch('on_resize_start', self.resize_edge_or_corner)

    def on_touch_move(self, touch: MotionEvent) -> bool:
        """Handle touch move events during resize operations.

        This method updates the size and position of the widget being
        resized based on the current mouse position. It applies size
        constraints and dispatches the appropriate resize event.
        
        Parameters
        ----------
        touch : MotionEvent
            Touch event
            
        Returns
        -------
        bool
            True if touch was handled for resize
        """
        if not self._resize_in_progress:
            return super().on_touch_move(touch)
            
        self._resize(touch.pos)
        return True

    def _resize(self, mouse_pos: tuple[float, float]) -> None:
        """Internal method to perform resize calculations and apply
        new dimensions.
        
        This method calculates the new size and position based on the
        current mouse position, applies constraints, and dispatches the
        resize progress event.
        
        Parameters
        ----------
        mouse_pos : Tuple[float, float]
            Current mouse position during resize
        """
        x, y = self._resize_reference_geometry.pos
        w, h = self._resize_reference_geometry.size
        current_x, current_y = self.pos
        current_w, current_h = self.size
        dx = mouse_pos[0] - self._start_touch_pos[0]
        dy = mouse_pos[1] - self._start_touch_pos[1]
        target_ratio = self._resize_reference_geometry.aspect_ratio

        if self.resize_edge_or_corner is not None:
            edges = self.resize_edge_or_corner.split(NAME.SEP_CORNER)
        else:
            edges = []
        resizes_width = any(edge in NAME.VERTICAL_EDGES for edge in edges)
        resizes_height = any(edge in NAME.HORIZONTAL_EDGES for edge in edges)
        for edge in edges:
            if edge == 'left':
                w -= dx
            elif edge == 'right':
                w += dx
            elif edge == 'top':
                h += dy
            elif edge == 'bottom':
                h -= dy

        if self.preserve_aspect_ratio and target_ratio > 0:
            current_ratio = w / h if h > 0 else 1.0

            if round(current_ratio - target_ratio, 3) != 0:
                if current_ratio > target_ratio: 
                    w = h * target_ratio    # Width is too large relative to height
                else: 
                    h = w / target_ratio    # Height is too large relative to width
        else:
            if not resizes_width:
                w = current_w
            if not resizes_height:
                h = current_h

        if self.collapsible:
            new_size = self._apply_collapse_snapping((w, h), edges)
        else:
            new_size = self.constrain_size((w, h))
        new_x = (
            x + self._resize_reference_geometry.size[0] - new_size[0]
            if 'left' in edges
            else current_x)
        new_y = (
            y + self._resize_reference_geometry.size[1] - new_size[1]
            if 'bottom' in edges
            else current_y)
        new_pos = (new_x, new_y)
        self.dispatch(
            'on_resize_progress', self.resize_edge_or_corner, new_size, new_pos)

    def _apply_collapse_snapping(
            self, size: tuple[float, float], edges: list[str]
            ) -> tuple[float, float]:
        """Apply collapse/expand snapping to a candidate resize size.

        For each dimension actively being resized (as determined by
        `edges`), this bypasses the normal lower bound clamp in favor of
        :meth:`_collapse_dimension`, which snaps the dimension shut once
        dragged below :attr:`collapse_threshold` and reopens it once
        dragged back past :attr:`expand_threshold`. Dimensions not being
        actively resized are clamped normally.

        Parameters
        ----------
        size : Tuple[float, float]
            Candidate (width, height) before bound clamping.
        edges : List[str]
            The edge(s) currently being dragged.

        Returns
        -------
        Tuple[float, float]
            The resulting (width, height) after collapse snapping.
        """
        lower_w, lower_h = self._resolved_size_lower_bound
        upper_w, upper_h = self._resolved_size_upper_bound
        collapsed_w, collapsed_h = self.collapsed_size
        w, h = size

        if any(edge in NAME.VERTICAL_EDGES for edge in edges):
            w = self._collapse_dimension('width', w, lower_w, upper_w, collapsed_w)
        else:
            w = clamp(w, lower_w, upper_w)

        if any(edge in NAME.HORIZONTAL_EDGES for edge in edges):
            h = self._collapse_dimension('height', h, lower_h, upper_h, collapsed_h)
        else:
            h = clamp(h, lower_h, upper_h)

        return (w, h)

    def _collapse_dimension(
            self,
            axis: str,
            value: float,
            lower: float,
            upper: float,
            collapsed_value: float,
            ) -> float:
        """Snap a single dimension shut or reopen it based on thresholds,
        animating the transition instead of jumping instantly.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'; used to read/set the matching
            `collapsed_width`/`collapsed_height` property, and to
            animate the matching `width`/`height` property.
        value : float
            The raw candidate size for this dimension.
        lower : float
            The resolved lower bound for this dimension.
        upper : float
            The resolved upper bound for this dimension.
        collapsed_value : float
            The size to snap to while collapsed.

        Returns
        -------
        float
            The resulting size for this dimension. While a
            collapse/expand animation is in progress for this axis,
            this returns the axis' current (animating) value so that
            :meth:`on_resize_progress`'s direct size assignment doesn't
            fight with the animation.
        """
        was_collapsed = getattr(self, f'collapsed_{axis}')
        animating = axis in self._collapse_animations

        if was_collapsed:
            if value >= lower * self.expand_threshold:
                setattr(self, f'collapsed_{axis}', False)
                self._pre_collapse_size.pop(axis, None)
                self.dispatch('on_expand', axis)
                self._animate_collapse_dimension(axis, clamp(value, lower, upper))
                return getattr(self, axis)
            return getattr(self, axis) if animating else collapsed_value

        if lower > 0 and value <= lower * self.collapse_threshold:
            self._pre_collapse_size[axis] = getattr(self, axis)
            setattr(self, f'collapsed_{axis}', True)
            self.dispatch('on_collapse', axis)
            self._animate_collapse_dimension(axis, collapsed_value)
            return getattr(self, axis)

        return getattr(self, axis) if animating else clamp(value, lower, upper)

    def _animate_collapse_dimension(self, axis: str, target: float) -> None:
        """Animate a single dimension towards its collapsed/expanded
        target size.

        Any animation already in progress for this axis is cancelled
        first, so reversing direction mid-transition (e.g. dragging back
        open while still collapsing shut) smoothly redirects towards the
        new target instead of fighting the previous animation.

        While an interactive resize is in progress, the edge being
        dragged (and the geometry frozen at the start of that drag)
        determine which edge stays fixed. Otherwise (e.g. when
        collapsing/expanding programmatically via :meth:`collapse` or
        :meth:`expand`), :attr:`resizable_edges` and the widget's
        current geometry are used instead, so the opposite edge is
        preserved either way.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'.
        target : float
            The size to animate this dimension towards.
        """
        existing = self._collapse_animations.pop(axis, None)
        if existing is not None:
            existing.cancel(self)

        if self._resize_in_progress and self.resize_edge_or_corner is not None:
            edges = self.resize_edge_or_corner.split(NAME.SEP_CORNER)
            reference_pos = self._resize_reference_geometry.pos
            reference_size = self._resize_reference_geometry.size
        else:
            edges = self.resizable_edges
            reference_pos = self.pos
            reference_size = self.size

        animated_properties = {axis: target}
        if axis == 'width' and 'left' in edges:
            animated_properties['x'] = (
                reference_pos[0] + reference_size[0] - target)
        elif axis == 'height' and 'bottom' in edges:
            animated_properties['y'] = (
                reference_pos[1] + reference_size[1] - target)

        animation = Animation(
            duration=self.collapse_animation_duration,
            transition=self.collapse_animation_transition,
            **animated_properties)
        animation.bind(
            on_complete=lambda *args: self._collapse_animations.pop(axis, None))
        self._collapse_animations[axis] = animation
        animation.start(self)

    def _animate_content_collapse(self, instance: Any, collapsed: bool) -> None:
        """Fade this widget's direct children in or out alongside the
        collapse/expand size transition.

        This is bound to the :attr:`collapsed` property, so it fires
        whenever either dimension starts or finishes collapsing. Content
        fades to :attr:`content_collapse_opacity` while collapsed, and
        back to fully opaque once expanded again.

        Parameters
        ----------
        instance : Any
            The widget instance (self).
        collapsed : bool
            The new value of :attr:`collapsed`.
        """
        target_opacity = self.content_collapse_opacity if collapsed else 1.0
        for child in self.children:
            Animation.cancel_all(child, 'opacity')
            Animation(
                opacity=target_opacity,
                duration=self.collapse_animation_duration,
                transition=self.collapse_animation_transition,
                ).start(child)

    @staticmethod
    def _validate_collapse_axis(axis: str) -> None:
        """Raise ValueError if `axis` isn't 'width' or 'height'."""
        if axis not in ('width', 'height'):
            raise ValueError(
                f"axis must be 'width' or 'height', got {axis!r}")

    def collapse(self, axis: str = 'width') -> None:
        """Programmatically collapse `axis` to :attr:`collapsed_size`,
        e.g. from a toggle button instead of a drag gesture.

        The axis' current size is recorded first, so a later call to
        :meth:`expand` can restore it. Has no effect if
        :attr:`collapsible` is False or `axis` is already collapsed.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'. Defaults to 'width'.

        Examples
        --------
        ```python
        collapse_button.bind(on_release=lambda *a: sidebar.collapse())
        ```
        """
        self._validate_collapse_axis(axis)
        if not self.collapsible or getattr(self, f'collapsed_{axis}'):
            return

        index = 0 if axis == 'width' else 1
        collapsed_value = self.collapsed_size[index]
        self._pre_collapse_size[axis] = getattr(self, axis)
        setattr(self, f'collapsed_{axis}', True)
        self.dispatch('on_collapse', axis)
        self._animate_collapse_dimension(axis, collapsed_value)

    def expand(self, axis: str = 'width') -> None:
        """Programmatically expand `axis` back to the size it had
        before it collapsed, e.g. from a toggle button instead of a
        drag gesture.

        Restores the size recorded by the preceding :meth:`collapse`
        call (clamped to the current resolved bounds), or falls back to
        the resolved lower bound if no prior size was recorded. Has no
        effect if `axis` isn't currently collapsed.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'. Defaults to 'width'.

        Examples
        --------
        ```python
        expand_button.bind(on_release=lambda *a: sidebar.expand())
        ```
        """
        self._validate_collapse_axis(axis)
        if not getattr(self, f'collapsed_{axis}'):
            return

        index = 0 if axis == 'width' else 1
        lower = self._resolved_size_lower_bound[index]
        upper = self._resolved_size_upper_bound[index]
        target = clamp(self._pre_collapse_size.pop(axis, lower), lower, upper)
        setattr(self, f'collapsed_{axis}', False)
        self.dispatch('on_expand', axis)
        self._animate_collapse_dimension(axis, target)

    def toggle_collapse(self, axis: str = 'width') -> None:
        """Collapse `axis` if currently expanded, or expand it if
        currently collapsed. See :meth:`collapse` and :meth:`expand`.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'. Defaults to 'width'.

        Examples
        --------
        ```python
        toggle_button.bind(on_release=lambda *a: sidebar.toggle_collapse())
        ```
        """
        if getattr(self, f'collapsed_{axis}'):
            self.expand(axis)
        else:
            self.collapse(axis)

    def constrain_size(self, size: tuple[float, float]) -> tuple[float, float]:
        """Apply size bounds constraints, skipping collapsed dimensions.

        This overrides :meth:`MorphSizeBoundsBehavior.constrain_size` so
        that the automatic size clamp bound to the `size` property does
        not immediately re-expand a dimension that was just snapped shut
        by :meth:`_collapse_dimension`.

        Parameters
        ----------
        size : Tuple[float, float]
            The size to constrain (width, height)

        Returns
        -------
        Tuple[float, float]
            The constrained size (width, height)
        """
        width, height = size
        lower_w, lower_h = self._resolved_size_lower_bound
        upper_w, upper_h = self._resolved_size_upper_bound
        if not self.collapsed_width:
            width = clamp(width, lower_w, upper_w)
        if not self.collapsed_height:
            height = clamp(height, lower_h, upper_h)
        return (width, height)

    def on_touch_up(self, touch: MotionEvent) -> bool:
        """Handle touch up events to end resize operations.

        This method finalizes the resize operation, resets state, and
        dispatches the resize end event.
        
        Parameters
        ----------
        touch : MotionEvent
            Touch event
            
        Returns
        -------
        bool
            True if touch was handled for resize
        """
        if not self._resize_in_progress:
            return super().on_touch_up(touch)
            
        touch.ungrab(self)
        self._end_resize()
        return True
    
    def _end_resize(self) -> None:
        """Internal method to handle the end of a resize operation.
        
        This method resets the resizing state and restores the original
        size_hint. It is called when a resize operation is completed.
        """
        self._resize_in_progress = False
        self.size_hint = self._original_size_hint
        self._original_size_hint = (1.0, 1.0)
        self._resize_edge_or_corner = None
        self._update_resize_feedback()
        self.dispatch('on_resize_end', self.resize_edge_or_corner)

    def on_resize_start(self, edge_or_corner: str) -> None:
        """Event fired when a resize operation starts.

        This event is dispatched when the user starts dragging an edge or
        corner to resize the widget. Override this method to add custom
        behavior at the start of resize operations.
        
        Parameters
        ----------
        edge_or_corner : str
            The edge or corner being used for resize ('left', 'right', 'top',
            'bottom', or corner names like 'top-left')
            
        Examples
        --------
        ```python
        def on_resize_start(self, edge_or_corner):
            print(f"Starting resize from {edge_or_corner}")
            self.opacity = 0.8  # Make widget semi-transparent during resize
        ```
        """
        pass

    def on_resize_progress(
            self, 
            edge_or_corner: str, 
            new_size: tuple[float, float],
            new_pos: tuple[float, float]
            ) -> None:
        """Event fired during resize operations with new dimensions.
        
        This event is dispatched continuously while the user drags to resize
        the widget. The default implementation applies the new size and position
        to the widget. Override this method to customize resize behavior or
        add validation.
        
        Parameters
        ----------
        edge_or_corner : str
            The edge or corner being used for resize
        new_size : Tuple[float, float]
            New widget size (width, height)
        new_pos : Tuple[float, float]
            New widget position (x, y)
            
        Examples
        --------
        ```python
        def on_resize_progress(self, edge_or_corner, new_size, new_pos):
            # Custom validation
            if new_size[0] < 100:
                return  # Don't allow width less than 100
                
            # Apply resize
            super().on_resize_progress(edge_or_corner, new_size, new_pos)
            
            # Update content
            self.update_content_layout()
        ```
        """
        self.size = new_size
        self.pos = new_pos

    def on_resize_end(self, edge_or_corner: str) -> None:
        """Event fired when a resize operation completes.
        
        This event is dispatched when the user releases the mouse after
        resizing the widget. Override this method to add custom behavior
        at the end of resize operations, such as saving the new size or
        triggering layout updates.
        
        Parameters
        ----------
        edge_or_corner : str
            The edge or corner that was used for resize
            
        Examples
        --------
        ```python
        def on_resize_end(self, edge_or_corner):
            print(f"Finished resizing from {edge_or_corner}")
            self.opacity = 1.0  # Restore full opacity
            self.save_size_to_config()  # Save new size
        ```
        """
        pass

    def on_collapse(self, axis: str) -> None:
        """Event fired when a dimension snaps entirely shut.

        This event is dispatched when :attr:`collapsible` is True and the
        widget is dragged below :attr:`collapse_threshold` along the
        given axis. Override this method to react to the widget becoming
        collapsed, e.g. hiding its contents.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'; the dimension that collapsed.
        """
        pass

    def on_expand(self, axis: str) -> None:
        """Event fired when a collapsed dimension pops back open.

        This event is dispatched when :attr:`collapsible` is True and a
        previously collapsed dimension is dragged back past
        :attr:`expand_threshold`. Override this method to react to the
        widget expanding again, e.g. restoring its contents.

        Parameters
        ----------
        axis : str
            Either 'width' or 'height'; the dimension that expanded.
        """
        pass

    def on_leave(self) -> None:
        """Override parent on_leave to reset cursor."""
        super().on_leave()
        if not self._resize_in_progress:
            Window.set_system_cursor('arrow')
            self._update_overlay_layer([])
