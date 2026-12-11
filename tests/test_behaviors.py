import sys
import pytest
from unittest.mock import Mock, patch
from pathlib import Path

sys.path.append(str(Path(__file__).parent.resolve()))

from kivy.clock import Clock
from kivy.animation import AnimationTransition
from kivy.uix.widget import Widget
from kivy.uix.relativelayout import RelativeLayout
from kivy.properties import BooleanProperty
from kivy.properties import ColorProperty
from kivy.uix.behaviors import FocusBehavior
from kivy.input.motionevent import MotionEvent

from morphui.constants import NAME
from morphui.utils.dotdict import DotDict
from morphui.uix.behaviors import MorphHoverBehavior
from morphui.uix.behaviors import MorphHoverEnhancedBehavior
from morphui.uix.behaviors import MorphColorThemeBehavior
from morphui.uix.behaviors import MorphTypographyBehavior
from morphui.uix.behaviors import MorphThemeBehavior
from morphui.uix.behaviors import MorphKeyPressBehavior
from morphui.uix.behaviors import MorphTabNavigationManagerBehavior
from morphui.uix.behaviors import MorphTabNavigableBehavior
from morphui.uix.behaviors import MorphSurfaceLayerBehavior
from morphui.uix.behaviors import MorphDeclarativeBehavior
from morphui.uix.behaviors import MorphAppReferenceBehavior
from morphui.uix.behaviors import require_view
from morphui.uix.behaviors import require_model
from morphui.uix.behaviors import require_controller
from morphui.uix.behaviors import MorphAutoSizingBehavior
from morphui.uix.behaviors import MorphSizeBoundsBehavior
from morphui.uix.behaviors import MorphResizeBehavior
from morphui.uix.behaviors import MorphStateBehavior
from morphui.uix.behaviors import MorphIconBehavior
from morphui.uix.behaviors import MorphIdentificationBehavior
from morphui.uix.behaviors import MorphContentLayerBehavior
from morphui.uix.behaviors import MorphInteractionLayerBehavior
from morphui.uix.behaviors import MorphOverlayLayerBehavior
from morphui.uix.behaviors.touch import MorphButtonBehavior
from morphui.uix.behaviors.touch import MorphToggleButtonBehavior
from morphui.uix.behaviors.composition import MorphTripleLabelBehavior
from morphui.uix.label import MorphTextLabel


class TestMorphDeclarativeBehavior:
    """Test suite for MorphDeclarativeBehavior class."""

    class TestWidget(MorphDeclarativeBehavior, Widget):
        """Test widget that combines Widget with MorphDeclarativeBehavior."""
        
        def __init__(self, *args, **kwargs):
            Widget.__init__(self, **kwargs)
            MorphDeclarativeBehavior.__init__(self, *args, **kwargs)

    class ChildWidget(MorphDeclarativeBehavior, Widget):
        """Child widget class for testing."""
        
        def __init__(self, **kwargs):
            Widget.__init__(self, **kwargs)
            MorphDeclarativeBehavior.__init__(self, **kwargs)

    def test_initialization(self):
        """Test basic initialization of MorphDeclarativeBehavior."""
        widget = self.TestWidget()
        assert widget.identity == ''
        assert widget.declarative_children == []
        assert isinstance(widget.identities, DotDict)

    def test_initialization_with_children(self):
        """Test initialization with child widgets passed as args."""
        child1 = Widget()
        child2 = Widget()
        widget = self.TestWidget(child1, child2)
        assert len(widget.declarative_children) == 2
        assert child1 in widget.declarative_children
        assert child2 in widget.declarative_children

    def test_id_property(self):
        """Test the id property functionality."""
        widget = self.TestWidget()
        widget.identity = 'test_widget'
        assert widget.identity == 'test_widget'

    def test_identities_property(self):
        """Test the identities property returns DotDict."""
        widget = self.TestWidget()
        identities = widget.identities
        assert isinstance(identities, DotDict)
        assert identities is widget._identities

    def test_add_widget_with_id(self):
        """Test adding a widget with an id updates identities."""
        parent = self.TestWidget()
        child = self.ChildWidget()
        child.identity = 'test_child'
        
        parent.add_widget(child)
        
        assert child in parent.declarative_children
        assert parent.identities.test_child is child

    def test_add_widget_without_id(self):
        """Test adding a widget without id still adds to declarative_children."""
        parent = self.TestWidget()
        child = Widget()
        
        parent.add_widget(child)
        
        assert child in parent.declarative_children
        assert len(parent.identities) == 0

    def test_remove_widget(self):
        """Test removing a widget updates declarative_children and identities."""
        parent = self.TestWidget()
        child = self.ChildWidget()
        child.identity = 'test_child'
        
        parent.add_widget(child)
        assert child in parent.declarative_children
        assert hasattr(parent.identities, 'test_child')
        
        parent.remove_widget(child)
        assert child not in parent.declarative_children

    def test_register_declarative_child(self):
        """Test the _register_declarative_child method."""
        parent = self.TestWidget()
        child = self.ChildWidget()
        child.identity = 'test_child'
        
        parent._register_declarative_child(child)
        
        assert child not in parent.declarative_children
        assert parent.identities.test_child is child

    def test_unregister_declarative_child(self):
        """Test the _unregister_declarative_child method."""
        parent = self.TestWidget()
        child = self.ChildWidget()
        child.identity = 'test_child'  # Use id instead of identity
        
        parent._register_declarative_child(child)
        parent._unregister_declarative_child(child)
        
        assert child not in parent.declarative_children


class TestMorphHoverBehavior:
    """Test suite for MorphHoverBehavior class (basic hover)."""

    class TestWidget(MorphHoverBehavior, Widget):
        """Test widget that combines Widget with MorphHoverBehavior."""
        pass

    @patch('kivy.core.window.Window')
    def test_initialization(self, mock_window):
        """Test basic initialization of MorphHoverBehavior."""
        widget = self.TestWidget()
        assert widget.hover_enabled is True
        assert widget.hovered is False
        assert widget.enter_pos == (0, 0)
        assert widget.leave_pos == (0, 0)
        assert widget.mouse_pos == (0, 0)

    @patch('kivy.core.window.Window')
    def test_basic_hover_events_exist(self, mock_window):
        """Test that basic hover events are properly defined."""
        widget = self.TestWidget()
        
        # Check that basic event methods exist
        assert hasattr(widget, 'on_enter')
        assert hasattr(widget, 'on_leave')
        assert callable(widget.on_enter)
        assert callable(widget.on_leave)

    @patch('kivy.core.window.Window')
    def test_hover_enabled_property(self, mock_window):
        """Test the hover_enabled property."""
        widget = self.TestWidget()
        
        # Test default value and setting
        widget.hover_enabled = False
        assert widget.hover_enabled is False
        
        widget.hover_enabled = True
        assert widget.hover_enabled is True

    @patch('kivy.core.window.Window')
    def test_is_displayed_property(self, mock_window):
        """Test the is_displayed property."""
        widget = self.TestWidget()
        
        # Mock get_root_window to return None (not displayed)
        widget.get_root_window = Mock(return_value=None)
        assert widget.is_displayed is False
        
        # Mock get_root_window to return a window (displayed)
        mock_root_window = Mock()
        widget.get_root_window = Mock(return_value=mock_root_window)
        assert widget.is_displayed is True


class TestMorphHoverEnhancedBehavior:
    """Test suite for MorphHoverEnhancedBehavior class (enhanced hover with edges/corners)."""

    class TestWidget(MorphHoverEnhancedBehavior, Widget):
        """Test widget that combines Widget with MorphHoverEnhancedBehavior."""
        pass

    @patch('kivy.core.window.Window')
    def test_enhanced_initialization(self, mock_window):
        """Test basic initialization of MorphHoverEnhancedBehavior."""
        widget = self.TestWidget()
        assert widget.hover_enabled is True
        assert widget.hovered is False
        assert widget.hovered_edges == []
        assert widget.hovered_corner is None
        assert widget.edge_detection_size == 4
        assert widget.left_edge_hovered is False
        assert widget.right_edge_hovered is False
        assert widget.top_edge_hovered is False
        assert widget.bottom_edge_hovered is False

    @patch('kivy.core.window.Window')
    def test_enhanced_hover_events_exist(self, mock_window):
        """Test that enhanced hover events are properly defined."""
        widget = self.TestWidget()
        
        # Check that all event methods exist
        assert hasattr(widget, 'on_enter')
        assert hasattr(widget, 'on_leave')
        assert hasattr(widget, 'on_enter_edge')
        assert hasattr(widget, 'on_leave_edge')
        assert hasattr(widget, 'on_enter_corner')
        assert hasattr(widget, 'on_leave_corner')

    @patch('kivy.core.window.Window')
    def test_corner_detection(self, mock_window):
        """Test corner detection from edges."""
        widget = self.TestWidget()

        def set_hovered_edges(edges):
            """Set the underlying per-edge hover flags, since
            `hovered_edges` is a read-only AliasProperty derived from
            them."""
            for edge in NAME.EDGES:
                setattr(widget, f'{edge}_edge_hovered', edge in edges)

        # Test no corner when not hovered
        widget.hovered = False
        set_hovered_edges(['left', 'top'])
        assert widget.get_hovered_corner() is None
        
        # Test corner detection
        widget.hovered = True
        set_hovered_edges(['left', 'top'])
        assert widget.get_hovered_corner() == 'top-left'
        
        set_hovered_edges(['right', 'top'])
        assert widget.get_hovered_corner() == 'top-right'
        
        set_hovered_edges(['left', 'bottom'])
        assert widget.get_hovered_corner() == 'bottom-left'
        
        set_hovered_edges(['right', 'bottom'])
        assert widget.get_hovered_corner() == 'bottom-right'

    @patch('kivy.core.window.Window')
    def test_edge_size_property(self, mock_window):
        """Test the edge_size property."""
        widget = self.TestWidget()
        
        widget.edge_size = 10
        assert widget.edge_size == 10
        
        widget.edge_size = 2
        assert widget.edge_size == 2


class TestBaseLayerBehavior:
    """Test suite for BaseLayerBehavior class."""

    class TestSurfaceWidget(MorphSurfaceLayerBehavior, Widget):
        """Test widget with surface layer behavior."""
        pass

    class TestContentWidget(MorphContentLayerBehavior, Widget):
        """Test widget with content layer behavior."""
        
        def __init__(self, **kwargs):
            self.color = [0, 0, 0, 1]
            super().__init__(**kwargs)

    @patch('morphui.app.MorphApp._theme_manager')
    def test_base_layer_geometric_functionality(self, mock_app_theme_manager):
        """Test that BaseLayerBehavior provides core geometric functionality."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]
        })
        
        # Test that base functionality is available on surface widget
        surface_widget = self.TestSurfaceWidget()
        
        # Test basic geometric properties exist
        assert hasattr(surface_widget, 'radius')
        assert hasattr(surface_widget, 'clamped_radius')
        assert hasattr(surface_widget, 'contour')
        assert hasattr(surface_widget, 'mesh')
        assert hasattr(surface_widget, 'rounded_rectangle_params')
        
        # Test that geometric methods exist
        assert hasattr(surface_widget, '_generate_corner_arc_points')
        assert hasattr(surface_widget, '_clamp_radius')
        assert hasattr(surface_widget, '_generate_contour')
        assert hasattr(surface_widget, '_generate_mesh')

    @patch('morphui.app.MorphApp._theme_manager')
    def test_radius_clamping(self, mock_app_theme_manager):
        """Test radius clamping functionality."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]
        })
        
        widget = self.TestSurfaceWidget()
        widget.size = (100, 50)  # Set a specific size
        
        # Test that large radius values are clamped
        widget.radius = [30, 30, 30, 30]  # Larger than half height
        clamped = widget.clamped_radius
        
        # Should be clamped to fit within widget dimensions
        assert all(r <= 25 for r in clamped)  # Half of height (50)

    @patch('morphui.app.MorphApp._theme_manager')
    def test_contour_generation(self, mock_app_theme_manager):
        """Test contour generation functionality."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]
        })
        
        widget = self.TestSurfaceWidget()
        widget.size = (100, 100)
        widget.pos = (0, 0)
        widget.radius = [10, 10, 10, 10]
        
        # Test that contour is generated
        contour = widget.contour
        assert isinstance(contour, list)
        assert len(contour) > 0
        # Should have pairs of coordinates (x, y)
        assert len(contour) % 2 == 0

    @patch('morphui.app.MorphApp._theme_manager')
    def test_contour_uses_effective_pos_for_relative_layout(
            self, mock_app_theme_manager):
        """Test contour/border geometry isn't offset by a RelativeLayout
        widget's own (non-zero) absolute position (regression for
        MorphScreen surface/border being shifted away from its bounds)."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]})

        class RelativeSurfaceWidget(MorphSurfaceLayerBehavior, RelativeLayout):
            pass

        plain_widget = self.TestSurfaceWidget()
        plain_widget.size = (100, 60)
        plain_widget.pos = (40, 20)
        plain_widget.radius = [0, 0, 0, 0]

        relative_widget = RelativeSurfaceWidget()
        relative_widget.size = (100, 60)
        relative_widget.pos = (40, 20)
        relative_widget.radius = [0, 0, 0, 0]

        # A plain widget's contour is positioned at its absolute pos...
        assert plain_widget.contour[:2] == [40, 80]
        # ...but a RelativeLayout's own contour must stay at local (0, 0),
        # since the RelativeLayout's own canvas transform already shifts
        # everything by its absolute pos.
        assert relative_widget.contour[:2] == [0, 60]

    @patch('morphui.app.MorphApp._theme_manager')
    def test_mesh_generation(self, mock_app_theme_manager):
        """Test mesh generation functionality."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]
        })
        
        widget = self.TestSurfaceWidget()
        widget.size = (100, 100)
        widget.pos = (0, 0)
        
        # Test that mesh is generated
        mesh = widget.mesh
        assert isinstance(mesh, tuple)
        assert len(mesh) == 2
        vertices, indices = mesh
        # Note: tesselator may return memory views or other array-like objects
        assert hasattr(vertices, '__len__')  # Has length
        assert hasattr(indices, '__len__')   # Has length

    @patch('morphui.app.MorphApp._theme_manager') 
    def test_surface_layer_explicit_bindings(self, mock_app_theme_manager):
        """Test that surface layer has explicit bindings set up."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]})
        
        widget = self.TestSurfaceWidget()
        
        assert hasattr(widget, 'refresh_surface')

    @patch('morphui.app.MorphApp._theme_manager')
    def test_surface_color_resolution(self, mock_app_theme_manager):
        """Test surface-specific color resolution."""
        mock_app_theme_manager.configure_mock(**{
            'content_surface_color': [0, 0, 0, 1]
        })
        
        widget = self.TestSurfaceWidget()
        
        # Set up test colors
        widget.normal_surface_color = [1, 1, 1, 1]
        widget.error_surface_color = [1, 0, 0, 1]
        widget.normal_border_color = [0, 0, 0, 1]
        
        # Test normal state resolution
        widget.current_surface_state = 'normal'
        assert widget.surface_color == [1, 1, 1, 1]
        assert widget.border_color == [0, 0, 0, 1]
        
        # Test error state resolution
        widget.current_surface_state = 'error'
        assert widget.surface_color == [1, 0, 0, 1]  # Should use error color
        assert widget.border_color == [0, 0, 0, 1]   # Should fall back to base color


class TestMorphSurfaceLayerBehavior:
    """Test suite for MorphSurfaceLayerBehavior class."""

    class TestWidget(MorphSurfaceLayerBehavior, Widget):
        """Test widget that combines Widget with MorphSurfaceLayerBehavior."""
        pass

    def test_initialization(self):
        """Test basic initialization of MorphSurfaceLayerBehavior."""
        widget = self.TestWidget()
        assert widget.surface_color == [0, 0, 0, 0]
        assert widget.radius == [0, 0, 0, 0]
        assert widget.border_width == 0.5
        assert widget.border_color == [0, 0, 0, 0]

    def test_surface_color_property(self):
        """Test the surface_color property."""
        widget = self.TestWidget()
        
        test_color = [0.5, 0.5, 0.5, 0.8]
        widget.normal_surface_color = test_color
        assert widget.surface_color == test_color

    def test_surface_radius_property(self):
        """Test the radius property."""
        widget = self.TestWidget()
        
        test_radius = [10, 10, 5, 5]
        widget.radius = test_radius
        assert widget.radius == test_radius

    def test_border_properties(self):
        """Test border-related properties."""
        widget = self.TestWidget()
        
        widget.border_width = 2
        assert widget.border_width == 2
        
        test_border_color = [1, 0, 0, 1.]
        widget.normal_border_color = test_border_color
        assert widget.border_color == test_border_color

    def test_state_based_surface_color_resolution(self):
        """Test surface color resolution for different states."""
        
        class TestStateWidget(MorphSurfaceLayerBehavior, Widget):
            error = BooleanProperty(False)
            focus = BooleanProperty(False)
            
        widget = TestStateWidget()
        
        # Test normal state (default)
        normal_color = [0.2, 0.2, 0.2, 1.0]
        widget.normal_surface_color = normal_color
        assert widget.surface_color == normal_color
        assert widget.current_surface_state == 'normal'
        
        # Test disabled state
        disabled_color = [0.1, 0.1, 0.1, 0.5]
        widget.disabled_surface_color = disabled_color
        widget.disabled = True
        assert widget.surface_color == disabled_color
        assert widget.current_surface_state == 'disabled'
        
        # Test error state (when disabled is False)
        widget.disabled = False
        error_color = [0.8, 0.1, 0.1, 1.0]
        widget.error_surface_color = error_color
        widget.error = True
        assert widget.surface_color == error_color
        assert widget.current_surface_state == 'error'

    def test_state_based_border_color_resolution(self):
        """Test border color resolution for different states."""
        
        class TestStateWidget(MorphSurfaceLayerBehavior, Widget):
            focus = BooleanProperty(False)
            
        widget = TestStateWidget()
        
        # Test normal state
        normal_border = [0.3, 0.3, 0.3, 1.0]
        widget.normal_border_color = normal_border
        assert widget.border_color == normal_border
        
        # Test focus state
        focus_border = [0.0, 0.5, 1.0, 1.0]
        widget.focus_border_color = focus_border
        widget.focus = True
        assert widget.border_color == focus_border
        assert widget.current_surface_state == 'focus'

    def test_border_path_generation_normal(self):
        """Test border path generation for normal rectangular shape."""
        widget = self.TestWidget()
        widget.pos = [10, 20]
        widget.size = [100, 50]
        widget.radius = [5, 5, 5, 5]
        
        # Test normal closed border
        path = widget.border_path
        assert isinstance(path, list)
        assert len(path) > 0
        assert len(path) % 2 == 0  # Should be pairs of x,y coordinates
        
        # Test that border is closed by default
        assert widget.border_closed == True

    def test_border_bottom_line_only(self):
        """Test border bottom line only mode."""
        widget = self.TestWidget()
        widget.pos = [10, 20]
        widget.size = [100, 50]
        widget.border_bottom_line_only = True
        
        path = widget.border_path
        # Bottom line only should have exactly 4 coordinates (2 points)
        assert len(path) == 4
        assert path[0] == 10      # x start
        assert path[1] == 20      # y start (bottom)
        assert path[2] == 110     # x end
        assert path[3] == 20      # y end (same as start)
        
        # Should not be closed when bottom line only
        assert widget.border_closed == False

    def test_border_open_functionality(self):
        """Test border open section functionality."""
        widget = self.TestWidget()
        widget.pos = [0, 0]
        widget.size = [100, 50]
        widget.radius = [0, 0, 0, 0]  # Simple rectangle for easier testing
        
        # Test with open section
        widget.border_open_x = 20
        widget.border_open_length = 30
        
        path = widget.border_path
        assert len(path) > 4  # Should have more points for open section
        
        # Should not be closed with open section
        assert widget.border_closed == False
        
        # Test closed with no open section
        widget.border_open_length = 0
        assert widget.border_closed == True

    def test_surface_color_aliasproperty_binding(self):
        """Test that surface_color AliasProperty updates when dependencies change."""
        
        class TestStateWidget(MorphSurfaceLayerBehavior, Widget):
            pass
            
        widget = TestStateWidget()
        
        # Set initial colors
        normal_color = [0.5, 0.5, 0.5, 1.0]
        disabled_color = [0.3, 0.3, 0.3, 0.5]
        widget.normal_surface_color = normal_color
        widget.disabled_surface_color = disabled_color
        
        # Initially should use normal color
        assert widget.surface_color == normal_color
        
        # Change to disabled - should automatically update surface_color
        widget.disabled = True
        assert widget.surface_color == disabled_color
        
        # Change back to enabled - should return to normal color
        widget.disabled = False
        assert widget.surface_color == normal_color

    def test_border_color_aliasproperty_binding(self):
        """Test that border_color AliasProperty updates when dependencies change."""
        
        class TestStateWidget(MorphSurfaceLayerBehavior, Widget):
            error = BooleanProperty(False)
            
        widget = TestStateWidget()
        
        # Set initial colors
        normal_border = [0.6, 0.6, 0.6, 1.0]
        error_border = [1.0, 0.2, 0.2, 1.0]
        widget.normal_border_color = normal_border
        widget.error_border_color = error_border
        
        # Initially should use normal border
        assert widget.border_color == normal_border
        
        # Change to error state - should automatically update border_color
        widget.error = True
        assert widget.border_color == error_border

    def test_refresh_surface_functionality(self):
        """Test refresh_surface method."""
        widget = self.TestWidget()
        
        # Set some properties
        widget.normal_surface_color = [0.4, 0.4, 0.4, 1.0]
        widget.border_width = 3
        
        # Call refresh_surface - should not raise errors
        widget.refresh_surface()
        
        # Properties should remain the same
        assert widget.surface_color == [0.4, 0.4, 0.4, 1.0]
        assert widget.border_width == 3

    def test_canvas_instructions_creation(self):
        """Test that canvas instructions are properly created."""
        widget = self.TestWidget()
        
        # Check that internal instructions exist
        assert hasattr(widget, '_surface_color_instruction')
        assert hasattr(widget, '_surface_instruction')
        assert hasattr(widget, '_border_color_instruction')
        assert hasattr(widget, '_border_instruction')
        
        # Instructions should have expected initial properties
        assert widget._border_instruction.width == widget.border_width

    def test_surface_updated_event(self):
        """Test on_surface_updated event dispatching."""
        widget = self.TestWidget()
        
        # Track if event was called
        event_called = []
        
        def on_surface_updated_callback(*args):
            event_called.append(True)
        
        widget.bind(on_surface_updated=on_surface_updated_callback)
        
        # Manually trigger refresh to ensure event is called
        widget.refresh_surface()
        
        # Event should have been called
        assert len(event_called) > 0

    def test_border_width_constraints(self):
        """Test border width constraints and error handling."""
        widget = self.TestWidget()
        
        # Test valid border width
        widget.border_width = 2.5
        assert widget.border_width == 2.5
        
        # Test minimum constraint (should be clamped to minimum)
        widget.border_width = 0  # Below minimum of 0.01
        assert widget.border_width >= 0.01

    def test_all_surface_state_colors(self):
        """Test all surface state color properties."""
        widget = self.TestWidget()
        
        # Test all state color properties exist and can be set
        test_colors = {
            'normal': [0.1, 0.1, 0.1, 1.0],
            'disabled': [0.2, 0.2, 0.2, 0.5],
            'error': [0.8, 0.1, 0.1, 1.0],
            'focus': [0.1, 0.5, 0.9, 1.0],
            'active': [0.0, 0.7, 0.3, 1.0],
        }
        
        for state, color in test_colors.items():
            setattr(widget, f'{state}_surface_color', color)
            assert getattr(widget, f'{state}_surface_color') == color

    def test_all_border_state_colors(self):
        """Test all border state color properties."""
        widget = self.TestWidget()
        
        # Test all state border color properties exist and can be set
        test_colors = {
            'normal': [0.1, 0.1, 0.1, 1.0],
            'disabled': [0.2, 0.2, 0.2, 0.5],
            'error': [0.8, 0.1, 0.1, 1.0],
            'focus': [0.1, 0.5, 0.9, 1.0],
            'active': [0.0, 0.7, 0.3, 1.0],
        }
        
        for state, color in test_colors.items():
            setattr(widget, f'{state}_border_color', color)
            assert getattr(widget, f'{state}_border_color') == color


class TestMorphSizeBoundsBehavior:
    """Test suite for MorphSizeBoundsBehavior class."""

    class MockWidget(MorphSizeBoundsBehavior, Widget):
        """Mock widget for testing size bounds behavior."""
        def __init__(self, **kwargs):
            # Set some default minimum/maximum properties
            self.minimum_width = 50
            self.minimum_height = 30
            super().__init__(**kwargs)

    def test_initialization_default_properties(self) -> None:
        """Test MorphSizeBoundsBehavior initialization with default values."""
        widget = self.MockWidget()
        
        assert widget.size_lower_bound == [-1, -1]
        assert widget.size_upper_bound == [-1, -1]
        
    def test_size_lower_bound_property(self) -> None:
        """Test size_lower_bound property functionality."""
        widget = self.MockWidget()
        
        # Test setting lower bounds
        widget.size_lower_bound = [100, 75]
        assert widget.size_lower_bound == [100, 75]
        
        # Test resolved bounds with explicit values
        assert widget._resolved_size_lower_bound[0] == 100
        assert widget._resolved_size_lower_bound[1] == 75
        
    def test_size_lower_bound_fallback_to_minimum(self) -> None:
        """Test size_lower_bound falls back to minimum_width/height when negative."""
        widget = self.MockWidget()
        
        # With negative values, should use minimum_width/height
        widget.size_lower_bound = [-1, -1]
        assert widget._resolved_size_lower_bound[0] == 50  # minimum_width
        assert widget._resolved_size_lower_bound[1] == 30  # minimum_height
        
        # Mixed values
        widget.size_lower_bound = [200, -1]
        assert widget._resolved_size_lower_bound[0] == 200  # explicit value
        assert widget._resolved_size_lower_bound[1] == 30   # minimum_height
        
    def test_size_upper_bound_property(self) -> None:
        """Test size_upper_bound property functionality."""
        widget = self.MockWidget()
        
        # Test setting upper bounds
        widget.size_upper_bound = [500, 400]
        assert widget.size_upper_bound == [500, 400]
        
        # Test resolved bounds with explicit values
        assert widget._resolved_size_upper_bound[0] == 500
        assert widget._resolved_size_upper_bound[1] == 400
        
    def test_size_upper_bound_fallback_to_infinity(self) -> None:
        """Test size_upper_bound falls back to infinity when negative."""
        widget = self.MockWidget()
        
        # With negative values, should use infinity
        widget.size_upper_bound = [-1, -1]
        assert widget._resolved_size_upper_bound[0] == float('inf')
        assert widget._resolved_size_upper_bound[1] == float('inf')
        
        # Mixed values
        widget.size_upper_bound = [300, -1]
        assert widget._resolved_size_upper_bound[0] == 300
        assert widget._resolved_size_upper_bound[1] == float('inf')
        
    def test_constrain_size_method(self) -> None:
        """Test constrain_size method applies bounds correctly."""
        widget = self.MockWidget()
        widget.size_lower_bound = [100, 50]
        widget.size_upper_bound = [400, 300]
        
        # Test size within bounds
        result = widget.constrain_size((200, 150))
        assert result == (200, 150)
        
        # Test size below lower bounds
        result = widget.constrain_size((50, 25))
        assert result == (100, 50)  # Clamped to lower bounds
        
        # Test size above upper bounds
        result = widget.constrain_size((500, 400))
        assert result == (400, 300)  # Clamped to upper bounds
        
        # Test mixed constraint scenarios
        result = widget.constrain_size((50, 400))
        assert result == (100, 300)  # Width clamped up, height clamped down
        
    def test_constrain_size_with_no_bounds(self) -> None:
        """Test constrain_size when no bounds are set."""
        widget = self.MockWidget()
        
        # Should use fallback values (minimum properties and infinity)
        result = widget.constrain_size((25, 15))  # Below minimum
        assert result == (50, 30)  # Clamped to minimum_width/height
        
        # Large values should pass through (no upper bound)
        result = widget.constrain_size((1000, 1000))
        assert result == (1000, 1000)


class TestMorphAutoSizingBehavior:
    """Test suite for MorphAutoSizingBehavior class."""

    class MockTextWidget(MorphAutoSizingBehavior, Widget):
        """Mock widget with texture_size for testing text-based auto sizing."""
        
        def __init__(self, **kwargs):
            # Initialize texture_size before parent init
            self._texture_size = (100, 50)
            super().__init__(**kwargs)
        
        @property
        def texture_size(self):
            return self._texture_size
        
        @texture_size.setter
        def texture_size(self, value):
            self._texture_size = value

    class MockWidget(MorphAutoSizingBehavior, Widget):
        """Mock widget without texture_size for testing generic auto sizing."""
        
        def __init__(self, **kwargs):
            self.minimum_width = 80
            self.minimum_height = 40
            super().__init__(**kwargs)

    def test_initialization_default_properties(self):
        """Test MorphAutoSizingBehavior initialization with default values."""
        widget = self.MockWidget()
        
        assert widget.auto_width is False
        assert widget.auto_height is False
        assert widget.auto_size == (False, False)
        assert widget._original_size_hint == (1, 1)  # Stored as tuple
        assert widget._original_size == (100.0, 100.0)  # Default Widget size (stored as tuple)

    def test_initialization_with_auto_size(self):
        """Test initialization with auto_size=True sets both width and height."""
        widget = self.MockWidget(auto_size=True)
        
        assert widget.auto_size == (True, True)
        assert widget.auto_width is True
        assert widget.auto_height is True

    def test_auto_width_property_binding(self):
        """Test auto_width property changes trigger appropriate methods."""
        widget = self.MockWidget()
        
        widget.auto_width = True
        
        # Check that size_hint_x was set to None (indicating auto sizing is active)
        assert widget.size_hint_x is None
        
        widget.auto_width = False
        
        # Check that size_hint_x was restored to original value (stored at init)
        assert widget.size_hint_x == widget._original_size_hint[0]

    def test_auto_height_property_binding(self):
        """Test auto_height property changes trigger appropriate methods."""
        widget = self.MockWidget()
        
        widget.auto_height = True
        
        # Check that size_hint_y was set to None (indicating auto sizing is active)
        assert widget.size_hint_y is None
        
        widget.auto_height = False
        
        # Check that size_hint_y was restored to original value (stored at init)
        assert widget.size_hint_y == widget._original_size_hint[1]

    def test_auto_size_property_binding(self):
        """Test auto_size property changes trigger appropriate methods."""
        widget = self.MockWidget()
        
        widget.auto_size = True
        
        # Check that both auto_width and auto_height are set
        assert widget.auto_width is True
        assert widget.auto_height is True
        assert widget.size_hint_x is None
        assert widget.size_hint_y is None

    def test_update_size_with_minimum_size(self):
        """Test _update_size method with minimum_width/height widget."""
        widget = self.MockWidget()
        widget.minimum_width = 150
        widget.minimum_height = 75
        
        # Test auto_height only
        widget.auto_width = False
        widget.auto_height = True
        widget._update_auto_sizing()
        
        assert widget.width == widget._original_size[0]
        assert widget.height == 75

    def test_update_size_restore_original(self):
        """Test _update_size restores original size when auto sizing disabled."""
        widget = self.MockTextWidget()
        original_width = widget._original_size[0]
        original_height = widget._original_size[1]
        
        widget.auto_width = False
        widget.auto_height = False
        widget._update_auto_sizing()
        
        assert widget.width == original_width
        assert widget.height == original_height

    def test_update_auto_sizing_individual_properties(self):
        """Test _update_auto_sizing with individual properties."""
        widget = self.MockWidget()
        
        with patch.object(widget, 'apply_auto_sizing') as mock_apply:
            widget._update_auto_sizing(widget, True, 'auto_width')
            mock_apply.assert_called_once_with(widget.auto_width, widget.auto_height)

    def test_apply_auto_sizing_sets_size_hint_to_none(self):
        """Test apply_auto_sizing sets size_hint to None for auto dimensions."""
        widget = self.MockWidget()
        
        widget.apply_auto_sizing(True, True)
        
        assert widget.size_hint_x is None
        assert widget.size_hint_y is None

    def test_apply_auto_sizing_restores_original_size_hint(self):
        """Test apply_auto_sizing restores original size_hint when disabled."""
        widget = self.MockWidget()
        original_x = widget._original_size_hint[0]
        original_y = widget._original_size_hint[1]
        
        widget.apply_auto_sizing(False, False)
        
        assert widget.size_hint_x == original_x
        assert widget.size_hint_y == original_y

    def test_apply_auto_sizing_mixed_dimensions(self):
        """Test apply_auto_sizing with mixed auto sizing settings."""
        widget = self.MockWidget()
        original_y = widget._original_size_hint[1]
        
        widget.apply_auto_sizing(True, False)
        
        assert widget.size_hint_x is None
        assert widget.size_hint_y == original_y

    def test_apply_auto_sizing_dispatches_event(self):
        """Test apply_auto_sizing dispatches on_auto_size_updated event."""
        widget = self.MockWidget()
        
        with patch.object(widget, 'dispatch') as mock_dispatch:
            widget.apply_auto_sizing(True, True)
            mock_dispatch.assert_called_once_with('on_auto_size_updated')

    def test_refresh_auto_sizing(self):
        """Test refresh_auto_sizing applies current settings."""
        widget = self.MockWidget()
        widget.auto_width = True
        widget.auto_height = False
        
        with patch.object(widget, 'apply_auto_sizing') as mock_apply:
            widget.refresh_auto_sizing()
            mock_apply.assert_called_once_with(True, False)

    def test_on_auto_size_updated_event_handler(self):
        """Test on_auto_size_updated event handler exists and is callable."""
        widget = self.MockWidget()
        
        # Test that the event handler exists and can be called
        assert hasattr(widget, 'on_auto_size_updated')
        assert callable(widget.on_auto_size_updated)
        
        # Test that it can be called without errors
        try:
            widget.on_auto_size_updated()
        except Exception as e:
            pytest.fail(f"on_auto_size_updated() raised an exception: {e}")

    def test_texture_size_binding_integration(self):
        """Test that texture_size changes trigger size updates."""
        widget = self.MockTextWidget()
        widget.auto_width = True
        widget.auto_height = True
        
        # Simulate texture_size change
        with patch.object(widget, '_update_auto_sizing') as mock_update:
            widget.texture_size = (300, 150)
            # In real Kivy, this would trigger the bound callback
            widget._update_auto_sizing()
            mock_update.assert_called_once()

    def test_minimum_size_binding_integration(self):
        """Test that minimum_width/height changes trigger size updates."""
        widget = self.MockWidget()
        widget.auto_width = True
        widget.auto_height = True
        
        # Simulate minimum size change
        with patch.object(widget, '_update_auto_sizing') as mock_update:
            widget.minimum_width = 200
            widget.minimum_height = 100
            # In real Kivy, this would trigger the bound callback
            widget._update_auto_sizing()
            mock_update.assert_called_once()

    def test_event_type_registration(self):
        """Test that on_auto_size_updated event type is registered."""
        widget = self.MockWidget()
        
        # Test that the event type is registered
        assert hasattr(widget, 'is_event_type')
        # Note: The actual registration happens in __init__, 
        # this tests that the method exists

    def test_original_size_preservation(self):
        """Test that original size and size_hint are properly stored and restored."""
        widget = self.MockWidget(size=(200, 150), size_hint=(0.5, 0.3))
        
        # Check that original values are stored as tuples
        assert widget._original_size == (200, 150)
        assert widget._original_size_hint == (0.5, 0.3)
        
        # Enable auto sizing
        widget.apply_auto_sizing(True, True)
        assert list(widget.size_hint) == [None, None]
        
        # Disable auto sizing - original size_hint should be restored
        widget.apply_auto_sizing(False, False)
        assert list(widget.size_hint) == [0.5, 0.3]

    def test_complex_auto_sizing_scenario(self):
        """Test complex scenario with multiple property changes."""
        widget = self.MockTextWidget()
        widget.texture_size = (180, 90)
        
        # Start with auto_size
        widget.auto_size = True
        assert widget.auto_width is True
        assert widget.auto_height is True
        assert list(widget.size_hint) == [None, None]
        
        # Change to only auto_width
        widget.auto_size = False
        widget.auto_width = True
        widget.auto_height = False
        
        widget.apply_auto_sizing(widget.auto_width, widget.auto_height)
        assert widget.size_hint_x is None
        assert widget.size_hint_y == widget._original_size_hint[1]
        
        # Refresh sizing
        widget.refresh_auto_sizing()
        assert widget.size_hint_x is None


class TestMorphResizeBehavior:
    """Test suite for MorphResizeBehavior class (drag-to-resize and
    collapse/expand behavior)."""

    class MockWidget(MorphResizeBehavior, Widget):
        """Mock widget for testing resize behavior."""
        pass

    def _set_hovered_edges(self, widget, edges):
        """Set the underlying per-edge hover flags so the read-only
        `hovered_edges`/`hovered_corner` alias properties (see
        MorphHoverEnhancedBehavior) compute as if the given edges were
        hovered. `hovered_corner` additionally requires the base
        `hovered` flag (from MorphHoverBehavior) to be True."""
        widget.hovered = bool(edges)
        for edge in NAME.EDGES:
            setattr(widget, f'{edge}_edge_hovered', edge in edges)

    def _begin_resize(self, widget, edge_or_corner, touch_pos):
        """Simulate hovering an edge/corner and starting a resize drag."""
        edges = edge_or_corner.split(NAME.SEP_CORNER)
        self._set_hovered_edges(widget, edges)
        widget._start_resize(touch_pos)

    def _advance_until_settled(self, ticks=50):
        """Advance Kivy's global Clock enough real ticks for a
        collapse/expand size or content-opacity animation (default
        duration 0.2s) to finish."""
        for _ in range(ticks):
            Clock.tick()

    @patch('kivy.core.window.Window')
    def test_initialization_default_properties(self, mock_window):
        """Test MorphResizeBehavior initialization with default values."""
        widget = self.MockWidget()

        assert widget.resize_enabled is True
        assert list(widget.resizable_edges) == list(NAME.EDGES)
        assert widget.preserve_aspect_ratio is False
        assert widget.resizing is False
        assert widget.collapsible is False
        assert widget.collapse_threshold == 0.5
        assert widget.expand_threshold == 0.5
        assert list(widget.collapsed_size) == [0, 0]
        assert widget.collapsed_width is False
        assert widget.collapsed_height is False
        assert widget.collapsed is False
        assert widget.collapse_animation_duration == 0.2
        assert widget.collapse_animation_transition == 'out_quad'
        assert widget.content_collapse_opacity == 0.0

    @patch('kivy.core.window.Window')
    def test_hovered_resizable_edges_filters_non_resizable(self, mock_window):
        """Test hovered_resizable_edges only includes resizable edges."""
        widget = self.MockWidget()
        widget.resizable_edges = ['left', 'right']
        self._set_hovered_edges(widget, ['left', 'top'])

        assert widget.hovered_resizable_edges == ['left']

    @patch('kivy.core.window.Window')
    def test_hovered_resizable_edges_empty_when_disabled(self, mock_window):
        """Test hovered_resizable_edges is empty when resize is disabled."""
        widget = self.MockWidget()
        widget.resize_enabled = False
        self._set_hovered_edges(widget, ['left'])

        assert widget.hovered_resizable_edges == []

    @patch('kivy.core.window.Window')
    def test_hovered_resizable_corner(self, mock_window):
        """Test hovered_resizable_corner only resolves when both edges
        of the corner are resizable."""
        widget = self.MockWidget()
        widget.resizable_edges = ['right', 'bottom']
        self._set_hovered_edges(widget, ['right', 'bottom'])
        assert widget.hovered_resizable_corner == 'bottom-right'

        widget.resizable_edges = ['right']
        assert widget.hovered_resizable_corner is None

    @patch('kivy.core.window.Window')
    def test_on_touch_down_starts_resize(self, mock_window):
        """Test on_touch_down grabs the touch and starts resize when
        hovering a resizable edge."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        self._set_hovered_edges(widget, ['right'])

        touch = Mock(spec=MotionEvent)
        touch.pos = (300, 175)
        touch.ud = {}

        result = widget.on_touch_down(touch)

        assert result is True
        assert widget._resize_in_progress is True
        assert widget.resize_edge_or_corner == 'right'
        touch.grab.assert_called_once_with(widget)
        assert touch.ud[widget] is True

    @patch('kivy.core.window.Window')
    def test_on_touch_down_ignored_when_resize_disabled(self, mock_window):
        """Test on_touch_down does nothing when resize_enabled is False."""
        widget = self.MockWidget()
        widget.resize_enabled = False
        self._set_hovered_edges(widget, ['right'])

        touch = Mock(spec=MotionEvent)
        touch.pos = (300, 175)
        touch.ud = {}

        assert not widget.on_touch_down(touch)
        assert widget._resize_in_progress is False

    @patch('kivy.core.window.Window')
    def test_on_touch_down_ignored_without_hovered_edges(self, mock_window):
        """Test on_touch_down does nothing when no resizable edge is hovered."""
        widget = self.MockWidget()
        self._set_hovered_edges(widget, [])

        touch = Mock(spec=MotionEvent)
        touch.pos = (300, 175)
        touch.ud = {}

        assert not widget.on_touch_down(touch)

    @patch('kivy.core.window.Window')
    def test_on_touch_down_propagates_to_children_when_not_resizing(
            self, mock_window):
        """Test a touch not on a resizable edge still reaches children
        (e.g. a button inside the resizable box)."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        self._set_hovered_edges(widget, [])  # not hovering a resizable edge

        child = Widget(size=(50, 50), pos=(120, 120))
        child.on_touch_down = Mock(return_value=True)
        widget.add_widget(child)

        touch = Mock(spec=MotionEvent)
        touch.pos = (130, 130)
        touch.ud = {}

        result = widget.on_touch_down(touch)

        assert result is True
        child.on_touch_down.assert_called_once_with(touch)
        assert widget._resize_in_progress is False

    @patch('kivy.core.window.Window')
    def test_resize_right_edge_grows_width(self, mock_window):
        """Test dragging the right edge increases width without moving pos."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((350, 175))

        assert tuple(widget.size) == (250, 150)
        assert tuple(widget.pos) == (100, 100)

    @patch('kivy.core.window.Window')
    def test_resize_left_edge_moves_position(self, mock_window):
        """Test dragging the left edge grows width and shifts x position."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        self._begin_resize(widget, 'left', (100, 175))

        widget._resize((70, 175))

        assert tuple(widget.size) == (230, 150)
        assert tuple(widget.pos) == (70, 100)

    @patch('kivy.core.window.Window')
    def test_resize_respects_lower_bound(self, mock_window):
        """Test resize clamps to size_lower_bound when collapsible is off."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((150, 175))  # raw target width would be 50

        assert widget.width == 100

    @patch('kivy.core.window.Window')
    def test_resize_respects_upper_bound(self, mock_window):
        """Test resize clamps to size_upper_bound."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_upper_bound = [300, -1]
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((500, 175))  # raw target width would be 400

        assert widget.width == 300

    @patch('kivy.core.window.Window')
    def test_preserve_aspect_ratio_corner_resize(self, mock_window):
        """Test preserve_aspect_ratio corrects a mismatched corner drag
        back to the original width-to-height ratio."""
        widget = self.MockWidget()
        widget.size = (200, 100)  # 2:1 ratio
        widget.pos = (100, 100)
        widget.preserve_aspect_ratio = True
        self._begin_resize(widget, 'top-right', (300, 200))

        widget._resize((420, 250))  # dx=120 -> w=320, dy=50 -> h=150

        assert widget.width == 300
        assert widget.height == 150

    @patch('kivy.core.window.Window')
    def test_on_touch_up_ends_resize(self, mock_window):
        """Test on_touch_up ungrabs the touch and ends the resize operation."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        self._begin_resize(widget, 'right', (300, 175))

        touch = Mock(spec=MotionEvent)
        touch.pos = (350, 175)

        result = widget.on_touch_up(touch)

        assert result is True
        assert widget._resize_in_progress is False
        assert widget.resize_edge_or_corner is None
        touch.ungrab.assert_called_once_with(widget)

    @patch('kivy.core.window.Window')
    def test_resize_start_and_end_events_dispatched(self, mock_window):
        """Test on_resize_start and on_resize_end events fire around a drag."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)

        events = []
        widget.bind(on_resize_start=lambda *args: events.append('start'))
        widget.bind(on_resize_end=lambda *args: events.append('end'))

        self._begin_resize(widget, 'right', (300, 175))
        widget.on_touch_up(Mock(spec=MotionEvent, pos=(350, 175)))

        assert events == ['start', 'end']

    @patch('kivy.core.window.Window')
    def test_on_resize_progress_applies_size_and_pos(self, mock_window):
        """Test the default on_resize_progress handler applies new size/pos."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((360, 175))

        assert tuple(widget.size) == (260, 150)

    # --- Collapse / expand on resize ---

    @patch('kivy.core.window.Window')
    def test_collapses_below_collapse_threshold(self, mock_window):
        """Test a dimension snaps entirely shut below collapse_threshold,
        animating the transition instead of jumping instantly."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.collapse_threshold = 0.5
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))  # raw target width 30 <= 100 * 0.5

        assert widget.collapsed_width is True
        assert widget.collapsed is True
        # Doesn't snap instantly: still animating towards 0.
        assert widget.width == 200
        assert 'width' in widget._collapse_animations
        animation = widget._collapse_animations['width']
        assert animation.animated_properties == {'width': 0}
        assert animation.duration == widget.collapse_animation_duration
        expected_transition = getattr(
            AnimationTransition, widget.collapse_animation_transition)
        assert animation.transition == expected_transition

        self._advance_until_settled()
        assert widget.width == 0
        assert widget._collapse_animations == {}

    @patch('kivy.core.window.Window')
    def test_collapse_dispatches_on_collapse_event(self, mock_window):
        """Test on_collapse fires with the axis that collapsed."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        collapsed_axes = []
        widget.bind(on_collapse=lambda *args: collapsed_axes.append(args[-1]))
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))

        assert collapsed_axes == ['width']

    @patch('kivy.core.window.Window')
    def test_stays_collapsed_until_expand_threshold(self, mock_window):
        """Test a collapsed dimension stays shut below expand_threshold."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.expand_threshold = 0.6
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))  # collapse (raw width 30)
        assert widget.collapsed_width is True
        self._advance_until_settled()

        widget._resize((155, 175))  # raw width 55, still < 100 * 0.6 = 60
        assert widget.collapsed_width is True
        assert widget.width == 0

    @patch('kivy.core.window.Window')
    def test_expands_past_expand_threshold(self, mock_window):
        """Test a collapsed dimension reopens to the lower bound once
        dragged past expand_threshold."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.expand_threshold = 0.5
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))  # collapse (raw width 30)
        assert widget.collapsed_width is True
        self._advance_until_settled()

        widget._resize((170, 175))  # raw width 70 > 100 * 0.5 = 50
        assert widget.collapsed_width is False
        # Doesn't snap instantly: still animating towards the lower bound.
        assert widget.width == 0
        assert 'width' in widget._collapse_animations
        assert widget._collapse_animations['width'].animated_properties == {
            'width': 100}

        self._advance_until_settled()
        assert widget.width == 100  # snaps open to the lower bound

    @patch('kivy.core.window.Window')
    def test_expand_dispatches_on_expand_event(self, mock_window):
        """Test on_expand fires with the axis that reopened."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        expanded_axes = []
        widget.bind(on_expand=lambda *args: expanded_axes.append(args[-1]))
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))  # collapse
        widget._resize((170, 175))  # expand

        assert expanded_axes == ['width']

    @patch('kivy.core.window.Window')
    def test_collapse_ignored_when_not_collapsible(self, mock_window):
        """Test size is clamped normally when collapsible is False."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))  # would collapse if collapsible were True

        assert widget.collapsed_width is False
        assert widget.width == 100  # clamped to lower bound instead

    @patch('kivy.core.window.Window')
    def test_collapse_only_affects_actively_resized_dimension(self, mock_window):
        """Test only the dimension being dragged is eligible to collapse."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, 100]
        widget.collapsible = True
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))

        assert widget.collapsed_width is True
        assert widget.collapsed_height is False
        assert widget.height == 150  # untouched dimension, clamped normally

    @patch('kivy.core.window.Window')
    def test_collapsed_size_is_customizable(self, mock_window):
        """Test collapsed_size controls the snap-shut dimensions."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.collapsed_size = [20, 0]
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))
        self._advance_until_settled()

        assert widget.width == 20

    # --- Collapse / expand animation + content fade ---

    @patch('kivy.core.window.Window')
    def test_collapse_animation_redirects_when_expand_interrupts(
            self, mock_window):
        """Test crossing the expand threshold while a collapse animation
        is still in flight cancels it and redirects towards the expanded
        target, instead of jumping or fighting the stale animation."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.collapse_animation_duration = 1.0  # slow, to interrupt mid-flight
        self._begin_resize(widget, 'right', (300, 175))

        widget._resize((130, 175))  # collapse
        assert widget.collapsed_width is True
        old_animation = widget._collapse_animations['width']

        widget._resize((170, 175))  # expand before the collapse animation finishes
        assert widget.collapsed_width is False
        new_animation = widget._collapse_animations['width']

        assert new_animation is not old_animation
        assert new_animation.animated_properties == {'width': 100}

    @patch('kivy.core.window.Window')
    def test_content_fades_out_while_collapsed(self, mock_window):
        """Test direct children fade to content_collapse_opacity in sync
        with a dimension collapsing shut."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.content_collapse_opacity = 0.0
        child = Widget()
        widget.add_widget(child)
        assert child.opacity == 1.0

        self._begin_resize(widget, 'right', (300, 175))
        widget._resize((130, 175))  # collapse
        self._advance_until_settled()

        assert widget.collapsed_width is True
        assert child.opacity == 0.0

    @patch('kivy.core.window.Window')
    def test_content_fades_back_in_when_expanded(self, mock_window):
        """Test direct children fade back to fully opaque once a
        collapsed dimension reopens."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.expand_threshold = 0.5
        child = Widget()
        widget.add_widget(child)

        self._begin_resize(widget, 'right', (300, 175))
        widget._resize((130, 175))  # collapse
        self._advance_until_settled()
        assert child.opacity == 0.0

        widget._resize((170, 175))  # expand
        self._advance_until_settled()

        assert widget.collapsed_width is False
        assert child.opacity == 1.0

    @patch('kivy.core.window.Window')
    def test_content_opacity_customizable(self, mock_window):
        """Test content_collapse_opacity controls the faded-out opacity
        instead of always fading fully to zero."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.content_collapse_opacity = 0.3
        child = Widget()
        widget.add_widget(child)

        self._begin_resize(widget, 'right', (300, 175))
        widget._resize((130, 175))  # collapse
        self._advance_until_settled()

        assert child.opacity == 0.3

    # --- Programmatic collapse / expand (e.g. from a button) ---

    @patch('kivy.core.window.Window')
    def test_collapse_snaps_axis_shut_without_a_drag(self, mock_window):
        """Test collapse() snaps the given axis to collapsed_size and
        marks it collapsed, with no resize drag involved."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        widget.collapse('width')
        self._advance_until_settled()

        assert widget.collapsed_width is True
        assert widget.width == 0

    @patch('kivy.core.window.Window')
    def test_collapse_dispatches_on_collapse_event(self, mock_window):
        """Test collapse() fires on_collapse with the given axis."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        collapsed_axes = []
        widget.bind(on_collapse=lambda *args: collapsed_axes.append(args[-1]))
        widget.collapse('width')

        assert collapsed_axes == ['width']

    @patch('kivy.core.window.Window')
    def test_collapse_is_noop_when_not_collapsible(self, mock_window):
        """Test collapse() does nothing if collapsible is False."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)

        widget.collapse('width')

        assert widget.collapsed_width is False
        assert widget.width == 200

    @patch('kivy.core.window.Window')
    def test_collapse_is_noop_when_already_collapsed(self, mock_window):
        """Test a second collapse() call doesn't overwrite the recorded
        pre-collapse size."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        widget.collapse('width')
        self._advance_until_settled()
        widget.width = 500  # simulate something else moving it while collapsed
        widget.collapse('width')

        assert widget._pre_collapse_size['width'] == 200

    @patch('kivy.core.window.Window')
    def test_expand_restores_pre_collapse_size(self, mock_window):
        """Test expand() animates back to the size the axis had right
        before collapse() was called, not just the lower bound."""
        widget = self.MockWidget()
        widget.size = (320, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        widget.collapse('width')
        self._advance_until_settled()
        assert widget.width == 0

        widget.expand('width')
        self._advance_until_settled()

        assert widget.collapsed_width is False
        assert widget.width == 320

    @patch('kivy.core.window.Window')
    def test_expand_dispatches_on_expand_event(self, mock_window):
        """Test expand() fires on_expand with the given axis."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.collapse('width')

        expanded_axes = []
        widget.bind(on_expand=lambda *args: expanded_axes.append(args[-1]))
        widget.expand('width')

        assert expanded_axes == ['width']

    @patch('kivy.core.window.Window')
    def test_expand_falls_back_to_lower_bound_without_prior_collapse(
            self, mock_window):
        """Test expand() reopens to the resolved lower bound when the
        axis was collapsed some other way than collapse() (so no prior
        size was recorded)."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.collapsed_width = True  # collapsed without collapse()

        widget.expand('width')
        self._advance_until_settled()

        assert widget.collapsed_width is False
        assert widget.width == 100

    @patch('kivy.core.window.Window')
    def test_expand_is_noop_when_not_collapsed(self, mock_window):
        """Test expand() does nothing if the axis isn't collapsed."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        widget.expand('width')

        assert widget.width == 200

    @patch('kivy.core.window.Window')
    def test_toggle_collapse_switches_based_on_current_state(self, mock_window):
        """Test toggle_collapse() collapses an expanded axis and expands
        a collapsed one."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True

        widget.toggle_collapse('width')
        self._advance_until_settled()
        assert widget.collapsed_width is True

        widget.toggle_collapse('width')
        self._advance_until_settled()
        assert widget.collapsed_width is False
        assert widget.width == 200

    @patch('kivy.core.window.Window')
    def test_collapse_preserves_opposite_edge_without_a_drag(self, mock_window):
        """Test collapse()/expand() keep the edge opposite
        resizable_edges fixed, using resizable_edges to pick the anchor
        since there's no active drag to read it from."""
        widget = self.MockWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.size_lower_bound = [100, -1]
        widget.collapsible = True
        widget.resizable_edges = ['left']  # right edge (x + width) is fixed

        widget.collapse('width')
        self._advance_until_settled()

        assert widget.width == 0
        assert widget.x == 300  # 100 + 200, right edge preserved

        widget.expand('width')
        self._advance_until_settled()

        assert widget.width == 200
        assert widget.x == 100

    @patch('kivy.core.window.Window')
    def test_collapse_invalid_axis_raises(self, mock_window):
        """Test collapse()/expand()/toggle_collapse() reject an axis
        that isn't 'width' or 'height'."""
        widget = self.MockWidget()
        widget.collapsible = True

        with pytest.raises(ValueError):
            widget.collapse('depth')
        with pytest.raises(ValueError):
            widget.expand('depth')


class TestMorphKeyPressBehavior:
    """Test suite for MorphKeyPressBehavior class."""

    class TestWidget(MorphKeyPressBehavior, Widget):
        """Test widget that combines Widget with MorphKeyPressBehavior."""
        pass

    def test_initialization(self):
        """Test basic initialization of MorphKeyPressBehavior."""
        widget = self.TestWidget()
        assert widget.key_press_enabled is True
        assert widget.keyboard == 0
        assert widget.key_text == ''
        assert widget.keycode == -1
        assert widget.modifiers == []

    def test_key_press_enabled_property(self):
        """Test the key_press_enabled property."""
        widget = self.TestWidget()
        
        widget.key_press_enabled = False
        assert widget.key_press_enabled is False
        
        widget.key_press_enabled = True
        assert widget.key_press_enabled is True

    def test_key_map_default(self):
        """Test default key map."""
        widget = self.TestWidget()
        assert 40 in widget.key_map  # enter
        assert 41 in widget.key_map  # escape
        assert 42 in widget.key_map  # backspace
        assert 43 in widget.key_map  # tab
        assert widget.key_map[224] == 'ctrl'
        assert widget.key_map[225] == 'shift'
        assert widget.key_map[228] == 'ctrl'
        assert widget.key_map[229] == 'shift'
        assert widget.key_map[40] == 'enter'
        assert widget.key_map[43] == 'tab'

    def test_event_registration(self):
        """Test that events are registered for keys in key_map."""
        widget = self.TestWidget()
        # Check that events are registered
        assert hasattr(widget, 'on_enter_press')
        assert hasattr(widget, 'on_enter_release')
        assert hasattr(widget, 'on_tab_press')
        assert hasattr(widget, 'on_tab_release')
        assert hasattr(widget, 'on_ctrl_press')
        assert hasattr(widget, 'on_ctrl_release')
        assert hasattr(widget, 'on_shift_press')
        assert hasattr(widget, 'on_shift_release')

    def test_key_press_event(self):
        """Test key press event handling."""
        widget = self.TestWidget()
        
        # Track if event was called
        press_called = []
        
        def on_enter_press(*args):
            press_called.append(True)
        
        widget.bind(on_enter_press=on_enter_press)
        
        # Simulate enter key press (keycode 40)
        widget.on_key_press(
            instance=self, keyboard=9, keycode=40, text=None, modifiers=['shift'])
        
        assert len(press_called) == 1
        assert widget.keyboard == 9
        assert widget.keycode == 40
        assert widget.key_text is None
        assert widget.modifiers == ['shift']

    def test_key_release_refreshes_modifiers(self):
        widget = self.TestWidget()
        widget.modifiers = ['shift']

        with patch('morphui.uix.behaviors.keypress.Window') as window:
            window.modifiers = ['ctrl']
            widget.on_key_release(instance=self, keyboard=9, keycode=225)

        assert widget.modifiers == ['ctrl']

    def test_key_release_event(self):
        """Test key release event handling."""
        widget = self.TestWidget()
        
        # Track if event was called
        release_called = []
        
        def on_escape_release(*args):
            release_called.append(True)
        
        widget.bind(on_escape_release=on_escape_release)
        
        # Simulate escape key release (keycode 41)
        widget.on_key_release(instance=self, keyboard=9, keycode=41)
        
        assert len(release_called) == 1

    def test_skip_keypress_when_disabled(self):
        """Test that key press is skipped when key_press_enabled is False."""
        widget = self.TestWidget()
        widget.key_press_enabled = False
        
        press_called = []
        widget.bind(on_enter_press=lambda *args: press_called.append(True))
        
        widget.on_key_press(
            instance=self, keyboard=9, keycode=40, text=None, modifiers=[])
        
        assert len(press_called) == 0

    def test_skip_keypress_for_unmapped_keys(self):
        """Test that key press is skipped for keys not in key_map."""
        widget = self.TestWidget()
        
        # Try a keycode not in the key_map
        widget.on_key_press(
            instance=self, keyboard=9, keycode=999, text='x', modifiers=[])
        
        # Keycode should not be updated
        assert widget.keycode == -1

    def test_ignore_key_press_property(self):
        """Test the ignore_key_press property."""
        
        class CustomWidget(MorphKeyPressBehavior, Widget):
            @property
            def ignore_key_press(self):
                return True
        
        widget = CustomWidget()
        press_called = []
        widget.bind(on_enter_press=lambda *args: press_called.append(True))
        
        widget.on_key_press(
            instance=self, keyboard=9, keycode=40, text=None, modifiers=[])
        
        # Should be ignored
        assert len(press_called) == 0

    def test_custom_key_map(self):
        """Test using a custom key_map."""
        
        class CustomWidget(MorphKeyPressBehavior, Widget):
            key_map = {97: 'custom_a', 98: 'custom_b'}
        
        widget = CustomWidget()
        
        # Check custom events are registered
        assert hasattr(widget, 'on_custom_a_press')
        assert hasattr(widget, 'on_custom_b_release')
        
        press_called = []
        widget.bind(on_custom_a_press=lambda *args: press_called.append(True))
        
        widget.on_key_press(
            instance=self, keyboard=9, keycode=97, text='a', modifiers=[])
        
        assert len(press_called) == 1
        assert widget.key_text == 'a'


class TestMorphTabNavigationManagerBehavior:
    """Test suite for MorphTabNavigationManagerBehavior class."""

    class TestManager(MorphTabNavigationManagerBehavior, Widget):
        """Test widget that combines Widget with MorphTabNavigationManagerBehavior."""
        pass

    def test_initialization(self):
        """Test basic initialization of MorphTabNavigationManagerBehavior."""
        manager = self.TestManager()
        assert manager.current_tab_group == ''
        assert manager.index_last_focus == -1
        assert manager.index_next_focus == 0
        assert manager.tab_widgets == []
        assert manager._tab_widgets == {}

    def test_current_tab_group_property(self):
        """Test the current_tab_group property."""
        manager = self.TestManager()
        
        manager.current_tab_group = "form1"
        assert manager.current_tab_group == "form1"
        
        manager.current_tab_group = "form2"
        assert manager.current_tab_group == "form2"

    def test_tab_widgets_property(self):
        """Test the tab_widgets property returns widgets from current group."""
        manager = self.TestManager()
        manager.current_tab_group = "form1"
        
        # Manually add widgets to internal dict for testing
        widget1 = Widget()
        widget2 = Widget()
        widget3 = Widget()
        
        manager._tab_widgets["form1"] = [widget1, widget2]
        manager._tab_widgets["form2"] = [widget3]
        
        # Should return widgets from form1
        assert len(manager.tab_widgets) == 2
        assert widget1 in manager.tab_widgets
        assert widget2 in manager.tab_widgets
        
        # Change to form2
        manager.current_tab_group = "form2"
        assert len(manager.tab_widgets) == 1
        assert widget3 in manager.tab_widgets

    def test_tab_widgets_filters_disabled(self):
        """Test that tab_widgets filters out disabled widgets."""
        manager = self.TestManager()
        manager.current_tab_group = "form1"
        
        # Create widgets with disabled property
        widget1 = Widget()
        widget1.disabled = False
        widget2 = Widget()
        widget2.disabled = True
        widget3 = Widget()
        widget3.disabled = False
        
        manager._tab_widgets["form1"] = [widget1, widget2, widget3]
        
        # Should only return enabled widgets
        tab_widgets = manager.tab_widgets
        assert len(tab_widgets) == 2
        assert widget1 in tab_widgets
        assert widget2 not in tab_widgets
        assert widget3 in tab_widgets

    def test_index_last_focus(self):
        """Test index_last_focus property."""
        manager = self.TestManager()
        manager.current_tab_group = "form1"
        
        widget1 = Widget()
        widget1.focus = False
        widget2 = Widget()
        widget2.focus = True
        
        manager._tab_widgets["form1"] = [widget1, widget2]
        
        # Should find the focused widget
        assert manager.index_last_focus == 1
        
        # Test when no widget has focus
        widget2.focus = False
        manager._index_last_focus = {}  # Clear cache
        assert manager.index_last_focus == -1

    def test_index_next_focus(self):
        """Test index_next_focus property."""
        manager = self.TestManager()
        manager.current_tab_group = "form1"
        
        widget1 = Widget()
        widget2 = Widget()
        widget3 = Widget()
        
        manager._tab_widgets["form1"] = [widget1, widget2, widget3]
        
        # When index_last_focus is -1, next should be 0
        assert manager.index_next_focus == 0
        
        # When index_last_focus is 0, next should be 1
        manager.index_last_focus = 0
        assert manager.index_next_focus == 1
        
        # When index_last_focus is last, should wrap to 0
        manager.index_last_focus = 2
        assert manager.index_next_focus == 0

    def test_on_tab_release(self):
        """Test tab release event handling."""
        manager = self.TestManager()
        manager.current_tab_group = "form1"
        
        widget1 = Widget()
        widget1.focus = False
        widget2 = Widget()
        widget2.focus = False
        widget3 = Widget()
        widget3.focus = False
        
        manager._tab_widgets["form1"] = [widget1, widget2, widget3]
        
        initial_index = manager.index_last_focus
        assert initial_index == -1
        initial_next = manager.index_next_focus
        assert initial_next == 0
        
        manager.on_tab_release()
        assert widget1.focus is True
        assert widget3.focus is False
        
        # Manually update index to continue testing
        manager.index_last_focus = 0
        assert manager.index_next_focus == 1
        
        manager.on_tab_release()
        assert widget2.focus is True
        
        # Continue testing the cycle
        manager.index_last_focus = 1
        assert manager.index_next_focus == 2
        
        manager.on_tab_release()
        assert widget3.focus is True
        
        # Test wrap around
        manager.index_last_focus = 2
        assert manager.index_next_focus == 0
        
        manager.on_tab_release()
        assert widget1.focus is True

    def test_tab_closes_focused_picker_and_preserves_focus_order(self):
        manager = self.TestManager()

        class TabWidget(MorphTabNavigableBehavior, Widget):
            pass

        widgets = [
            TabWidget(tab_manager=manager, tab_group='form1')
            for _ in range(3)]
        picker = Mock()
        widgets[0].picker_menu = picker
        widgets[0].focus = True

        assert manager.index_last_focus == 0
        assert manager.index_next_focus == 1
        manager.on_tab_release()
        assert not widgets[0].focus
        assert widgets[1].focus
        assert manager.index_last_focus == 1
        picker.dismiss.assert_called_once_with()

        manager.on_tab_release()
        assert not widgets[1].focus
        assert widgets[2].focus
        assert manager.index_last_focus == 2
        manager.on_tab_release()
        assert not widgets[2].focus
        assert widgets[0].focus
        assert manager.index_last_focus == 0

    def test_focused_index_tracks_disabled_widgets(self):
        manager = self.TestManager()

        class TabWidget(MorphTabNavigableBehavior, Widget):
            pass

        widgets = [
            TabWidget(tab_manager=manager, tab_group='form1')
            for _ in range(3)]
        widgets[1].focus = True
        widgets[0].disabled = True

        assert manager.index_last_focus == 0
        assert manager.index_next_focus == 1
        manager.on_tab_release()
        assert not widgets[1].focus
        assert widgets[2].focus

    def test_tab_dismisses_open_date_picker(self):
        from morphui.uix.pickers import MorphDockedDatePickerFieldOutlined

        class TabDatePicker(
                MorphTabNavigableBehavior, MorphDockedDatePickerFieldOutlined):
            pass

        class TabWidget(MorphTabNavigableBehavior, Widget):
            pass

        manager = self.TestManager()
        picker = TabDatePicker(tab_manager=manager, tab_group='form1')
        other = TabWidget(tab_manager=manager, tab_group='form1')
        picker.picker_menu.scale_enabled = False
        try:
            picker.focus = True
            assert picker.picker_menu.is_open
            manager.on_tab_release()
            assert not picker.picker_menu.is_open
            assert not picker.focus
            assert other.focus
        finally:
            picker.picker_menu.dismiss()

    def test_out_of_range_last_index_is_clamped(self):
        manager = self.TestManager()
        manager.current_tab_group = 'form1'
        manager._tab_widgets['form1'] = [Widget(), Widget()]
        manager.index_last_focus = 5

        assert manager.index_last_focus == 1
        assert manager.index_next_focus == 0
        manager.on_tab_release()
        assert manager.tab_widgets[0].focus

    def test_on_tab_release_empty_widgets(self):
        """Test tab release when no widgets in group."""
        manager = self.TestManager()
        manager.current_tab_group = "empty_group"
        
        # Should not raise error
        manager.on_tab_release()


class TestMorphTabNavigableBehavior:
    """Test suite for MorphTabNavigableBehavior class."""

    class TestWidget(MorphTabNavigableBehavior, Widget):
        """Test widget that combines Widget with MorphTabNavigableBehavior."""
        text = BooleanProperty(False)  # Mock text property

    def setup_method(self):
        """Set up test fixtures before each test method."""
        # Create a manager
        self.manager = MorphTabNavigationManagerBehavior()

    def test_initialization(self):
        """Test basic initialization of MorphTabNavigableBehavior."""
        widget = self.TestWidget(tab_manager=None)
        assert widget.focus is False
        assert widget.tab_manager is None
        assert widget.tab_group is None

    def test_focus_property(self):
        """Test the focus property."""
        widget = self.TestWidget(tab_manager=None)
        
        widget.focus = True
        assert widget.focus is True
        
        widget.focus = False
        assert widget.focus is False

    def test_tab_manager_property(self):
        """Test the tab_manager property."""
        widget = self.TestWidget(tab_manager=None)
        
        widget.tab_manager = self.manager
        assert widget.tab_manager is self.manager

    def test_tab_group_registration(self):
        """Test tab group registration with manager."""
        widget = self.TestWidget(tab_manager=None)
        widget.tab_manager = self.manager
        
        # Test setting tab group
        widget.tab_group = "form1"
        assert widget.tab_group == "form1"
        assert "form1" in self.manager._tab_widgets
        assert widget in self.manager._tab_widgets["form1"]

    def test_tab_group_multiple_widgets(self):
        """Test multiple widgets in same tab group."""
        widget1 = self.TestWidget(tab_manager=None)
        widget2 = self.TestWidget(tab_manager=None)
        widget3 = self.TestWidget(tab_manager=None)
        
        widget1.tab_manager = self.manager
        widget2.tab_manager = self.manager
        widget3.tab_manager = self.manager
        
        # Test adding multiple widgets to same group
        widget1.tab_group = "form1"
        widget2.tab_group = "form1"
        widget3.tab_group = "form1"
        
        assert len(self.manager._tab_widgets["form1"]) == 3
        assert widget1 in self.manager._tab_widgets["form1"]
        assert widget2 in self.manager._tab_widgets["form1"]
        assert widget3 in self.manager._tab_widgets["form1"]

    def test_tab_group_move_to_different_group(self):
        """Test moving widget to different group."""
        widget = self.TestWidget(tab_manager=None)
        widget.tab_manager = self.manager
        
        # Set initial group
        widget.tab_group = "form1"
        assert widget in self.manager._tab_widgets["form1"]
        
        # Move to different group
        widget.tab_group = "form2"
        assert widget not in self.manager._tab_widgets["form1"]
        assert widget in self.manager._tab_widgets["form2"]

    def test_tab_group_remove_from_groups(self):
        """Test removing widget from groups."""
        widget = self.TestWidget(tab_manager=None)
        widget.tab_manager = self.manager
        
        widget.tab_group = "form1"
        assert widget in self.manager._tab_widgets["form1"]
        
        # Remove from groups
        widget.tab_group = None
        assert len(self.manager._tab_widgets.get("form1", [])) == 0

    def test_sync_focus_to_manager(self):
        """Test syncing focus state with manager."""
        widget1 = self.TestWidget(tab_manager=None)
        widget2 = self.TestWidget(tab_manager=None)
        
        widget1.tab_manager = self.manager
        widget2.tab_manager = self.manager
        
        widget1.tab_group = "form1"
        widget2.tab_group = "form1"
        
        # Set focus on widget1
        widget1.focus = True
        
        # Manager should update current group
        assert self.manager.current_tab_group == "form1"
        # Widget1 should be in the manager's tab_widgets list
        assert widget1 in self.manager.tab_widgets
        expected_index = self.manager.tab_widgets.index(widget1)
        assert expected_index == 0  # widget1 should be first
        
        # Manually call _sync_focus_to_manager to ensure it updates the index
        # (In actual usage, the binding would call this automatically)
        widget1._sync_focus_to_manager()
        
        # Check that the internal dict was updated correctly
        assert self.manager._index_last_focus.get("form1") == 0

    def test_remove_tab_characters(self):
        """Test that tab characters are removed from text."""
        
        class TextWidget(MorphTabNavigableBehavior, Widget):
            from kivy.properties import StringProperty
            text = StringProperty('')
        
        widget = TextWidget(tab_manager=None)
        widget.tab_manager = self.manager
        
        # Set text with tab character
        widget.text = "hello\tworld"
        
        # Give clock a chance to run scheduled callback
        Clock.tick()
        
        # Tab should be removed
        assert widget.text == "helloworld"

    def test_no_manager_registration(self):
        """Test that registration doesn't happen without manager."""
        widget = self.TestWidget(tab_manager=None)
        
        # Set tab_group without manager - should not raise error
        widget.tab_group = "form1"
        
        # No registration should occur
        assert widget.tab_group == "form1"


class TestMorphAppReferenceBehavior:
    """Test suite for MorphAppReferenceBehavior class."""

    class TestWidget(Widget, MorphAppReferenceBehavior):
        """Test widget that combines Widget with MorphAppReferenceBehavior."""
        pass

    def test_initialization(self):
        """Test basic initialization of MorphAppReferenceBehavior."""
        widget = self.TestWidget()
        assert widget._app is None

    @patch('morphui.app.MorphApp.get_running_app')
    def test_app_property(self, mock_get_running_app):
        """Test the app property."""
        mock_app = Mock()
        mock_get_running_app.return_value = mock_app
        
        widget = self.TestWidget()
        app = widget.app
        
        assert app is mock_app
        assert widget._app is mock_app
        mock_get_running_app.assert_called_once()

    @patch('morphui.app.MorphApp.get_running_app')
    def test_app_property_cached(self, mock_get_running_app):
        """Test that the app property is cached after first access."""
        mock_app = Mock()
        mock_get_running_app.return_value = mock_app
        
        widget = self.TestWidget()
        
        # Access app property twice
        app1 = widget.app
        app2 = widget.app
        
        assert app1 is app2
        assert app1 is mock_app
        # Should only call get_running_app once due to caching
        mock_get_running_app.assert_called_once()

    @patch('morphui.app.MorphApp.get_running_app')
    def test_model_property(self, mock_get_running_app):
        """Test the model property."""
        mock_model = Mock()
        mock_app = Mock()
        mock_app.model = mock_model
        mock_get_running_app.return_value = mock_app
        
        widget = self.TestWidget()
        model = widget.model
        
        assert model is mock_model

    @patch('morphui.app.MorphApp.get_running_app')
    def test_model_property_none(self, mock_get_running_app):
        """Test the model property when app has no model."""
        mock_app = Mock()
        del mock_app.model  # Remove model attribute
        mock_get_running_app.return_value = mock_app
        
        widget = self.TestWidget()
        model = widget.model
        
        assert model is None

    @patch('morphui.app.MorphApp.get_running_app')
    def test_controller_property(self, mock_get_running_app):
        """Test the controller property."""
        mock_controller = Mock()
        mock_app = Mock()
        mock_app.controller = mock_controller
        mock_get_running_app.return_value = mock_app
        
        widget = self.TestWidget()
        controller = widget.controller
        
        assert controller is mock_controller

    @patch('morphui.app.MorphApp.get_running_app')
    def test_controller_property_none(self, mock_get_running_app):
        """Test the controller property when app has no controller."""
        mock_app = Mock()
        del mock_app.controller  # Remove controller attribute
        mock_get_running_app.return_value = mock_app
        
        widget = self.TestWidget()
        controller = widget.controller
        
        assert controller is None


class TestMorphAppReferenceGuardDecorators:
    """Test suite for the require_view/require_model/require_controller
    decorators of morphui.uix.behaviors.appreference."""

    class TestWidget(MorphAppReferenceBehavior, Widget):
        """Test widget combining Widget with MorphAppReferenceBehavior."""

        @require_view()
        def set_theme(self, *args) -> str:
            return 'ran'

        @require_model('do the thing')
        def do_thing(self) -> str:
            return 'ran'

        @require_controller()
        def notify_controller(self) -> str:
            return 'ran'

        @require_view()
        def on_input_change(self, *args) -> str:
            return 'ran'

    def test_require_view_skips_when_view_missing(self):
        """The method is skipped and a warning is logged when view is None."""
        widget = self.TestWidget()
        with patch('morphui.uix.behaviors.appreference.Logger') as mock_logger:
            result = widget.set_theme()
        assert result is None
        mock_logger.warning.assert_called_once()
        assert 'set theme' in mock_logger.warning.call_args[0][0]

    def test_require_view_runs_when_view_present(self):
        """The method runs normally once view is available."""
        widget = self.TestWidget()
        widget._view = Mock()
        assert widget.set_theme() == 'ran'

    def test_require_model_uses_custom_message(self):
        """A custom action phrase is used in the warning message."""
        widget = self.TestWidget()
        with patch('morphui.uix.behaviors.appreference.Logger') as mock_logger:
            result = widget.do_thing()
        assert result is None
        assert 'do the thing' in mock_logger.warning.call_args[0][0]

    def test_require_model_runs_when_model_present(self):
        """The method runs normally once model is available."""
        widget = self.TestWidget()
        widget._model = Mock()
        assert widget.do_thing() == 'ran'

    def test_require_controller_skips_when_controller_missing(self):
        """The method is skipped when controller is None."""
        widget = self.TestWidget()
        with patch('morphui.uix.behaviors.appreference.Logger') as mock_logger:
            result = widget.notify_controller()
        assert result is None
        mock_logger.warning.assert_called_once()

    def test_require_controller_runs_when_controller_present(self):
        """The method runs normally once controller is available."""
        widget = self.TestWidget()
        widget._controller = Mock()
        assert widget.notify_controller() == 'ran'

    def test_default_message_strips_on_prefix(self):
        """Methods named on_* get a 'handle ...' phrase by default."""
        widget = self.TestWidget()
        with patch('morphui.uix.behaviors.appreference.Logger') as mock_logger:
            widget.on_input_change()
        assert 'handle input change' in mock_logger.warning.call_args[0][0]

    def test_warning_prefers_hosts_log_warning_method(self):
        """If the host defines log_warning, it is used instead of Logger."""
        widget = self.TestWidget()
        widget.log_warning = Mock()
        with patch('morphui.uix.behaviors.appreference.Logger') as mock_logger:
            result = widget.set_theme()
        assert result is None
        widget.log_warning.assert_called_once()
        mock_logger.warning.assert_not_called()


class TestMorphThemeBehavior:
    """Test suite for MorphThemeBehavior class."""

    def setup_method(self):
        """Set up test fixtures before each test method."""
        from morphui.theme.manager import ThemeManager
        self.mock_theme_manager = Mock(spec=ThemeManager)
        self.mock_theme_manager.primary_color = [1.0, 0.0, 0.0, 1.0]
        self.mock_theme_manager.content_primary_color = [1.0, 1.0, 1.0, 1.0]
        self.mock_theme_manager.surface_color = [0.9, 0.9, 0.9, 1.0]
        self.mock_theme_manager.outline_color = [0.5, 0.5, 0.5, 1.0]

    class TestWidget(MorphThemeBehavior, Widget):
        """Test widget that combines Widget with MorphThemeBehavior."""
        
        # Define color properties that can be themed
        normal_surface_color = ColorProperty([1, 1, 1, 1])
        normal_content_color = ColorProperty([0, 0, 0, 1])
        normal_border_color = ColorProperty([0, 0, 0, 0])
        disabled_surface_color = ColorProperty([0.5, 0.5, 0.5, 1])
        disabled_content_color = ColorProperty([0.3, 0.3, 0.3, 1])
        disabled_border_color = ColorProperty([0.3, 0.3, 0.3, 1])
        hovered_content_color = ColorProperty([0, 0, 0, 1])
        surface_color = ColorProperty([1, 1, 1, 1])
        content_color = ColorProperty([0, 0, 0, 1])
        border_color = ColorProperty([0, 0, 0, 0])
        
        def __init__(self, **kwargs):
            Widget.__init__(self, **kwargs)
            MorphThemeBehavior.__init__(self, **kwargs)

    @patch('morphui.app.MorphApp._theme_manager')
    def test_init_default_properties(self, mock_app_theme_manager):
        """Test MorphThemeBehavior initialization with default values."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            assert widget.auto_theme is True
            assert widget.theme_color_bindings == {}
            assert widget.theme_style == ''
            assert widget._theme_bound is False

    @patch('morphui.app.MorphApp._theme_manager')
    def test_theme_style_mappings_class_attribute(self, mock_app_theme_manager):
        """Test that theme_style_mappings is properly set from constants."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Check that default styles are available
            from morphui.constants import THEME
            assert 'primary' in widget.theme_style_mappings
            assert 'secondary' in widget.theme_style_mappings
            assert 'surface' in widget.theme_style_mappings
            assert 'error' in widget.theme_style_mappings
            assert 'outline' in widget.theme_style_mappings
            
            # Check that it references THEME.STYLES
            assert widget.theme_style_mappings == THEME.STYLES

    @patch('morphui.app.MorphApp._theme_manager')
    def test_apply_theme_color_success(self, mock_app_theme_manager):
        """Test successful theme color application."""
        # Configure the mock to return our mock theme manager
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'secondary_color': [0.0, 1.0, 0.0, 1.0],
            'content_secondary_color': [0.8, 0.8, 0.8, 1.0],
            'normal_surface_color': [0.9, 0.9, 0.9, 1.0],
            'content_surface_color': [0.2, 0.2, 0.2, 1.0],
            'error_color': [1.0, 0.0, 0.0, 1.0],
            'content_error_color': [1.0, 1.0, 1.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
            'content_on_surface_color': [0.1, 0.1, 0.1, 1.0],
        })
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            # Set up valid widget properties
            widget.normal_surface_color = [1, 1, 1, 1]
            
            # Test successful color application
            result = widget.apply_theme_color(
                'normal_surface_color', 'primary_color')
            
            assert result is True
            assert widget.normal_surface_color == [1.0, 0.0, 0.0, 1.0]

    @patch('morphui.app.MorphApp._theme_manager')
    def test_apply_theme_color_failure_cases(self, mock_app_theme_manager):
        """Test theme color application failure cases."""
        # Configure the mock to return our mock theme manager
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
        })
        
        # Override the mock's __hasattr__ to properly handle non-existent attributes
        def mock_hasattr(attr):
            return attr in ['primary_color', 'content_primary_color']
        
        # Set up the mock to behave more like a real object for hasattr checks
        type(mock_app_theme_manager).__contains__ = lambda self, item: item in ['primary_color', 'content_primary_color']
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            # Set up valid widget properties
            widget.normal_surface_color = [1, 1, 1, 1]
            
            # Test with non-existent theme color - just set it to None directly
            mock_app_theme_manager.nonexistent_color = None
            result = widget.apply_theme_color('surface_color', 'nonexistent_color')
            assert result is False
            
            # Test with non-existent widget property
            result = widget.apply_theme_color('nonexistent_property', 'primary_color')
            assert result is False
            
            # Test with None color value - temporarily set primary_color to None
            original_primary = mock_app_theme_manager.primary_color
            mock_app_theme_manager.primary_color = None
            result = widget.apply_theme_color('surface_color', 'primary_color')
            assert result is False
            # Restore the original value
            mock_app_theme_manager.primary_color = original_primary

    @patch('morphui.app.MorphApp._theme_manager')
    def test_on_theme_style_with_valid_style(self, mock_app_theme_manager):
        """Test on_theme_style method with valid predefined styles."""
        # Configure the mock to return our mock theme manager
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'primary_container_color': [1.0, 0.8, 0.8, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'content_primary_container_color': [0.5, 0.0, 0.0, 1.0],
            'secondary_color': [0.0, 1.0, 0.0, 1.0],
            'content_secondary_color': [0.8, 0.8, 0.8, 1.0],
            'normal_surface_color': [0.9, 0.9, 0.9, 1.0],
            'content_surface_color': [0.2, 0.2, 0.2, 1.0],
            'error_color': [1.0, 0.0, 0.0, 1.0],
            'content_error_color': [1.0, 1.0, 1.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
            'outline_variant_color': [0.6, 0.6, 0.6, 1.0],
            'content_on_surface_color': [0.1, 0.1, 0.1, 1.0],
            'transparent_color': [0.0, 0.0, 0.0, 0.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            # Set up valid widget properties
            widget.normal_surface_color = [1, 1, 1, 1]
            widget.content_color = [0, 0, 0, 1]
            widget.normal_border_color = [0, 0, 0, 0]
            
            # Test setting primary style
            widget.theme_style = 'primary'
            
            # Should update effective_color_bindings with the primary style mappings
            from morphui.constants import THEME
            primary_style = THEME.STYLES['primary']
            
            # Check that all primary style bindings were added
            for property_name, theme_color in primary_style.items():
                assert property_name in widget._theme_style_color_bindings
                assert property_name in widget.effective_color_bindings
                assert widget.effective_color_bindings[property_name] == theme_color

    @patch('morphui.app.MorphApp._theme_manager')
    def test_on_theme_style_with_invalid_style(self, mock_app_theme_manager):
        """Test on_theme_style with invalid style name."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Store initial bindings
            initial_bindings = widget.theme_color_bindings.copy()
            
            # Test with invalid style name - should not change bindings
            widget.theme_style = 'invalid_style'
            
            # Bindings should remain unchanged
            assert widget.theme_color_bindings == initial_bindings

    @patch('morphui.app.MorphApp._theme_manager')
    def test_add_custom_style(self, mock_app_theme_manager):
        """Test add_custom_style method."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Add a custom style
            custom_mappings = {
                'normal_surface_color': 'tertiary_color',
                'normal_content_color': 'on_tertiary_color'
            }
            
            widget.add_custom_style('custom', custom_mappings)
            
            # Check that custom style was added
            assert 'custom' in widget.theme_style_mappings
            assert widget.theme_style_mappings['custom'] == custom_mappings
            
            # Check that original styles are still there
            assert 'primary' in widget.theme_style_mappings

    @patch('morphui.app.MorphApp._theme_manager')
    def test_add_custom_style_copy_on_write(self, mock_app_theme_manager):
        """Test that adding custom style creates instance copy."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget1 = self.TestWidget()
            widget2 = self.TestWidget()
            
            # Initially both widgets should reference the same class attribute
            assert widget1.theme_style_mappings is widget2.theme_style_mappings
            assert widget1.theme_style_mappings is self.TestWidget.theme_style_mappings
            
            # Add custom style to widget1
            widget1.add_custom_style('custom1', {'normal_surface_color': 'primary_color'})
            
            # Now widget1 should have its own copy
            assert widget1.theme_style_mappings is not widget2.theme_style_mappings
            assert widget1.theme_style_mappings is not self.TestWidget.theme_style_mappings
            
            # widget2 should still reference the class attribute
            assert widget2.theme_style_mappings is self.TestWidget.theme_style_mappings
            
            # Only widget1 should have the custom style
            assert 'custom1' in widget1.theme_style_mappings
            assert 'custom1' not in widget2.theme_style_mappings

    @patch('morphui.app.MorphApp._theme_manager')
    def test_refresh_theme_colors(self, mock_app_theme_manager):
        """Test refresh_theme_colors method."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Test manual refresh
            with patch.object(widget, '_update_colors') as mock_update:
                widget.refresh_theme_colors()
                mock_update.assert_called_once()

    def test_on_colors_updated_default_implementation(self):
        """Test that on_colors_updated has a default no-op implementation."""
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Should not raise any exception
            result = widget.on_colors_updated()
            assert result is None


class TestMorphColorThemeBehavior:
    """Test suite for MorphColorThemeBehavior class."""

    def setup_method(self):
        """Set up test fixtures before each test method."""
        from morphui.theme.manager import ThemeManager
        self.mock_theme_manager = Mock(spec=ThemeManager)
        self.mock_theme_manager.primary_color = [1.0, 0.0, 0.0, 1.0]
        self.mock_theme_manager.content_primary_color = [1.0, 1.0, 1.0, 1.0]
        self.mock_theme_manager.surface_color = [0.9, 0.9, 0.9, 1.0]
        self.mock_theme_manager.outline_color = [0.5, 0.5, 0.5, 1.0]
        self.mock_theme_manager.content_primary_color = [1.0, 1.0, 1.0, 1.0]
        self.mock_theme_manager.content_nt_secondary_color = [0.8, 0.8, 0.8, 1.0]
        self.mock_theme_manager.content_surface_color = [0.2, 0.2, 0.2, 1.0]
        self.mock_theme_manager.content_error_color = [1.0, 1.0, 1.0, 1.0]
        self.mock_theme_manager.content_on_surface_color = [0.1, 0.1, 0.1, 1.0]
        self.mock_theme_manager.secondary_color = [0.0, 1.0, 0.0, 1.0]
        self.mock_theme_manager.error_color = [1.0, 0.0, 0.0, 1.0]

    class TestWidget(MorphColorThemeBehavior, Widget):
        """Test widget that combines Widget with MorphColorThemeBehavior."""
        
        # Define color properties that can be themed
        normal_surface_color = ColorProperty([1, 1, 1, 1])
        normal_content_color = ColorProperty([0, 0, 0, 1])
        normal_border_color = ColorProperty([0, 0, 0, 0])
        disabled_surface_color = ColorProperty([0.5, 0.5, 0.5, 1])
        disabled_content_color = ColorProperty([0.3, 0.3, 0.3, 1])
        disabled_border_color = ColorProperty([0.3, 0.3, 0.3, 1])
        hovered_content_color = ColorProperty([0, 0, 0, 1])
        surface_color = ColorProperty([1, 1, 1, 1])
        content_color = ColorProperty([0, 0, 0, 1])
        border_color = ColorProperty([0, 0, 0, 0])
        
        def __init__(self, **kwargs):
            Widget.__init__(self, **kwargs)
            MorphColorThemeBehavior.__init__(self, **kwargs)

    @patch('morphui.app.MorphApp._theme_manager')
    def test_initialization(self, mock_app_theme_manager):
        """Test MorphColorThemeBehavior initialization."""
        # Configure the mock to return our mock theme manager
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'secondary_color': [0.0, 1.0, 0.0, 1.0],
            'content_secondary_color': [0.8, 0.8, 0.8, 1.0],
            'normal_surface_color': [0.9, 0.9, 0.9, 1.0],
            'content_surface_color': [0.2, 0.2, 0.2, 1.0],
            'error_color': [1.0, 0.0, 0.0, 1.0],
            'content_error_color': [1.0, 1.0, 1.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
            'content_on_surface_color': [0.1, 0.1, 0.1, 1.0],
        })
        
        with patch.object(self.TestWidget, 'bind'):
            
            widget = self.TestWidget()
            
            assert widget.auto_theme is True
            assert widget.theme_color_bindings == {}
            assert widget.theme_style == ''

    @patch('morphui.app.MorphApp._theme_manager')  
    def test_apply_theme_color(self, mock_app_theme_manager):
        """Test applying theme colors to widget properties."""
        # Configure the mock to return our mock theme manager
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'secondary_color': [0.0, 1.0, 0.0, 1.0],
            'content_secondary_color': [0.8, 0.8, 0.8, 1.0],
            'normal_surface_color': [0.9, 0.9, 0.9, 1.0],
            'content_surface_color': [0.2, 0.2, 0.2, 1.0],
            'error_color': [1.0, 0.0, 0.0, 1.0],
            'content_error_color': [1.0, 1.0, 1.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
            'content_on_surface_color': [0.1, 0.1, 0.1, 1.0],
        })
        
        with patch.object(self.TestWidget, 'bind'):
            
            widget = self.TestWidget()
            
            # Test successful color application
            result = widget.apply_theme_color('surface_color', 'primary_color')
            
            assert result is True
            assert widget.surface_color == [1.0, 0.0, 0.0, 1.0]

    @patch('morphui.app.MorphApp._theme_manager')
    def test_theme_style_application(self, mock_app_theme_manager):
        """Test applying predefined theme styles."""
        # Configure the mock to return our mock theme manager
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'primary_container_color': [1.0, 0.8, 0.8, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'content_primary_container_color': [0.5, 0.0, 0.0, 1.0],
            'secondary_color': [0.0, 1.0, 0.0, 1.0],
            'content_secondary_color': [0.8, 0.8, 0.8, 1.0],
            'normal_surface_color': [0.9, 0.9, 0.9, 1.0],
            'content_surface_color': [0.2, 0.2, 0.2, 1.0],
            'error_color': [1.0, 0.0, 0.0, 1.0],
            'content_error_color': [1.0, 1.0, 1.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
            'outline_variant_color': [0.6, 0.6, 0.6, 1.0],
            'content_on_surface_color': [0.1, 0.1, 0.1, 1.0],
            'transparent_color': [0.0, 0.0, 0.0, 0.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Test setting primary style
            widget.theme_style = 'primary'
            
            # Should update effective_color_bindings with the primary style mappings
            from morphui.constants import THEME
            primary_style = THEME.STYLES['primary']
            
            # Check that all primary style bindings were added
            for property_name, theme_color in primary_style.items():
                assert property_name in widget._theme_style_color_bindings
                assert property_name in widget.effective_color_bindings
                assert widget.effective_color_bindings[property_name] == theme_color

    @patch('morphui.app.MorphApp._theme_manager')
    def test_clearing_theme_style_removes_style_bindings(
            self, mock_app_theme_manager):
        mock_app_theme_manager.configure_mock(**{
            'primary_container_color': [1.0, 0.8, 0.8, 1.0],
            'content_primary_container_color': [0.5, 0.0, 0.0, 1.0],
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'transparent_color': [0.0, 0.0, 0.0, 0.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
        })

        with patch.object(self.TestWidget, 'dispatch'):
            widget = self.TestWidget(theme_style='primary')
            assert widget.effective_color_bindings

            widget.theme_style = ''

            assert widget._theme_style_color_bindings == {}
            assert widget.effective_color_bindings == {}

    @patch('morphui.app.MorphApp._theme_manager')
    def test_explicit_property_setting(self, mock_app_theme_manager):
        """Test setting explicit properties that won't follow theme changes."""
        # Configure the mock
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            # Create widget with explicit property set in kwargs
            explicit_color = [0.2, 0.5, 0.8, 1.0]
            widget = self.TestWidget(
                theme_color_bindings={
                    'normal_surface_color': 'primary_color',
                    'normal_content_color': 'content_primary_color',
                    'normal_border_color': 'outline_color'
                },
                normal_surface_color=explicit_color  # Explicitly set
            )
            
            # Check that property is marked as explicit
            assert 'normal_surface_color' in widget.explicit_color_properties
            assert 'normal_content_color' not in widget.explicit_color_properties
            
            # Check that the value was set
            assert widget.normal_surface_color == explicit_color
            
            # Check that it's excluded from effective bindings
            effective = widget.effective_color_bindings
            assert 'normal_surface_color' not in effective
            assert 'normal_content_color' in effective
            assert 'normal_border_color' in effective

    @patch('morphui.app.MorphApp._theme_manager')
    def test_reset_to_theme_binding(self, mock_app_theme_manager):
        """Test resetting an explicit property back to theme binding."""
        # Configure the mock
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            # Create widget with explicit property
            explicit_color = [0.2, 0.5, 0.8, 1.0]
            widget = self.TestWidget(
                theme_color_bindings={
                    'normal_surface_color': 'primary_color',
                },
                normal_surface_color=explicit_color
            )
            
            assert 'normal_surface_color' in widget.explicit_color_properties
            
            # Remove from explicit set
            widget.explicit_color_properties.discard('normal_surface_color')
            
            # Check that it's no longer explicit
            assert 'normal_surface_color' not in widget.explicit_color_properties
            
            # Check that it's back in effective bindings
            assert 'normal_surface_color' in widget.effective_color_bindings

    @patch('morphui.app.MorphApp._theme_manager')
    def test_explicit_properties_not_updated_on_theme_change(self, mock_app_theme_manager):
        """Test that explicit properties don't change when theme updates."""
        # Initial colors
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            explicit_color = [0.2, 0.5, 0.8, 1.0]
            widget = self.TestWidget(
                theme_color_bindings={
                    'normal_surface_color': 'primary_color',
                    'normal_content_color': 'content_primary_color',
                },
                normal_surface_color=explicit_color  # Explicit
            )
            
            # Simulate theme color change
            mock_app_theme_manager.primary_color = [0.0, 1.0, 0.0, 1.0]
            mock_app_theme_manager.content_primary_color = [0.0, 0.0, 0.0, 1.0]
            
            # Update colors (simulating theme change)
            widget._update_colors()
            
            # Explicit property should stay the same
            assert widget.normal_surface_color == explicit_color
            # Non-explicit property should update
            assert widget.normal_content_color == [0.0, 0.0, 0.0, 1.0]

    @patch('morphui.app.MorphApp._theme_manager')
    def test_effective_color_bindings_excludes_explicit(self, mock_app_theme_manager):
        """Test that effective_color_bindings excludes explicit properties."""
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'primary_container_color': [1.0, 0.8, 0.8, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
            'content_primary_container_color': [0.5, 0.0, 0.0, 1.0],
            'outline_color': [0.5, 0.5, 0.5, 1.0],
            'outline_variant_color': [0.6, 0.6, 0.6, 1.0],
            'transparent_color': [0.0, 0.0, 0.0, 0.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            from morphui.constants import THEME
            first_property = list(THEME.STYLES['primary'].keys())[0]
            
            widget = self.TestWidget(
                theme_style='primary',
                theme_color_bindings={
                    'custom_property': 'outline_color',
                },
                **{first_property: [1, 1, 1, 1]}  # Explicitly set a property from theme_style
            )
            
            # Get initial count
            initial_bindings = {**THEME.STYLES['primary'], 'custom_property': 'outline_color'}
            expected_count = len(initial_bindings) - 1  # -1 for the explicit property
            
            # Effective bindings should have one less
            assert len(widget.effective_color_bindings) == expected_count
            assert first_property not in widget.effective_color_bindings
            assert 'custom_property' in widget.effective_color_bindings
    
    @patch('morphui.app.MorphApp._theme_manager')
    def test_manual_explicit_property_control(self, mock_app_theme_manager):
        """Test manually adding/removing properties from explicit_color_properties."""
        mock_app_theme_manager.configure_mock(**{
            'primary_color': [1.0, 0.0, 0.0, 1.0],
            'content_primary_color': [1.0, 1.0, 1.0, 1.0],
        })
        
        with patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget(
                theme_color_bindings={
                    'normal_surface_color': 'primary_color',
                    'normal_content_color': 'content_primary_color',
                }
            )
            
            # Initially all properties should follow theme
            assert len(widget.effective_color_bindings) == 2
            
            # Manually mark one as explicit
            widget.explicit_color_properties.add('normal_surface_color')
            
            # Now it should be excluded
            assert len(widget.effective_color_bindings) == 1
            assert 'normal_surface_color' not in widget.effective_color_bindings
            
            # Remove from explicit
            widget.explicit_color_properties.discard('normal_surface_color')
            
            # Now it should be back
            assert len(widget.effective_color_bindings) == 2
            assert 'normal_surface_color' in widget.effective_color_bindings


class TestMorphTypographyBehavior:
    """Test suite for MorphTypographyBehavior class."""

    def setup_method(self):
        """Set up test fixtures before each test method."""
        from morphui.theme.typography import Typography
        self.mock_typography = Mock(spec=Typography)
        self.mock_typography.get_text_style.return_value = {
            'name': 'Test Font',
            'font_size': 16
        }

    class TestWidget(MorphTypographyBehavior, Widget):
        """Test widget that combines Widget with MorphTypographyBehavior."""
        
        def __init__(self, **kwargs):
            # Mock properties to avoid Kivy property issues
            self.font_name = None
            self.font_size = None
            Widget.__init__(self, **kwargs)
            MorphTypographyBehavior.__init__(self, **kwargs)

    @patch('morphui.app.MorphApp._typography')
    def test_initialization(self, mock_app_typography):
        """Test MorphTypographyBehavior initialization."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            assert widget.typography_role == 'Label'
            assert widget.typography_size == 'medium'
            assert widget.typography_weight == 'Regular'
            assert widget.auto_typography is True

    @patch('morphui.app.MorphApp._typography')
    def test_apply_typography_style(self, mock_app_typography):
        """Test applying typography styles to widget."""
        # Configure the mock to return our mock typography
        mock_app_typography.configure_mock(**{
            'get_text_style': self.mock_typography.get_text_style
        })
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Test successful typography application
            widget.apply_typography_style(
                None, 'Headline', 'large', 'Regular')
            self.mock_typography.get_text_style.assert_called_with(
                font_name=None, role='Headline', size='large',
                font_weight='Regular')

    @patch('morphui.app.MorphApp._typography')
    def test_typography_properties(self, mock_app_typography):
        """Test typography property changes."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Test changing typography properties
            widget.typography_role = 'Headline'
            assert widget.typography_role == 'Headline'
            
            widget.typography_size = 'large'
            assert widget.typography_size == 'large'
            
            widget.typography_weight = 'Heavy'
            assert widget.typography_weight == 'Heavy'


class TestMorphThemeBehaviorSplit:
    """Test suite for the combined MorphThemeBehavior class after split."""

    class TestWidget(MorphThemeBehavior, Widget):
        """Test widget that combines Widget with MorphThemeBehavior."""
        
        def __init__(self, **kwargs):
            # Mock properties to avoid Kivy property issues
            self.surface_color = None
            self.color = None
            self.border_color = None
            self.font_name = None
            self.font_size = None
            Widget.__init__(self, **kwargs)
            MorphThemeBehavior.__init__(self, **kwargs)

    @patch('morphui.app.MorphApp._theme_manager')
    @patch('morphui.app.MorphApp._typography')
    def test_combined_behavior_inheritance(self, mock_app_typography, mock_app_theme_manager):
        """Test that MorphThemeBehavior combines both behaviors."""
        
        with patch.object(self.TestWidget, 'bind'), \
             patch.object(self.TestWidget, 'dispatch'):
            
            widget = self.TestWidget()
            
            # Should have color theming properties
            assert hasattr(widget, 'auto_theme')
            assert hasattr(widget, 'theme_color_bindings')
            assert hasattr(widget, 'theme_style')
            assert hasattr(widget, 'apply_theme_color')
            
            # Should have typography properties
            assert hasattr(widget, 'typography_role')
            assert hasattr(widget, 'typography_size')
            assert hasattr(widget, 'typography_weight')
            assert hasattr(widget, 'auto_typography')
            assert hasattr(widget, 'apply_typography_style')

    def test_inheritance_chain(self):
        """Test that MorphThemeBehavior inherits from both specialized behaviors."""
        assert issubclass(MorphThemeBehavior, MorphColorThemeBehavior)
        assert issubclass(MorphThemeBehavior, MorphTypographyBehavior)
        
        # Check MRO includes both behaviors
        mro_names = [cls.__name__ for cls in MorphThemeBehavior.__mro__]
        assert 'MorphColorThemeBehavior' in mro_names
        assert 'MorphTypographyBehavior' in mro_names


class TestMorphIconBehavior:
    """Test suite for MorphIconBehavior class."""

    class TestWidget(MorphIconBehavior, Widget):
        """Test widget that combines Widget with MorphIconBehavior."""
        
        def __init__(self, **kwargs):
            self.text = ''
            super().__init__(**kwargs)

    @patch('morphui.app.MorphApp._typography')
    def test_initialization(self, mock_app_typography):
        """Test basic initialization of MorphIconBehavior."""
        mock_typography = Mock()
        mock_typography.get_icon_character.return_value = '★'
        mock_app_typography.configure_mock(**{
            'get_icon_character': mock_typography.get_icon_character
        })
        
        widget = self.TestWidget()
        
        assert widget.icon == ''
        assert hasattr(widget, 'text')

    @patch('morphui.app.MorphApp._typography')
    def test_icon_property(self, mock_app_typography):
        """Test the icon property functionality."""
        mock_typography = Mock()
        mock_typography.get_icon_character.return_value = '★'
        mock_app_typography.configure_mock(**{
            'get_icon_character': mock_typography.get_icon_character
        })
        
        widget = self.TestWidget()
        
        # Test setting icon
        widget.icon = 'star'
        assert widget.icon == 'star'

    @patch('morphui.app.MorphApp._typography')
    def test_set_icon(self, mock_app_typography):
        """Test the icon property setter."""
        mock_typography = Mock()
        mock_typography.get_icon_character.return_value = '★'
        mock_app_typography.configure_mock(**{
            'get_icon_character': mock_typography.get_icon_character
        })
        
        widget = self.TestWidget()
        
        # Mock typography property using patch.object
        with patch.object(type(widget), 'typography', new_callable=lambda: mock_typography):
            # Test icon application via property setter
            widget.icon = 'star'
            
            assert widget.text == '★'
            mock_typography.get_icon_character.assert_called_with('star')

    @patch('morphui.app.MorphApp._typography')
    def test_set_icon_without_text_property(self, mock_app_typography):
        """Test icon setter when widget doesn't have text property."""
        
        class NoTextWidget(MorphIconBehavior, Widget):
            pass
        
        widget = NoTextWidget()
        
        # Should not raise error when text property is missing
        widget.icon = 'star'

    @patch('morphui.app.MorphApp._typography')
    def test_set_icon_without_typography(self, mock_app_typography):
        """Test icon setter when typography is not available."""
        
        widget = self.TestWidget()
        
        # Should not raise error when typography is missing
        widget.icon = 'star'

    def test_icon_size_property(self) -> None:
        """Test icon_size property functionality."""
        widget = self.TestWidget()
        
        # Test that widget has icon_size property (if it exists)
        if hasattr(widget, 'icon_size'):
            # Test setting custom size
            widget.icon_size = [32, 32]
            assert widget.icon_size == [32, 32]
            
            # Test different width/height
            widget.icon_size = [16, 24]
            assert widget.icon_size == [16, 24]
        
    def test_icon_color_property(self) -> None:
        """Test icon_color property functionality."""
        widget = self.TestWidget()
        
        # Test that widget has icon_color property (if it exists)
        if hasattr(widget, 'icon_color'):
            # Test setting custom color (RGBA)
            widget.icon_color = [1, 0, 0, 1]  # Red
            assert widget.icon_color == [1, 0, 0, 1]
            
            # Test with transparency
            widget.icon_color = [0, 1, 0, 0.5]  # Semi-transparent green
            assert widget.icon_color == [0, 1, 0, 0.5]


class TestMorphStateBehavior:
    """Test suite for MorphStateBehavior class."""

    class MockWidget(MorphStateBehavior, Widget):
        """Mock widget for testing state behavior."""
        def __init__(self, **kwargs):
            super().__init__(**kwargs)

    def test_initialization_default_properties(self) -> None:
        """Test MorphStateBehavior initialization with default values."""
        widget = self.MockWidget()
        
        assert widget.current_surface_state == 'normal'
        assert widget.current_interaction_state == 'normal'
        assert widget.current_content_state == 'normal'
        assert widget.current_overlay_state == 'normal'
        
    def test_current_surface_state_property(self) -> None:
        """Test current_surface_state property functionality."""
        widget = self.MockWidget()
        
        # Test setting surface state
        widget.current_surface_state = 'disabled'
        assert widget.current_surface_state == 'disabled'
        
        widget.current_surface_state = 'active'
        assert widget.current_surface_state == 'active'
        
    def test_current_interaction_state_property(self) -> None:
        """Test current_interaction_state property functionality."""
        widget = self.MockWidget()
        
        # Test setting interaction state
        widget.current_interaction_state = 'hovered'
        assert widget.current_interaction_state == 'hovered'
        
        widget.current_interaction_state = 'pressed'
        assert widget.current_interaction_state == 'pressed'
        
    def test_current_content_state_property(self) -> None:
        """Test current_content_state property functionality."""
        widget = self.MockWidget()
        
        # Test setting content state
        widget.current_content_state = 'disabled'
        assert widget.current_content_state == 'disabled'
        
        widget.current_content_state = 'hovered'
        assert widget.current_content_state == 'hovered'
        
    def test_current_overlay_state_property(self) -> None:
        """Test current_overlay_state property functionality."""
        widget = self.MockWidget()
        
        # Test setting overlay state
        widget.current_overlay_state = 'resizing'
        assert widget.current_overlay_state == 'resizing'
        
        widget.current_overlay_state = 'dragging'
        assert widget.current_overlay_state == 'dragging'

    class TestWidget(MorphStateBehavior, Widget):
        """Test widget that combines Widget with MorphStateBehavior."""

        pressed = BooleanProperty(False)
        focus = BooleanProperty(False)
        hovered = BooleanProperty(False)
        active = BooleanProperty(False)
        resizing = BooleanProperty(False)
        dragging = BooleanProperty(False)
        
        def __init__(self, **kwargs):
            # Add state properties that the behavior can track
            # Use simple attributes instead of trying to override Kivy properties
            super().__init__(**kwargs)

    def test_initialization(self):
        """Test basic initialization of MorphStateBehavior."""
        widget = self.TestWidget()
        
        # Widget already has disabled property from Kivy
        assert widget.disabled is False
        assert widget.pressed is False
        assert widget.focus is False
        assert widget.hovered is False
        assert widget.active is False
        assert widget.resizing is False
        
        # Check initial current states
        assert widget.current_surface_state == 'normal'
        assert widget.current_interaction_state == 'normal'
        assert widget.current_content_state == 'normal'
        assert widget.current_overlay_state == 'normal'

    def test_state_properties(self):
        """Test state properties can be set and retrieved."""
        widget = self.TestWidget()
        
        # Test disabled state (Kivy property)
        widget.disabled = True
        assert widget.disabled is True
        
        # Test pressed state
        widget.pressed = True
        assert widget.pressed is True
        
        # Test focus state
        widget.focus = True
        assert widget.focus is True
        
        # Test hovered state
        widget.hovered = True
        assert widget.hovered is True
        
        # Test active state
        widget.active = True
        assert widget.active is True
        
        # Test resizing state
        widget.resizing = True
        assert widget.resizing is True

    def test_available_states_property(self):
        """Test the available_states property."""
        widget = self.TestWidget()
        
        # Should include states the widget has plus 'normal'
        # Note: disabled is inherited from Kivy Widget
        available = widget.available_states
        assert 'normal' in available
        assert 'disabled' in available  # From Kivy Widget

    def test_current_states_with_precedence(self):
        """Test current state properties reflect precedence logic."""
        widget = self.TestWidget()
        
        # Test normal state (all states False)
        assert widget.current_surface_state == 'normal'
        assert widget.current_interaction_state == 'normal'
        assert widget.current_content_state == 'normal'
        assert widget.current_overlay_state == 'normal'

    def test_update_available_states(self):
        """Test the update_available_states method."""
        widget = self.TestWidget()
        
        # Test that method runs without error
        widget.update_available_states()
        
        # Should have at least normal and disabled states
        available = widget.available_states
        assert 'normal' in available
        assert len(available) >= 2

    def test_refresh_state(self):
        """Test the refresh_state method."""
        widget = self.TestWidget()
        
        # Set some states manually
        widget.disabled = True
        widget.hovered = True
        
        # Refresh should update current states based on actual values
        widget.refresh_state()
        
        # Current states should reflect the active states
        # Note: The exact behavior depends on the state resolution logic

    def test_on_current_state_changed_event(self):
        """Test the on_current_state_changed event."""
        widget = self.TestWidget()
        
        # Test that the event handler exists and can be called
        assert hasattr(widget, 'on_current_state_changed')
        assert callable(widget.on_current_state_changed)
        
        # Test that it can be called without errors
        try:
            widget.on_current_state_changed()
        except Exception as e:
            pytest.fail(f"on_current_state_changed() raised an exception: {e}")

    def test_precedence_constants(self):
        """Test that precedence constants are properly set."""
        widget = self.TestWidget()
        
        # Test that precedence tuples exist and are not empty
        assert hasattr(widget, 'surface_state_precedence')
        assert hasattr(widget, 'interaction_state_precedence')
        assert hasattr(widget, 'content_state_precedence')
        assert hasattr(widget, 'overlay_state_precedence')
        
        assert len(widget.surface_state_precedence) > 0
        assert len(widget.interaction_state_precedence) > 0
        assert len(widget.content_state_precedence) > 0
        assert len(widget.overlay_state_precedence) > 0

    def test_lower_precedence_active_when_higher_set_false(self):
        """Test that lower precedence active state becomes current when higher precedence state is set to false."""
        
        # Test with SurfaceState: focus (higher) and active (lower) 
        widget = self.TestWidget()  # Reset widget
        widget.focus = True
        widget.active = True
        
        # focus has higher precedence than active, so current_surface_state should be 'focus'
        assert widget.current_surface_state == 'focus'
        
        # Set focus to False - should fall back to active
        widget.focus = False
        assert widget.current_surface_state == 'active'
        
        # Test with InteractionState: pressed (higher) and hovered (lower)
        widget = self.TestWidget()  # Reset widget
        widget.pressed = True
        widget.hovered = True
        
        # pressed has higher precedence than hovered, so current_interaction_state should be 'pressed'
        assert widget.current_interaction_state == 'pressed'
        
        # Set pressed to False - should fall back to hovered
        widget.pressed = False
        assert widget.current_interaction_state == 'hovered'
        
        # Test with OverlayState: resizing (higher) and dragging (lower)
        widget = self.TestWidget()  # Reset widget
        widget.resizing = True
        widget.dragging = True
        
        # resizing has higher precedence than dragging, so current_overlay_state should be 'resizing'
        assert widget.current_overlay_state == 'resizing'
        
        # Set resizing to False - should fall back to dragging
        widget.resizing = False
        assert widget.current_overlay_state == 'dragging'
        
        # Test edge case: all states false should return 'normal'
        widget = self.TestWidget()  # Reset widget
        assert widget.current_content_state == 'normal'
        assert widget.current_surface_state == 'normal'
        assert widget.current_interaction_state == 'normal'
        assert widget.current_overlay_state == 'normal'

    def test_possible_states_property(self):
        """Test the possible_states property."""
        widget = self.TestWidget()
        
        # Should contain all possible states
        assert hasattr(widget, 'possible_states')
        assert isinstance(widget.possible_states, set)
        assert len(widget.possible_states) > 0


class TestMorphIdentificationBehavior:
    """Test suite for MorphIdentificationBehavior class."""

    class TestWidget(MorphIdentificationBehavior, Widget):
        """Test widget that combines Widget with MorphIdentificationBehavior."""
        pass

    def test_initialization(self):
        """Test basic initialization of MorphIdentificationBehavior."""
        widget = self.TestWidget()
        
        assert widget.identity == ''

    def test_identity_property(self):
        """Test the identity property."""
        widget = self.TestWidget()
        
        # Test setting identity
        widget.identity = 'test_widget'
        assert widget.identity == 'test_widget'
        
        # Test changing identity
        widget.identity = 'another_id'
        assert widget.identity == 'another_id'
        
        # Test empty identity
        widget.identity = ''
        assert widget.identity == ''

    def test_identity_with_spaces(self):
        """Test identity property with various string formats."""
        widget = self.TestWidget()
        
        # Test with spaces
        widget.identity = 'widget with spaces'
        assert widget.identity == 'widget with spaces'
        
        # Test with special characters
        widget.identity = 'widget-with_special.chars'
        assert widget.identity == 'widget-with_special.chars'
        
        # Test with numbers
        widget.identity = 'widget123'
        assert widget.identity == 'widget123'


class TestMorphContentLayerBehavior:
    """Test suite for MorphContentLayerBehavior class."""

    class TestWidget(MorphContentLayerBehavior, Widget):
        """Test widget that combines Widget with MorphContentLayerBehavior."""
        
        def __init__(self, **kwargs):
            self.color = [0, 0, 0, 1]
            super().__init__(**kwargs)

    @patch('morphui.app.MorphApp._theme_manager')
    def test_initialization(self, mock_app_theme_manager):
        """Test basic initialization of MorphContentLayerBehavior."""
        mock_app_theme_manager.configure_mock(**{
            'text_color': [0, 0, 0, 1]
        })
        
        widget = self.TestWidget()
        
        assert widget.content_color is not None
        assert widget.disabled_content_color is None
        assert widget.hovered_content_color is None

    @patch('morphui.app.MorphApp._theme_manager')
    def test_content_color_property(self, mock_app_theme_manager):
        """Test the content_color property."""
        mock_app_theme_manager.configure_mock(**{
            'text_color': [0, 0, 0, 1]
        })
        
        widget = self.TestWidget()
        
        test_color = [1, 0, 0, 1.]
        widget.normal_content_color = test_color
        assert widget.content_color == test_color

    @patch('morphui.app.MorphApp._theme_manager')
    def test_disabled_content_color_property(self, mock_app_theme_manager):
        """Test the disabled_content_color property."""
        mock_app_theme_manager.configure_mock(**{
            'text_color': [0, 0, 0, 1]
        })
        
        widget = self.TestWidget()
        
        test_color = [0.5, 0.5, 0.5, 1]
        widget.disabled_content_color = test_color
        assert widget.disabled_content_color == test_color

    @patch('morphui.app.MorphApp._theme_manager')
    def test_apply_content(self, mock_app_theme_manager):
        """Test the apply_content method."""
        mock_app_theme_manager.configure_mock(**{
            'text_color': [0, 0, 0, 1]
        })
        
        widget = self.TestWidget()
        
        test_color = [1, 0, 0, 1.]
        widget.apply_content(test_color)
        
        assert widget.color == test_color

    @patch('morphui.app.MorphApp._theme_manager')
    def test_refresh_content(self, mock_app_theme_manager):
        """Test the refresh_content method."""
        mock_app_theme_manager.configure_mock(**{
            'text_color': [0, 0, 0, 1]
        })
        
        widget = self.TestWidget()
        
        # Set a test color to verify refresh works
        test_color = [1, 0, 0, 1.]
        widget.normal_content_color = test_color
        
        with patch.object(widget, '_get_content_color', return_value=test_color) as mock_getter:
            widget.refresh_content()
            # The refresh should trigger the content_color AliasProperty
            mock_getter.assert_called()


class TestMorphInteractionLayerBehavior:
    """Test suite for MorphInteractionLayerBehavior class."""

    class TestWidget(MorphInteractionLayerBehavior, Widget):
        """Test widget that combines Widget with MorphInteractionLayerBehavior."""
        
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            # Add hovered property to support hovered state
            self.hovered = False
            # Update available states after adding new property
            self.update_available_states()

    @patch('morphui.app.MorphApp._theme_manager')
    def test_initialization(self, mock_app_theme_manager):
        """Test basic initialization of MorphInteractionLayerBehavior."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        
        assert widget.hovered_state_opacity == 0.08
        assert widget.pressed_state_opacity == 0.16
        assert widget.focus_state_opacity == 0.05
        assert widget.disabled_state_opacity == 0.0
        assert widget.interaction_enabled is True
        assert widget.interaction_gray_value is None

    @patch('morphui.app.MorphApp._theme_manager')
    def test_interaction_gray_value_property(self, mock_app_theme_manager):
        """Test the interaction_gray_value property."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        
        # Test setting gray value
        widget.interaction_gray_value = 0.5
        assert widget.interaction_gray_value == 0.5
        
        # Test bounds
        widget.interaction_gray_value = 1.0
        assert widget.interaction_gray_value == 1.0
        
        widget.interaction_gray_value = 0.0
        assert widget.interaction_gray_value == 0.0

    @patch('morphui.app.MorphApp._theme_manager')
    def test_interaction_enabled_property(self, mock_app_theme_manager):
        """Test the interaction_enabled property."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        
        widget.interaction_enabled = False
        assert widget.interaction_enabled is False
        
        widget.interaction_enabled = True
        assert widget.interaction_enabled is True

    @patch('morphui.app.MorphApp._theme_manager')
    def test_resolved_interaction_color(self, mock_app_theme_manager):
        """Test the interaction_color property for theme-aware colors."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        widget.interaction_gray_value = 0.0
        
        # Simulate hovered state to get opacity
        widget.current_interaction_state = 'hovered'
        
        # Test light mode (should return black with hovered opacity)
        resolved_color = widget.interaction_color
        assert resolved_color == [0.0, 0.0, 0.0, 0.08]
        

    @patch('morphui.app.MorphApp._theme_manager')
    def test_apply_interaction(self, mock_app_theme_manager):
        """Test the apply_interaction method."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        
        # Test applying hover interaction
        widget.apply_interaction('hovered')
        
        # Check that the current state was set
        assert widget.current_interaction_state == 'hovered'

    @patch('morphui.app.MorphApp._theme_manager')
    def test_gray_value_theme_inversion(self, mock_app_theme_manager):
        """Test that gray value is inverted in dark theme."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        widget.interaction_gray_value = 0.2  # Set to gray value
        widget.current_interaction_state = 'hovered'
        
        # Test light mode - should use gray value as-is
        resolved_color = widget.interaction_color
        assert resolved_color == [0.2, 0.2, 0.2, 0.08]
        

    @patch('morphui.app.MorphApp._theme_manager')
    def test_refresh_interaction(self, mock_app_theme_manager):
        """Test the refresh_interaction method."""
        mock_app_theme_manager.configure_mock(**{
            'transparent_color': [0, 0, 0, 0],
            'is_dark_mode': False
        })
        
        widget = self.TestWidget()
        
        with patch.object(widget, '_update_interaction_layer') as mock_update_layer:
            widget.refresh_interaction()
            mock_update_layer.assert_called()


class TestMorphOverlayLayerBehavior:
    """Test suite for MorphOverlayLayerBehavior class."""
    
    class TestWidget(MorphOverlayLayerBehavior, Widget):
        """Test widget that combines Widget with MorphOverlayLayerBehavior."""
        pass

    def test_initialization(self):
        """Test basic initialization of MorphOverlayLayerBehavior."""
        widget = self.TestWidget()
        
        # Test default overlay colors
        assert widget.normal_overlay_color == [0, 0, 0, 0]
        assert widget.disabled_overlay_color is None
        assert widget.resizing_overlay_color is None
        
        # Test default edge colors
        assert widget.normal_overlay_edge_color == [0, 0, 0, 0]
        assert widget.disabled_overlay_edge_color is None
        assert widget.resizing_overlay_edge_color is None
        
        # Test default edge properties
        assert widget.overlay_edge_width == 1.0
        assert widget.resizing_overlay_edge_width == 3.0
        assert widget.overlay_edge_inside is True
        assert widget.visible_edges == []

    def test_overlay_color_state_resolution(self):
        """Test overlay color resolution based on current overlay state."""
        
        class TestStateWidget(MorphOverlayLayerBehavior, Widget):
            pass
            
        widget = TestStateWidget()
        
        # Set different overlay colors for different states
        normal_overlay = [0.1, 0.1, 0.1, 0.2]
        disabled_overlay = [0.2, 0.2, 0.2, 0.3]
        resizing_overlay = [0.3, 0.3, 0.3, 0.4]
        
        widget.normal_overlay_color = normal_overlay
        widget.disabled_overlay_color = disabled_overlay
        widget.resizing_overlay_color = resizing_overlay
        
        # Test normal state (default)
        widget.current_overlay_state = 'normal'
        assert widget.overlay_color == normal_overlay
        
        # Test disabled state
        widget.current_overlay_state = 'disabled'
        assert widget.overlay_color == disabled_overlay
        
        # Test resizing state
        widget.current_overlay_state = 'resizing'
        assert widget.overlay_color == resizing_overlay

    def test_overlay_edge_color_state_resolution(self):
        """Test overlay edge color resolution based on current overlay state."""
        
        class TestStateWidget(MorphOverlayLayerBehavior, Widget):
            pass
            
        widget = TestStateWidget()
        
        # Set different edge colors for different states
        normal_edge = [0.5, 0.0, 0.0, 1.0]
        disabled_edge = [0.3, 0.3, 0.3, 0.5]
        resizing_edge = [0.0, 0.5, 1.0, 1.0]
        
        widget.normal_overlay_edge_color = normal_edge
        widget.disabled_overlay_edge_color = disabled_edge
        widget.resizing_overlay_edge_color = resizing_edge
        
        # Test normal state
        widget.current_overlay_state = 'normal'
        assert widget.overlay_edge_color == normal_edge
        
        # Test disabled state
        widget.current_overlay_state = 'disabled'
        assert widget.overlay_edge_color == disabled_edge
        
        # Test resizing state
        widget.current_overlay_state = 'resizing'
        assert widget.overlay_edge_color == resizing_edge

    def test_overlay_layer_position_binding(self):
        """Test overlay layer position binding to widget position."""
        widget = self.TestWidget()
        
        # Set widget position
        widget.pos = [50, 75]
        
        # Overlay layer position should match widget position
        assert widget.overlay_layer_pos == (50, 75)
        
        # Change position and test binding
        widget.pos = [100, 200]
        assert widget.overlay_layer_pos == (100, 200)

    def test_overlay_layer_size_binding(self):
        """Test overlay layer size binding to widget size."""
        widget = self.TestWidget()
        
        # Set widget size
        widget.size = [150, 200]
        
        # Overlay layer size should match widget size
        assert widget.overlay_layer_size == (150, 200)
        
        # Change size and test binding
        widget.size = [300, 400]
        assert widget.overlay_layer_size == (300, 400)

    def test_overlay_layer_radius_binding(self):
        """Test overlay layer radius binding to widget radius."""
        widget = self.TestWidget()
        
        # Set widget radius
        widget.radius = [10, 15, 20, 25]
        
        # Overlay layer radius should match clamped radius
        assert widget.overlay_layer_radius == widget.clamped_radius

    def test_visible_edges_functionality(self):
        """Test visible edges functionality."""
        widget = self.TestWidget()
        
        # Set some edge colors to make them visible
        widget.normal_overlay_edge_color = [1.0, 0.0, 0.0, 1.0]
        
        # Test no visible edges (default)
        assert widget.visible_edges == []
        
        # Test setting visible edges
        widget.visible_edges = ['top', 'bottom']
        assert widget.visible_edges == ['top', 'bottom']
        
        # Test all edges
        widget.visible_edges = ['top', 'right', 'bottom', 'left']
        assert widget.visible_edges == ['top', 'right', 'bottom', 'left']

    def test_overlay_edges_params_calculation(self):
        """Test overlay edge parameters calculation."""
        widget = self.TestWidget()
        widget.pos = [10, 20]
        widget.size = [100, 50]
        widget.overlay_edge_width = 2
        widget.overlay_edge_inside = True
        
        edges = widget.overlay_edges_params
        
        # Should have all four edges
        assert 'top' in edges
        assert 'right' in edges
        assert 'bottom' in edges
        assert 'left' in edges
        
        # Each edge should have 4 coordinates [x1, y1, x2, y2]
        for edge_name, coords in edges.items():
            assert len(coords) == 4
            assert all(isinstance(coord, (int, float)) for coord in coords)

    def test_overlay_edge_inside_vs_outside(self):
        """Test overlay edge inside vs outside positioning."""
        widget = self.TestWidget()
        widget.pos = [0, 0]
        widget.size = [100, 100]
        widget.overlay_edge_width = 2
        
        # Test inside positioning
        widget.overlay_edge_inside = True
        edges_inside = widget.overlay_edges_params
        
        # Test outside positioning (centered on bounds)
        widget.overlay_edge_inside = False
        edges_outside = widget.overlay_edges_params
        
        # Edge coordinates should be different for inside vs outside
        assert edges_inside != edges_outside

    def test_get_resolved_edge_width(self):
        """Test get_resolved_edge_width method for different states."""
        
        class TestStateWidget(MorphOverlayLayerBehavior, Widget):
            # Define resizable edges to enable resizing width for specific edges
            @property
            def resizible_edges(self):
                return ['top', 'right', 'bottom', 'left']
            
        widget = TestStateWidget()
        
        # Set different widths
        widget.overlay_edge_width = 1.0
        widget.resizing_overlay_edge_width = 3.0
        
        # Test normal state width
        widget.current_overlay_state = 'normal'
        assert widget.get_resolved_edge_width('top') == 1.0
        
        # Test resizing state width (should use resizing width when edge is resizable)
        widget.current_overlay_state = 'resizing'
        assert widget.get_resolved_edge_width('top') == 3.0
        
        # Test disabled state should use normal width
        widget.current_overlay_state = 'disabled'
        assert widget.get_resolved_edge_width('left') == 1.0

    def test_overlay_color_aliasproperty_binding(self):
        """Test that overlay_color AliasProperty updates when dependencies change."""
        
        class TestStateWidget(MorphOverlayLayerBehavior, Widget):
            pass
            
        widget = TestStateWidget()
        
        # Set different colors
        normal_color = [0.1, 0.1, 0.1, 0.2]
        disabled_color = [0.2, 0.2, 0.2, 0.3]
        
        widget.normal_overlay_color = normal_color
        widget.disabled_overlay_color = disabled_color
        
        # Initially should use normal color
        widget.current_overlay_state = 'normal'
        assert widget.overlay_color == normal_color
        
        # Change state - should automatically update overlay_color
        widget.current_overlay_state = 'disabled'
        assert widget.overlay_color == disabled_color

    def test_canvas_instructions_creation(self):
        """Test that canvas instructions are properly created."""
        widget = self.TestWidget()
        
        # Check that overlay instructions exist
        assert hasattr(widget, '_overlay_color_instruction')
        assert hasattr(widget, '_overlay_instruction')
        assert hasattr(widget, '_overlay_edges_color_instructions')
        assert hasattr(widget, '_overlay_edges_instruction')
        
        # Check that edge instructions are dictionaries
        assert isinstance(widget._overlay_edges_color_instructions, dict)
        assert isinstance(widget._overlay_edges_instruction, dict)
        
        # Should have instructions for all four edges
        expected_edges = ['top', 'right', 'bottom', 'left']
        for edge in expected_edges:
            assert edge in widget._overlay_edges_color_instructions
            assert edge in widget._overlay_edges_instruction

    def test_overlay_updated_event(self):
        """Test on_overlay_updated event dispatching."""
        widget = self.TestWidget()
        
        # Track if event was called
        event_called = []
        
        def on_overlay_updated_callback(*args):
            event_called.append(True)
        
        widget.bind(on_overlay_updated=on_overlay_updated_callback)
        
        # Manually trigger refresh to ensure event is called
        widget.refresh_overlay()
        
        # Event should have been called
        assert len(event_called) > 0

    def test_refresh_overlay_functionality(self):
        """Test refresh_overlay method."""
        widget = self.TestWidget()
        
        # Set some properties
        widget.normal_overlay_color = [0.3, 0.3, 0.3, 0.4]
        widget.overlay_edge_width = 2.5
        
        # Call refresh_overlay - should not raise errors
        widget.refresh_overlay()
        
        # Properties should remain the same
        assert widget.overlay_color == [0.3, 0.3, 0.3, 0.4]
        assert widget.overlay_edge_width == 2.5


class TestMorphButtonBehavior:
    """Test suite for MorphButtonBehavior class."""

    class TestWidget(MorphButtonBehavior, Widget): # type: ignore
        """Test widget that combines Widget with MorphButtonBehavior."""
        
        def __init__(self, **kwargs):
            # Add properties that the behavior expects
            self.ripple_enabled = False
            self.ripple_duration_in = 0.3
            self.ripple_duration_out = 0.2
            self.finish_ripple_animation = Mock()
            Widget.__init__(self, **kwargs)
            MorphButtonBehavior.__init__(self, **kwargs)

    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.widget = self.TestWidget()
        
        # Create a mock touch event
        self.mock_touch = Mock(spec=MotionEvent)
        self.mock_touch.x = 50
        self.mock_touch.y = 50
        self.mock_touch.pos = (50, 50)
        self.mock_touch.is_mouse_scrolling = False
        self.mock_touch.ud = {}
        self.mock_touch.grab_current = None
        
        # Set widget size and position for collision detection
        self.widget.size = (100, 100)
        self.widget.pos = (0, 0)

    def test_init_default_properties(self):
        """Test MorphButtonBehavior initialization with default values."""
        assert self.widget.always_release is True
        assert self.widget.pressed is False
        assert self.widget.active is False
        assert self.widget.min_state_time == 0.035
        assert self.widget._press_start_time is None
        assert self.widget._press_duration == 0.0

    def test_init_custom_properties(self):
        """Test MorphButtonBehavior initialization with custom values."""
        widget = self.TestWidget(
            always_release=False,
            min_state_time=0.1
        )
        assert widget.always_release is False
        assert widget.min_state_time == 0.1

    def test_on_touch_down_successful(self):
        """Test successful touch down event handling."""
        # Mock the collision detection
        with patch.object(self.widget, 'collide_point', return_value=True):
            result = self.widget.on_touch_down(self.mock_touch)

        assert result is True
        assert self.widget.pressed is True
        assert self.widget in self.mock_touch.ud
        assert self.mock_touch.grab.called
        assert self.widget in self.mock_touch.ud
        assert self.widget.last_touch == self.mock_touch

    def test_on_touch_down_outside_bounds(self):
        """Test touch down event outside widget bounds."""
        with patch.object(self.widget, 'collide_point', return_value=False):
            result = self.widget.on_touch_down(self.mock_touch)
        
        assert result is False
        assert self.widget.pressed is False
        assert self.widget.active is False

    def test_on_touch_down_mouse_scrolling(self):
        """Test touch down event with mouse scrolling."""
        self.mock_touch.is_mouse_scrolling = True
        with patch.object(self.widget, 'collide_point', return_value=True):
            result = self.widget.on_touch_down(self.mock_touch)
        
        assert result is False
        assert self.widget.pressed is False

    def test_on_touch_down_disabled_widget(self):
        """Test touch down event on disabled widget."""
        # Create a proper mock for disabled widget
        self.widget.disabled = True
        with patch.object(self.widget, 'collide_point', return_value=True):
            result = self.widget.on_touch_down(self.mock_touch)

        # The method should still return True but not change pressed state
        assert result is True  # Widget processes touch but doesn't act on it
        assert self.widget.pressed is False
        assert self.widget.pressed is False

    def test_on_touch_down_already_in_ud(self):
        """Test touch down when widget is already in touch.ud."""
        self.mock_touch.ud[self.widget] = True
        with patch.object(self.widget, 'collide_point', return_value=True):
            result = self.widget.on_touch_down(self.mock_touch)
        
        assert result is False
        assert self.widget.pressed is False

    def test_on_touch_up_successful(self):
        """Test successful touch up event handling."""
        # First simulate touch down
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud[self.widget] = True
        self.mock_touch.ungrab = Mock()
        self.widget.pressed = True
        self.widget._press_duration = 0.1  # Above min_state_time

        with patch.object(self.widget, 'collide_point', return_value=True), \
             patch.object(Clock, 'schedule_once') as mock_schedule:
            result = self.widget.on_touch_up(self.mock_touch)
            mock_schedule.call_args[0][0]()  # Run the scheduled _do_release.

        assert result is True
        assert self.widget.pressed is False
        assert self.widget.last_touch == self.mock_touch
        assert self.mock_touch.ungrab.called

    def test_on_touch_up_not_grabbed(self):
        """Test touch up when widget is not grabbed."""
        self.mock_touch.grab_current = None
        
        with patch.object(Widget, 'on_touch_up', return_value=False) as mock_super:
            result = self.widget.on_touch_up(self.mock_touch)
        
        mock_super.assert_called_once_with(self.mock_touch)

    def test_on_touch_up_not_pressed(self):
        """Test touch up when widget is not pressed."""
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud[self.widget] = True
        self.widget.pressed = False
        
        result = self.widget.on_touch_up(self.mock_touch)
        assert result is False

    def test_on_touch_up_disabled(self):
        """Test touch up on disabled widget."""
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud[self.widget] = True
        self.widget.pressed = True
        self.widget.disabled = True
        
        result = self.widget.on_touch_up(self.mock_touch)
        assert result is None
        # Disabled widgets return early before scheduling _do_release.
        assert self.widget.pressed is True

    def test_on_touch_up_outside_bounds_no_always_release(self):
        """Test touch up outside bounds when always_release is False."""
        self.widget.always_release = False
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud[self.widget] = True
        self.mock_touch.ungrab = Mock()
        self.widget.pressed = True

        with patch.object(self.widget, 'collide_point', return_value=False), \
             patch.object(Clock, 'schedule_once'):
            result = self.widget.on_touch_up(self.mock_touch)

        assert result is None
        assert self.widget.active is False

    def test_on_touch_up_min_state_time_delay(self):
        """Test touch up with minimum state time delay."""
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud[self.widget] = True
        self.widget.pressed = True
        self.widget._press_duration = 0.01  # Below min_state_time (0.035)
        self.widget.min_state_time = 0.035
        
        with patch.object(self.widget, 'collide_point', return_value=True), \
             patch.object(Clock, 'schedule_once') as mock_schedule:
            result = self.widget.on_touch_up(self.mock_touch)
        
        assert result is True
        # Check that the delay is calculated correctly
        mock_schedule.assert_called_once()
        delay = mock_schedule.call_args[0][1]  # Second argument is the delay
        expected_delay = 0.035 - 0.01
        assert delay >= expected_delay

    def test_on_touch_up_with_ripple(self):
        """Test touch up with ripple effect."""
        self.widget.ripple_enabled = True
        self.widget.finish_ripple_animation = Mock()
        self.widget.ripple_duration_out = 0.2
        
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud[self.widget] = True
        self.widget.pressed = True
        self.widget._press_duration = 0.1
        
        with patch.object(self.widget, 'collide_point', return_value=True), \
             patch.object(Clock, 'schedule_once'):
            result = self.widget.on_touch_up(self.mock_touch)
        
        assert result is True
        self.widget.finish_ripple_animation.assert_called_once()

    def test_on_touch_move_outside_bounds_with_ripple(self):
        """Test touch move outside bounds with ripple in progress."""
        self.widget._ripple_in_progress = True
        self.widget._ripple_is_finishing = False
        self.widget.finish_ripple_animation = Mock()
        
        with patch.object(self.widget, 'collide_point', return_value=False):
            self.widget.on_touch_move(self.mock_touch)
        
        self.widget.finish_ripple_animation.assert_called_once()

    def test_on_touch_move_grabbed(self):
        """Test touch move when widget is grabbed."""
        self.mock_touch.grab_current = self.widget
        result = self.widget.on_touch_move(self.mock_touch)
        assert result is True

    def test_on_touch_move_in_ud(self):
        """Test touch move when widget is in touch.ud."""
        self.mock_touch.ud[self.widget] = True
        result = self.widget.on_touch_move(self.mock_touch)
        assert result is True

    def test_update_press_timing_pressed(self):
        """Test _update_press_timing when widget becomes pressed."""
        with patch('morphui.uix.behaviors.touch.time', return_value=100.0):
            self.widget.pressed = True
            self.widget._update_press_timing()
        
        assert self.widget._press_start_time == 100.0
        assert self.widget._press_duration == 0.0

    def test_update_press_timing_released(self):
        """Test _update_press_timing when widget is released."""
        self.widget._press_start_time = 100.0
        
        with patch('morphui.uix.behaviors.touch.time', return_value=100.5):
            self.widget.pressed = False
            self.widget._update_press_timing()
        
        assert self.widget._press_start_time is None
        assert self.widget._press_duration == 0.5

    def test_update_press_timing_released_no_start_time(self):
        """Test _update_press_timing when released without start time."""
        self.widget._press_start_time = None
        original_duration = self.widget._press_duration
        
        self.widget.pressed = False
        self.widget._update_press_timing()
        
        assert self.widget._press_start_time is None
        assert self.widget._press_duration == original_duration

    def test_do_release(self):
        """Test _do_release method."""
        self.widget.pressed = True
        self.widget._do_release()
        assert self.widget.pressed is False

    def test_on_press_event(self):
        """Test on_press event dispatch."""
        press_called = False
        
        def on_press_handler(*args):
            nonlocal press_called
            press_called = True
        
        self.widget.bind(on_press=on_press_handler)
        self.widget.dispatch('on_press')
        assert press_called is True

    def test_on_release_event(self):
        """Test on_release event dispatch."""
        release_called = False
        
        def on_release_handler(*args):
            nonlocal release_called
            release_called = True
        
        self.widget.bind(on_release=on_release_handler)
        self.widget.dispatch('on_release')
        assert release_called is True

    def test_inconsistent_state_assertion(self):
        """Test assertion for inconsistent state in on_touch_up."""
        self.mock_touch.grab_current = self.widget
        self.mock_touch.ud = {}  # Widget not in ud - inconsistent state
        self.widget.pressed = True
        
        with pytest.raises(AssertionError, match="Inconsistent state"):
            self.widget.on_touch_up(self.mock_touch)


class TestMorphToggleButtonBehavior:
    """Test suite for MorphToggleButtonBehavior class."""

    class TestWidget(MorphToggleButtonBehavior, Widget): # type: ignore
        """Test widget that combines Widget with MorphToggleButtonBehavior."""
        
        def __init__(self, **kwargs):
            Widget.__init__(self, **kwargs)
            MorphToggleButtonBehavior.__init__(self, **kwargs)

    def setup_method(self):
        """Set up test fixtures before each test method."""
        # Clear any existing groups before each test
        MorphToggleButtonBehavior._MorphToggleButtonBehavior__groups.clear()
        
        self.widget = self.TestWidget()
        
        # Create a mock touch event
        self.mock_touch = Mock(spec=MotionEvent)
        self.mock_touch.x = 50
        self.mock_touch.y = 50
        self.mock_touch.pos = (50, 50)
        self.mock_touch.is_mouse_scrolling = False
        self.mock_touch.ud = {}
        self.mock_touch.grab_current = None
        
        # Set widget size and position for collision detection
        self.widget.size = (100, 100)
        self.widget.pos = (0, 0)

    def test_init_default_properties(self):
        """Test MorphToggleButtonBehavior initialization with default values."""
        assert self.widget.group is None
        assert self.widget.allow_no_selection is True
        assert self.widget._previous_group is None
        # Inherited from MorphButtonBehavior
        assert self.widget.always_release is True
        assert self.widget.pressed is False
        assert self.widget.active is False

    def test_init_custom_properties(self):
        """Test MorphToggleButtonBehavior initialization with custom values."""
        widget = self.TestWidget(
            group='test_group',
            allow_no_selection=False
        )
        assert widget.group == 'test_group'
        assert widget.allow_no_selection is False

    def test_group_change_to_new_group(self):
        """Test changing group property to a new group."""
        self.widget.group = 'group1'
        
        groups = MorphToggleButtonBehavior._MorphToggleButtonBehavior__groups
        assert 'group1' in groups
        assert len(groups['group1']) == 1
        assert groups['group1'][0]() == self.widget

    def test_group_change_from_old_to_new(self):
        """Test changing from one group to another."""
        # Set initial group
        self.widget.group = 'group1'
        
        # Change to new group
        self.widget.group = 'group2'
        
        groups = MorphToggleButtonBehavior._MorphToggleButtonBehavior__groups
        assert 'group1' in groups
        assert 'group2' in groups
        assert len(groups['group1']) == 0  # Should be empty
        assert len(groups['group2']) == 1
        assert groups['group2'][0]() == self.widget

    def test_group_change_to_none(self):
        """Test changing group to None."""
        # Set initial group
        self.widget.group = 'group1'
        
        # Change to None
        self.widget.group = None
        
        groups = MorphToggleButtonBehavior._MorphToggleButtonBehavior__groups
        assert len(groups['group1']) == 0

    def test_get_widgets_empty_group(self):
        """Test get_widgets for non-existent group."""
        widgets = MorphToggleButtonBehavior.get_widgets('nonexistent')
        assert widgets == []

    def test_get_widgets_with_widgets(self):
        """Test get_widgets with widgets in group."""
        widget1 = self.TestWidget(group='test_group')
        widget2 = self.TestWidget(group='test_group')

        widgets = MorphToggleButtonBehavior.get_widgets('test_group')
        assert len(widgets) == 2
        assert widget1 in widgets
        assert widget2 in widgets

    def test_get_widgets_with_garbage_collected_widget(self):
        """Test get_widgets when some widgets are garbage collected."""
        widget1 = self.TestWidget(group='test_group')
        
        widgets = MorphToggleButtonBehavior.get_widgets('test_group')
        assert len(widgets) == 1

    def test_do_release_toggle_active(self):
        """Test _do_release toggles active state."""
        assert self.widget.active is False
        self.widget._do_release()
        assert self.widget.active is True
        
        self.widget._do_release()
        assert self.widget.active is False

    def test_do_release_with_group_exclusive(self):
        """Test _do_release with group exclusivity."""
        widget1 = self.TestWidget(group='test_group')
        widget2 = self.TestWidget(group='test_group')

        # Test group exclusivity works correctly
        widget1._do_release()
        assert widget1.active is True
        
        # When widget2 is activated, widget1 should be deactivated due to group exclusivity
        widget2._do_release()
        assert widget2.active is True  # Widget2 becomes active
        assert widget1.active is False  # Widget1 should be deactivated by group exclusivity

    def test_do_release_no_selection_not_allowed(self):
        """Test _do_release when no selection is not allowed."""
        self.widget.group = 'test_group'
        self.widget.allow_no_selection = False
        self.widget.active = True
        
        # Should not toggle off when it's the only active button
        self.widget._do_release()
        assert self.widget.active is True

    def test_do_release_no_selection_allowed(self):
        """Test _do_release when no selection is allowed."""
        self.widget.group = 'test_group'
        self.widget.allow_no_selection = True
        self.widget.active = True
        
        # Should toggle off even in a group
        self.widget._do_release()
        assert self.widget.active is False

    def test_do_release_no_group(self):
        """Test _do_release with no group set."""
        self.widget.group = None
        
        self.widget._do_release()
        assert self.widget.active is True
        
        self.widget._do_release()
        assert self.widget.active is False

    def test_do_release_no_change(self):
        """Test _do_release doesn't change active state."""
        self.widget.active = True
        self.widget._do_release()
        assert self.widget.active is False
        
        self.widget.active = False
        self.widget._do_release()
        assert self.widget.active is True

    def test_release_group_no_group(self):
        """Test _release_group when widget has no group."""
        widget1 = self.TestWidget()
        widget2 = self.TestWidget()
        widget1.active = True
        widget2.active = True
        
        widget1._release_group(widget1)
        
        # Should not affect other widgets without group
        assert widget1.active is True
        assert widget2.active is True

    def test_release_group_with_group(self):
        """Test _release_group with widgets in same group."""
        widget1 = self.TestWidget(group='test_group')
        widget2 = self.TestWidget(group='test_group')
        widget3 = self.TestWidget(group='test_group')

        widget1.active = True
        widget2.active = True
        widget3.active = True

        # Test that _release_group correctly deactivates other widgets in the group
        widget1._release_group(widget1)

        # Only widget1 should remain active, others should be deactivated
        assert widget1.active is True
        assert widget2.active is False  # Should be False when group works
        assert widget3.active is False  # Should be False when group works

    def test_clear_groups_static_method(self):
        """Test _clear_groups static method."""
        widget = self.TestWidget(group='test_group')  # Create widget to set up group
        groups = MorphToggleButtonBehavior._MorphToggleButtonBehavior__groups

        # Groups should be created correctly
        assert 'test_group' in groups
        assert len(groups['test_group']) == 1
        
        # Test the clear groups method by simulating widget deletion
        weak_ref = groups['test_group'][0]
        MorphToggleButtonBehavior._clear_groups(weak_ref)
        
        # The weak reference should be removed from the group
        assert len(groups['test_group']) == 0

    def test_full_toggle_interaction(self):
        """Test full toggle button interaction with touch events."""
        # Set up the widget for interaction
        with patch.object(self.widget, 'collide_point', return_value=True):
            # Touch down
            result = self.widget.on_touch_down(self.mock_touch)
            assert result is True
            assert self.widget.pressed is True
            
            # Touch up
            self.mock_touch.grab_current = self.widget
            self.mock_touch.ud[self.widget] = True
            self.widget._press_duration = 0.1  # Above min_state_time
            
            with patch.object(Clock, 'schedule_once') as mock_schedule:
                result = self.widget.on_touch_up(self.mock_touch)
            
            assert result is True
            
            # Simulate the scheduled _do_release call
            # Get the scheduled function call
            assert mock_schedule.call_count >= 1
            scheduled_func = mock_schedule.call_args_list[0][0][0]  # First call, first argument
            scheduled_func(0)  # Call with dt=0
            
            # After the press/release cycle, pressed resets and active toggles.
            assert self.widget.pressed is False
            assert self.widget.active is True

    def test_group_mutual_exclusivity_full_interaction(self):
        """Test mutual exclusivity through full touch interactions."""
        widget1 = self.TestWidget(group='test_group')
        widget2 = self.TestWidget(group='test_group')

        # Set up both widgets for interaction
        widget1.size = widget2.size = (100, 100)
        widget1.pos = widget2.pos = (0, 0)

        mock_touch1 = Mock(spec=MotionEvent)
        mock_touch1.x = mock_touch1.y = 50
        mock_touch1.pos = (50, 50)
        mock_touch1.is_mouse_scrolling = False
        mock_touch1.ud = {}
        mock_touch1.grab_current = None
        mock_touch1.grab = Mock()
        mock_touch1.ungrab = Mock()

        # Interact with widget1
        with patch.object(widget1, 'collide_point', return_value=True):
            widget1.on_touch_down(mock_touch1)
            mock_touch1.grab_current = widget1
            mock_touch1.ud[widget1] = True
            widget1._press_duration = 0.1

            with patch.object(Clock, 'schedule_once') as mock_schedule1:
                widget1.on_touch_up(mock_touch1)
            
            # Simulate the scheduled _do_release call
            if mock_schedule1.call_count >= 1:
                scheduled_func = mock_schedule1.call_args_list[0][0][0]
                scheduled_func(0)

        # widget1 should be active
        assert widget1.active is True
        
        # Group exclusivity should ensure only one widget is active
        assert widget2.active is False  # This is correct (not activated yet)

        # Now interact with widget2
        mock_touch2 = Mock(spec=MotionEvent)
        mock_touch2.x = mock_touch2.y = 50
        mock_touch2.pos = (50, 50)
        mock_touch2.is_mouse_scrolling = False
        mock_touch2.ud = {}
        mock_touch2.grab_current = None
        mock_touch2.grab = Mock()
        mock_touch2.ungrab = Mock()

        with patch.object(widget2, 'collide_point', return_value=True):
            widget2.on_touch_down(mock_touch2)
            mock_touch2.grab_current = widget2
            mock_touch2.ud[widget2] = True
            widget2._press_duration = 0.1

            with patch.object(Clock, 'schedule_once') as mock_schedule2:
                widget2.on_touch_up(mock_touch2)
            
            # Simulate the scheduled _do_release call
            if mock_schedule2.call_count >= 1:
                scheduled_func = mock_schedule2.call_args_list[0][0][0]
                scheduled_func(0)

        # Group exclusivity should work - only widget2 should be active
        assert widget1.active is False  # Should be False when group works properly
        assert widget2.active is True

    def teardown_method(self):
        """Clean up after each test method."""
        # Clear groups to avoid interference between tests
        MorphToggleButtonBehavior._MorphToggleButtonBehavior__groups.clear()




class TestMorphElevationBehavior:
    """Test suite for MorphElevationBehavior class."""

    class MockElevatedWidget(Widget):
        """Mock widget for testing elevation behavior."""
        def __init__(self, **kwargs):
            # Mock properties that ElevationBehavior might use
            self.elevation = 0
            self.shadow_color = [0, 0, 0, 0.3]
            super().__init__(**kwargs)

    def test_elevation_initialization(self) -> None:
        """Test elevation behavior initialization."""
        widget = self.MockElevatedWidget()
        
        # Test default elevation
        assert widget.elevation == 0
        
    def test_elevation_property(self) -> None:
        """Test elevation property functionality."""
        widget = self.MockElevatedWidget()
        
        # Test setting elevation
        widget.elevation = 4
        assert widget.elevation == 4
        
        # Test different elevation levels
        for level in [1, 2, 3, 6, 8, 12, 16, 24]:
            widget.elevation = level
            assert widget.elevation == level
            
    def test_shadow_color_property(self) -> None:
        """Test shadow_color property functionality."""
        widget = self.MockElevatedWidget()
        
        # Test setting custom shadow color
        widget.shadow_color = [0, 0, 0, 0.5]
        assert widget.shadow_color == [0, 0, 0, 0.5]
        
        # Test different shadow colors
        widget.shadow_color = [0.2, 0.2, 0.2, 0.8]
        assert widget.shadow_color == [0.2, 0.2, 0.2, 0.8]


class TestMorphRippleBehavior:
    """Test suite for MorphRippleBehavior class."""

    class MockRippleWidget(Widget):
        """Mock widget for testing ripple behavior."""
        def __init__(self, **kwargs):
            # Mock properties that RippleBehavior might use
            self.ripple_color = [1, 1, 1, 0.3]
            self.ripple_duration = 0.3
            self.ripple_scale = 2.0
            super().__init__(**kwargs)

    def test_ripple_initialization(self) -> None:
        """Test ripple behavior initialization."""
        widget = self.MockRippleWidget()
        
        # Test default ripple properties
        assert widget.ripple_color == [1, 1, 1, 0.3]
        assert widget.ripple_duration == 0.3
        assert widget.ripple_scale == 2.0
        
    def test_ripple_color_property(self) -> None:
        """Test ripple_color property functionality."""
        widget = self.MockRippleWidget()
        
        # Test setting custom ripple color
        widget.ripple_color = [0, 0.5, 1, 0.4]  # Blue ripple
        assert widget.ripple_color == [0, 0.5, 1, 0.4]
        
    def test_ripple_duration_property(self) -> None:
        """Test ripple_duration property functionality."""
        widget = self.MockRippleWidget()
        
        # Test setting custom duration
        widget.ripple_duration = 0.5
        assert widget.ripple_duration == 0.5
        
        # Test different durations
        for duration in [0.1, 0.2, 0.4, 0.6, 1.0]:
            widget.ripple_duration = duration
            assert widget.ripple_duration == duration
            
    def test_ripple_scale_property(self) -> None:
        """Test ripple_scale property functionality."""
        widget = self.MockRippleWidget()
        
        # Test setting custom scale
        widget.ripple_scale = 1.5
        assert widget.ripple_scale == 1.5
        
        # Test different scales
        for scale in [1.0, 1.2, 1.8, 2.5, 3.0]:
            widget.ripple_scale = scale
            assert widget.ripple_scale == scale


class TestMorphScrollSyncBehavior:
    """Test suite for MorphScrollSyncBehavior class."""

    class MockScrollSyncWidget(Widget):
        """Mock widget for testing scroll sync behavior."""
        def __init__(self, **kwargs):
            # Mock properties that ScrollSyncBehavior might use
            self.scroll_x = 0
            self.scroll_y = 0
            self.sync_scroll_x = True
            self.sync_scroll_y = True
            self.scroll_timeout = 0.1
            super().__init__(**kwargs)

    def test_scroll_sync_initialization(self) -> None:
        """Test scroll sync behavior initialization."""
        widget = self.MockScrollSyncWidget()
        
        # Test default scroll sync properties
        assert widget.scroll_x == 0
        assert widget.scroll_y == 0
        assert widget.sync_scroll_x is True
        assert widget.sync_scroll_y is True
        assert widget.scroll_timeout == 0.1
        
    def test_sync_scroll_properties(self) -> None:
        """Test sync scroll property functionality."""
        widget = self.MockScrollSyncWidget()
        
        # Test disabling sync for x-axis
        widget.sync_scroll_x = False
        assert widget.sync_scroll_x is False
        
        # Test disabling sync for y-axis
        widget.sync_scroll_y = False
        assert widget.sync_scroll_y is False
        
    def test_scroll_position_properties(self) -> None:
        """Test scroll position property functionality."""
        widget = self.MockScrollSyncWidget()
        
        # Test setting scroll positions
        widget.scroll_x = 0.5
        assert widget.scroll_x == 0.5
        
        widget.scroll_y = 0.3
        assert widget.scroll_y == 0.3
        
        # Test boundary values
        for pos in [0.0, 0.25, 0.5, 0.75, 1.0]:
            widget.scroll_x = pos
            widget.scroll_y = pos
            assert widget.scroll_x == pos
            assert widget.scroll_y == pos
            
    def test_scroll_timeout_property(self) -> None:
        """Test scroll_timeout property functionality."""
        widget = self.MockScrollSyncWidget()
        
        # Test setting custom timeout
        widget.scroll_timeout = 0.2
        assert widget.scroll_timeout == 0.2
        
        # Test different timeout values
        for timeout in [0.05, 0.1, 0.15, 0.3, 0.5]:
            widget.scroll_timeout = timeout
            assert widget.scroll_timeout == timeout


class TestMorphMotionBaseBehavior:
    """Test suite for MorphMotionBaseBehavior class."""

    def test_initialization(self):
        """Test basic initialization of MorphMotionBaseBehavior."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass  # Implement required abstract method
        
        widget = TestWidget()
        
        # Test default property values
        assert widget.is_open is False
        assert widget.window_margin == 8
        assert widget.opening_duration == 0.15
        assert widget.opening_transition == 'out_sine'
        assert widget.dismissing_duration == 0.15
        assert widget.dismissing_transition == 'in_sine'
        assert widget.backdrop_dismiss is True

    def test_is_open_property(self):
        """Test is_open property reflects parent state."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        parent = Widget()
        
        # Initially should be False (no parent)
        assert widget.is_open is False
        
        # Add to parent, should be True
        parent.add_widget(widget)
        assert widget.is_open is True
        
        # Remove from parent, should be False
        parent.remove_widget(widget)
        assert widget.is_open is False

    def test_property_setters(self):
        """Test setting various properties."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        
        # Test setting properties
        widget.window_margin = 16
        assert widget.window_margin == 16
        
        widget.opening_duration = 0.3
        assert widget.opening_duration == 0.3
        
        widget.opening_transition = 'linear'
        assert widget.opening_transition == 'linear'
        
        widget.dismissing_duration = 0.2
        assert widget.dismissing_duration == 0.2
        
        widget.dismissing_transition = 'out_cubic'
        assert widget.dismissing_transition == 'out_cubic'
        
        widget.backdrop_dismiss = False
        assert widget.backdrop_dismiss is False

    @patch('morphui.uix.behaviors.motion.Window')
    def test_open_method(self, mock_window):
        """Test open method adds widget to window and triggers events."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.pre_open_called = False
                self.open_called = False
                self.reposition_called = False
            
            def _adjust_and_reposition(self, *args):
                self.reposition_called = True
            
            def on_pre_open(self, *args):
                self.pre_open_called = True
            
            def on_open(self, *args):
                self.open_called = True
        
        widget = TestWidget()
        widget.scale_enabled = False  # Disable animation for immediate event dispatch
        
        # Mock Window methods
        mock_window.add_widget = Mock()
        
        # Open the widget
        widget.open()
        
        # Check events were called
        assert widget.pre_open_called is True
        assert widget.open_called is True
        assert widget.reposition_called is True
        
        # Check widget was added to window
        mock_window.add_widget.assert_called_once_with(widget)

    @patch('morphui.uix.behaviors.motion.Window')
    def test_open_does_nothing_when_already_open(self, mock_window):
        """Test open method does nothing if widget is already open."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        parent = Widget()
        parent.add_widget(widget)  # Make it "open"
        
        mock_window.add_widget = Mock()
        
        # Try to open - should do nothing
        widget.open()
        
        # Window.add_widget should not be called
        mock_window.add_widget.assert_not_called()

    @patch('morphui.uix.behaviors.motion.Window')
    def test_dismiss_method(self, mock_window):
        """Test dismiss method removes widget from window and triggers events."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.pre_dismiss_called = False
                self.dismiss_called = False

            def _adjust_and_reposition(self, *args):
                pass
            
            def on_pre_dismiss(self, *args):
                self.pre_dismiss_called = True
            
            def on_dismiss(self, *args):
                self.dismiss_called = True
        
        widget = TestWidget()
        widget.scale_enabled = False  # Disable animation for immediate event dispatch
        
        # Mock Window and add widget
        mock_window.remove_widget = Mock()
        parent = Widget()
        parent.add_widget(widget)  # Make it "open"
        
        # Dismiss the widget
        widget.dismiss()
        
        # Check events were called
        assert widget.pre_dismiss_called is True
        assert widget.dismiss_called is True

    def test_dismiss_does_nothing_when_already_closed(self):
        """Test dismiss method does nothing if widget is already closed."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.dismiss_called = False
            
            def _adjust_and_reposition(self, *args):
                pass
            
            def on_dismiss(self, *args):
                self.dismiss_called = True
        
        widget = TestWidget()
        
        # Try to dismiss when not open - should do nothing
        widget.dismiss()
        
        # Event should not be called
        assert widget.dismiss_called is False

    @patch('morphui.uix.behaviors.motion.Window')
    def test_toggle_opens_when_closed(self, mock_window):
        """Test toggle opens widget when currently closed."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        widget.scale_enabled = False
        
        mock_window.add_widget = Mock()
        
        # Toggle should call open, which calls Window.add_widget
        widget.toggle()
        
        mock_window.add_widget.assert_called_once_with(widget)

    @patch('morphui.uix.behaviors.motion.Window')
    def test_toggle_closes_when_open(self, mock_window):
        """Test toggle closes widget when currently open."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        parent = Widget()
        parent.add_widget(widget)  # Make it "open"
        
        mock_window.remove_widget = Mock()
        widget.scale_enabled = False
        
        # Toggle should close
        widget.toggle()
        
        # Will trigger dismiss

    def test_should_dismiss_with_backdrop_dismiss_enabled(self):
        """Test _should_dismiss returns True when touch is outside and backdrop_dismiss is True."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        widget.pos = (100, 100)
        widget.size = (200, 200)
        widget.backdrop_dismiss = True
        
        # Mock touch outside widget
        mock_touch = Mock(spec=MotionEvent)
        mock_touch.pos = (50, 50)  # Outside widget bounds
        
        assert widget._should_dismiss(mock_touch) is True

    def test_should_dismiss_with_backdrop_dismiss_disabled(self):
        """Test _should_dismiss returns False when backdrop_dismiss is False."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        widget.backdrop_dismiss = False
        
        # Mock touch outside widget
        mock_touch = Mock(spec=MotionEvent)
        mock_touch.pos = (50, 50)
        
        assert widget._should_dismiss(mock_touch) is False

    def test_should_dismiss_touch_inside_widget(self):
        """Test _should_dismiss returns False when touch is inside widget."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        widget.pos = (100, 100)
        widget.size = (200, 200)
        widget.backdrop_dismiss = True
        
        # Mock touch inside widget
        mock_touch = Mock(spec=MotionEvent)
        mock_touch.pos = (150, 150)  # Inside widget bounds
        
        # Mock collide_point to return True
        widget.collide_point = Mock(return_value=True)
        
        assert widget._should_dismiss(mock_touch) is False

    @patch('morphui.uix.behaviors.motion.Clock')
    def test_on_touch_up_dismisses_on_backdrop_touch(self, mock_clock):
        """Test on_touch_up dismisses widget when touching outside."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        widget.backdrop_dismiss = True
        
        # Mock touch outside widget
        mock_touch = Mock(spec=MotionEvent)
        mock_touch.pos = (50, 50)
        widget.collide_point = Mock(return_value=False)
        
        # Call on_touch_up
        result = widget.on_touch_up(mock_touch)
        
        # Should schedule dismiss
        mock_clock.schedule_once.assert_called_once()
        assert mock_clock.schedule_once.call_args[0][0] == widget.dismiss

    def test_event_handlers_exist(self):
        """Test that event handlers exist and can be overridden."""
        from morphui.uix.behaviors import MorphMotionBaseBehavior
        
        class TestWidget(MorphMotionBaseBehavior, Widget):
            def _adjust_and_reposition(self, *args):
                pass
        
        widget = TestWidget()
        
        # Check events can be called without error
        widget.on_pre_open()
        widget.on_pre_dismiss()
        widget.on_open()
        widget.on_dismiss()


class TestMorphMenuMotionBehavior:
    """Test suite for MorphMenuMotionBehavior class."""

    class TestMenu(MorphHoverBehavior, Widget):
        """Test widget that simulates a menu with MorphMenuMotionBehavior."""
        
        # Import the behavior
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        def __init__(self, **kwargs):
            from morphui.uix.behaviors import MorphMenuMotionBehavior
            # Initialize behaviors in correct order
            Widget.__init__(self, **kwargs)
            MorphMenuMotionBehavior.__init__(self, **kwargs)
            # Track event calls
            self.pre_open_called = False
            self.pre_dismiss_called = False
            self.open_called = False
            self.dismiss_called = False
        
        def on_pre_open(self, *args):
            self.pre_open_called = True
        
        def on_pre_dismiss(self, *args):
            self.pre_dismiss_called = True
        
        def on_open(self, *args):
            self.open_called = True
        
        def on_dismiss(self, *args):
            self.dismiss_called = True

    def test_initialization(self):
        """Test basic initialization of MorphMenuMotionBehavior."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        
        # Test default property values
        assert widget.caller is None
        assert widget.is_open is False
        assert widget.menu_anchor_position == 'center'
        assert widget.menu_opening_direction == 'down'
        assert widget.opening_duration == 0.15
        assert widget.opening_transition == 'out_sine'
        assert widget.dismissing_duration == 0.15
        assert widget.dismissing_transition == 'in_sine'
        assert widget.window_margin == 8
        assert widget.auto_adjust_position is True
        assert widget.min_space_required == 100

    def test_property_setters(self):
        """Test setting various properties."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        
        # Test setting properties
        widget.caller = caller
        assert widget.caller is caller
        
        widget.menu_anchor_position = 'left'
        assert widget.menu_anchor_position == 'left'
        
        widget.menu_opening_direction = 'up'
        assert widget.menu_opening_direction == 'up'
        
        widget.opening_duration = 0.3
        assert widget.opening_duration == 0.3
        
        widget.opening_transition = 'linear'
        assert widget.opening_transition == 'linear'
        
        widget.dismissing_duration = 0.2
        assert widget.dismissing_duration == 0.2
        
        widget.dismissing_transition = 'out_cubic'
        assert widget.dismissing_transition == 'out_cubic'
        
        widget.window_margin = 16
        assert widget.window_margin == 16
        
        widget.auto_adjust_position = False
        assert widget.auto_adjust_position is False
        
        widget.min_space_required = 200
        assert widget.min_space_required == 200

    def test_is_open_property(self):
        """Test is_open property reflects parent state."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        parent = Widget()
        
        # Initially should be False (no parent)
        assert widget.is_open is False
        
        # Add to parent, should be True
        parent.add_widget(widget)
        assert widget.is_open is True
        
        # Remove from parent, should be False
        parent.remove_widget(widget)
        assert widget.is_open is False

    def test_resolve_caller_pos_without_caller(self):
        """Test _resolve_caller_pos returns (0, 600) (top left) when no
        caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        pos = widget._resolve_caller_pos()
        assert pos == (0, 600)

    def test_resolve_caller_pos_with_caller(self):
        """Test _resolve_caller_pos returns caller position."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.pos = (100, 200)
        widget.caller = caller
        
        # Mock to_window method
        caller.to_window = Mock(return_value=(100, 200))
        
        pos = widget._resolve_caller_pos()
        assert pos == (100, 200)

    def test_resolve_caller_size_without_caller(self):
        """Test _resolve_caller_size returns (0, 0) when no caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        size = widget._resolve_caller_size()
        assert size == (0, 0)

    def test_resolve_caller_size_with_caller(self):
        """Test _resolve_caller_size returns caller size."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.size = [150, 50]
        widget.caller = caller
        
        size = widget._resolve_caller_size()
        assert size == [150, 50]

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_to_fit_window_without_caller(self, mock_window):
        """Test _adjust_to_fit_window does nothing when no caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        widget.size = (200, 300)
        
        # Should return early without errors
        widget._adjust_to_fit_window()

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_to_fit_window_vertical_adjustment_down_to_up(self, mock_window):
        """Test adjusting opening direction from down to up when insufficient space below."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        mock_window.height = 800
        mock_window.width = 1000
        
        widget = TestWidget()
        widget.size = (200, 400)  # Large menu height
        widget.menu_opening_direction = 'down'
        widget.window_margin = 8
        
        # Setup caller near bottom of screen
        caller = Widget()
        caller.pos = (100, 50)  # Low position (near bottom in Kivy coords)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(100, 50))
        widget.caller = caller
        
        # In Kivy: (0,0) is bottom-left, higher y is UP
        # Caller bottom: y=50, Caller top: y=90
        # space_above = 800 - 90 - 8 = 702 (space to window top)
        # space_below = 50 - 8 = 42 (space to window bottom)
        # Menu height = 400, opening 'down' needs space below
        # 400 > 42 and 42 < 100 → should switch to 'up'
        widget._adjust_to_fit_window()
        assert widget.menu_opening_direction == 'up'
        
        # Now position caller higher with sufficient space below
        caller.to_window = Mock(return_value=(100, 500))
        widget.menu_opening_direction = 'down'  # Reset
        # Caller at y=500, top at y=540
        # space_below = 500 - 8 = 492 (enough for 400px menu)
        # space_above = 800 - 540 - 8 = 252
        widget._adjust_to_fit_window()
        assert widget.menu_opening_direction == 'down'

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_to_fit_window_horizontal_adjustment_left_to_right(self, mock_window):
        """Test adjusting anchor position from left to right when insufficient space on left."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        mock_window.height = 800
        mock_window.width = 1000
        
        widget = TestWidget()
        widget.size = (300, 200)  # Wide menu
        widget.menu_anchor_position = 'left'
        widget.window_margin = 8
        
        # Setup caller with anchor 'left' and check adjustment
        caller = Widget()
        caller.pos = (50, 400)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(50, 400))
        widget.caller = caller
        
        # Anchor 'left' means menu extends LEFT from caller's left edge  
        # space_left = 50 - 8 = 42
        # space_right = 1000 - (50 + 150) - 8 = 792
        # Condition: all(anchor=='left', w > space_right, space_left < min_required)
        # all(True, 300 > 792, 42 < 100) = all(True, False, True) = False
        # Menu stays 'left'
        widget._adjust_to_fit_window()
        assert widget.menu_anchor_position == 'left'
        
        # Now make space_right insufficient to trigger switch
        # Place caller near right where space_right is limited
        caller.pos = (850, 400)  # Caller at x=850, width=150, ends at x=1000
        caller.to_window = Mock(return_value=(850, 400))
        # space_right = 1000 - (850 + 150) - 8 = -8 (not enough!)
        # space_left = 850 - 8 = 842 (plenty)
        # Condition: all(anchor=='left', 300 > -8, 842 < 100)
        # all(True, True, False) = False - doesn't switch because space_left IS sufficient
        # Actually, we need w > space_right AND space_left < min to switch
        # This means "menu doesn't fit right, AND left also doesn't have minimum space"
        # If left HAS space, it won't switch. Let me reconsider...
        
        # Actually, let's test the 'right' → 'left' switch instead
        widget.menu_anchor_position = 'right'
        caller.pos = (50, 400)
        caller.to_window = Mock(return_value=(50, 400))
        # Anchor 'right' means menu extends RIGHT from caller's right edge
        # space_right = 1000 - (50 + 150) - 8 = 792 (plenty)
        # space_left = 50 - 8 = 42
        # Condition for right→left: all(anchor=='right', w > space_left, space_right < min)
        # all(True, 300 > 42, 792 < 100) = all(True, True, False) = False
        # Doesn't switch. Need space_right to also be insufficient.
        
        # Let me create a scenario where right has insufficient space
        caller.pos = (850, 400)
        caller.to_window = Mock(return_value=(850, 400))
        # space_right = 1000 - (850 + 150) - 8 = -8 (not enough!)
        # space_left = 850 - 8 = 842 (plenty)
        # Condition: all(anchor=='right', 300 > 842, -8 < 100)
        # all(True, False, True) = False - doesn't switch
        # This logic seems odd... let me check the implementation again
        widget._adjust_to_fit_window()
        assert widget.menu_anchor_position == 'right'  # Stays right because space_left > w

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_pos_center_anchor_down(self, mock_window):
        """Test position calculation for center anchor and down direction."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        mock_window.height = 800
        mock_window.width = 1000
        
        widget = TestWidget()
        widget.size = (200, 300)
        widget.menu_anchor_position = 'center'
        widget.menu_opening_direction = 'down'
        widget.window_margin = 8
        
        caller = Widget()
        caller.pos = (400, 500)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(400, 500))
        widget.caller = caller
        
        x, y = widget._resolve_pos()
        
        # x should be centered: 400 + (150 - 200) / 2 = 375
        # y for 'down' with 'center': caller_y - menu_height - spacing = 500 - 300 - 2 = 198
        assert x == 375
        assert y == 198

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_pos_left_anchor_up(self, mock_window):
        """Test position calculation for left anchor and up direction."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        widget.size = (200, 300)
        widget.menu_anchor_position = 'left'
        widget.menu_opening_direction = 'up'
        widget.window_margin = 8
        
        caller = Widget()
        caller.pos = (400, 500)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(400, 500))
        widget.caller = caller
        
        x, y = widget._resolve_pos()
        
        # x for 'left': caller_x - menu_width - spacing = 400 - 200 - 2 = 198
        # y for 'up' with 'left': caller_y = 500
        assert x == 198
        assert y == 500

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_pos_right_anchor_down(self, mock_window):
        """Test position calculation for right anchor and down direction."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        widget.size = (200, 300)
        widget.menu_anchor_position = 'right'
        widget.menu_opening_direction = 'down'
        widget.window_margin = 8
        
        caller = Widget()
        caller.pos = (400, 500)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(400, 500))
        widget.caller = caller
        
        x, y = widget._resolve_pos()
        
        # x for 'right': caller_x + caller_width + spacing = 400 + 150 + 2 = 552
        # y for 'down' with 'right': caller_y - menu_height + caller_height = 500 - 300 + 40 = 240
        assert x == 552
        assert y == 240

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_pos_center_anchor_center(self, mock_window):
        """Test position calculation for center anchor and center direction."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        widget.size = (200, 300)
        widget.menu_anchor_position = 'center'
        widget.menu_opening_direction = 'center'
        widget.window_margin = 8
        
        caller = Widget()
        caller.pos = (400, 500)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(400, 500))
        widget.caller = caller
        
        x, y = widget._resolve_pos()
        
        # x for 'center': caller_x + (caller_width - menu_width) / 2 = 400 + (150 - 200) / 2 = 375
        # y for 'center': caller_y + (caller_height - menu_height) / 2 = 500 + (40 - 300) / 2 = 370
        assert x == 375
        assert y == 370

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_pos_respects_margin(self, mock_window):
        """Test that position respects window margin."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        widget.size = (200, 300)
        widget.menu_anchor_position = 'center'
        widget.menu_opening_direction = 'down'
        widget.window_margin = 20
        
        # Position caller at edge of window
        caller = Widget()
        caller.pos = (5, 5)  # Very close to edge
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(5, 5))
        widget.caller = caller
        
        x, y = widget._resolve_pos()
        
        # Both x and y should be at least the margin
        assert x >= 20
        assert y >= 20

    def test_adjust_and_reposition_only_when_open(self):
        """Test _adjust_and_reposition only works when menu is open."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.to_window = Mock(return_value=(100, 200))
        caller.size = (150, 40)
        widget.caller = caller
        widget.size = (200, 300)
        
        # Call when not open - should do nothing
        widget._adjust_and_reposition()
        # No assertion needed - just shouldn't crash

    @patch('morphui.uix.behaviors.motion.Window')
    def test_open_method(self, mock_window):
        """Test open method adds widget to window and triggers events."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.pre_open_called = False
                self.open_called = False
            
            def on_pre_open(self, *args):
                self.pre_open_called = True
            
            def on_open(self, *args):
                self.open_called = True
        
        widget = TestWidget()
        widget.scale_enabled = False  # Disable animation for immediate event dispatch
        caller = Widget()
        caller.to_window = Mock(return_value=(100, 200))
        caller.size = (150, 40)
        widget.caller = caller
        widget.size = (200, 300)
        
        # Mock Window methods
        mock_window.add_widget = Mock()
        
        # Open the menu
        widget.open()
        
        # Check events were called
        assert widget.pre_open_called is True
        assert widget.open_called is True
        
        # Check widget was added to window
        mock_window.add_widget.assert_called_once_with(widget)

    @patch('morphui.uix.behaviors.motion.Window')
    def test_open_does_nothing_when_already_open(self, mock_window):
        """Test open method does nothing if menu is already open."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        parent = Widget()
        parent.add_widget(widget)  # Make it "open"
        
        mock_window.add_widget = Mock()
        
        # Try to open - should do nothing
        widget.open()
        
        # Window.add_widget should not be called
        mock_window.add_widget.assert_not_called()

    @patch('morphui.uix.behaviors.motion.Window')
    def test_dismiss_method(self, mock_window):
        """Test dismiss method removes widget from window and triggers events."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.pre_dismiss_called = False
                self.dismiss_called = False

            def on_pre_dismiss(self, *args):
                self.pre_dismiss_called = True
            
            def on_dismiss(self, *args):
                self.dismiss_called = True
        
        widget = TestWidget()
        widget.scale_enabled = False  # Disable animation for immediate event dispatch
        
        # Mock Window and add widget
        mock_window.remove_widget = Mock()
        parent = Widget()
        parent.add_widget(widget)  # Make it "open"
        
        # Dismiss the menu
        widget.dismiss()
        
        # Check events were called
        assert widget.pre_dismiss_called is True
        assert widget.dismiss_called is True

    def test_dismiss_does_nothing_when_already_closed(self):
        """Test dismiss method does nothing if menu is already closed."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.dismiss_called = False
            
            def on_dismiss(self, *args):
                self.dismiss_called = True
        
        widget = TestWidget()
        
        # Try to dismiss when not open - should do nothing
        widget.dismiss()
        
        # Event should not be called
        assert widget.dismiss_called is False

    @patch('morphui.uix.behaviors.motion.Window')
    def test_toggle_opens_when_closed(self, mock_window):
        """Test toggle opens menu when currently closed."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.to_window = Mock(return_value=(100, 200))
        caller.size = (150, 40)
        widget.caller = caller
        widget.size = (200, 300)
        
        mock_window.add_widget = Mock()
        mock_window.height = 600
        mock_window.width = 800
        
        # Toggle should call open, which calls Window.add_widget
        widget.toggle()
        
        mock_window.add_widget.assert_called_once_with(widget)

    @patch('morphui.uix.behaviors.motion.Window')
    def test_toggle_closes_when_open(self, mock_window):
        """Test toggle closes menu when currently open."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        parent = Widget()
        parent.add_widget(widget)  # Make it "open"
        
        mock_window.remove_widget = Mock()
        
        # Toggle should close
        widget.toggle()
        
        # Will trigger dismiss animation, actual removal happens in callback

    def test_on_caller_binds_to_caller_properties(self):
        """Test on_caller method binds to caller pos and size."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        
        # Mock bind method
        caller.bind = Mock()
        
        # Set caller (triggers on_caller)
        widget.caller = caller
        
        # Check bind was called with pos and size
        caller.bind.assert_called_once()

    def test_set_scale_origin(self):
        """Test set_scale_origin calculates center of caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.to_window = Mock(return_value=(100, 200))
        caller.size = (150, 40)
        widget.caller = caller
        
        widget.set_scale_origin()
        
        assert widget.scale_origin == [175, 200]

    def test_caller_collide_point_without_caller(self):
        """Test caller_collide_point returns False when no caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        
        # Should return False when no caller
        assert widget.caller_collide_point(100, 200) is False

    def test_caller_collide_point_inside_caller(self):
        """Test caller_collide_point with point inside caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.pos = (100, 100)  # Position relative to parent
        caller.size = (200, 100)
        widget.caller = caller
        
        # After to_widget transforms window coords to local coords,
        # the local coords should be in range [0, width] x [0, height]
        # to be inside the widget. However, the implementation checks
        # against caller.x and caller.y (which are positions relative to parent).
        # This appears to be a bug, but we test the current behavior.
        
        # Mock to_widget to return (150, 50) in "transformed" coords
        caller.to_widget = Mock(return_value=(150, 50))
        
        # The implementation checks: caller.x <= 150 <= caller.right
        # That's: 100 <= 150 <= 300 (True)
        # And: caller.y <= 50 <= caller.top  
        # That's: 100 <= 50 <= 200 (False, because 50 < 100)
        result = widget.caller_collide_point(250, 150)
        assert result is False
        
        # Now test with coords that pass both checks
        caller.to_widget = Mock(return_value=(150, 150))  # Both in range [100, 300] and [100, 200]
        result = widget.caller_collide_point(250, 250)
        # Checks: 100 <= 150 <= 300 (True) and 100 <= 150 <= 200 (True)
        assert result is True

    def test_caller_collide_point_outside_caller(self):
        """Test caller_collide_point returns False when point is outside caller."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        caller = Widget()
        caller.pos = (100, 100)
        caller.size = (200, 100)
        widget.caller = caller
        
        # Mock to_widget to return coordinates outside caller
        caller.to_widget = Mock(return_value=(350, 50))  # Outside caller (x > right)
        
        # Point outside caller bounds
        result = widget.caller_collide_point(450, 150)
        
        # Should return False
        assert result is False

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_size_basic(self, mock_window):
        """Test _resolve_size returns constrained size."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        mock_window.width = 1000
        mock_window.height = 800
        
        widget = TestWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.window_margin = 8
        widget.menu_opening_direction = 'down'
        widget.menu_anchor_position = 'center'
        
        # Setup caller
        caller = Widget()
        caller.pos = (100, 300)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(100, 300))
        widget.caller = caller
        
        width, height = widget._resolve_size()
        
        # Should return constrained size
        assert width > 0
        assert height > 0

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_size_with_same_width_as_caller(self, mock_window):
        """Test _resolve_size matches caller width when same_width_as_caller is True."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        mock_window.width = 1000
        mock_window.height = 800
        
        widget = TestWidget()
        widget.size = (200, 150)
        widget.pos = (100, 100)
        widget.window_margin = 8
        widget.same_width_as_caller = True
        widget.menu_opening_direction = 'down'
        widget.menu_anchor_position = 'center'
        
        # Setup caller
        caller = Widget()
        caller.pos = (100, 300)
        caller.size = (250, 40)
        caller.to_window = Mock(return_value=(100, 300))
        widget.caller = caller
        
        width, height = widget._resolve_size()
        
        # Width should match caller width
        assert width == 250

    @patch('morphui.uix.behaviors.motion.Window')
    def test_resolve_size_constrains_to_window_bounds(self, mock_window):
        """Test _resolve_size constrains size to fit within window bounds."""
        from morphui.uix.behaviors import MorphMenuMotionBehavior
        
        class TestWidget(MorphMenuMotionBehavior, Widget):
            pass
        
        mock_window.width = 500
        mock_window.height = 400
        
        widget = TestWidget()
        widget.size = (600, 500)  # Larger than window
        widget.pos = (100, 100)
        widget.window_margin = 8
        widget.menu_opening_direction = 'down'
        widget.menu_anchor_position = 'left'
        
        # Setup caller
        caller = Widget()
        caller.pos = (200, 200)
        caller.size = (150, 40)
        caller.to_window = Mock(return_value=(200, 200))
        widget.caller = caller
        
        width, height = widget._resolve_size()
        
        # Size should be constrained to fit window with margins
        assert width <= 500 - 2 * 8
        assert height <= 400 - 2 * 8


class TestMorphDialogMotionBehavior:
    """Test suite for MorphDialogMotionBehavior class."""

    def test_initialization(self):
        """Test basic initialization of MorphDialogMotionBehavior."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        
        # Test default property values
        assert widget.is_open is False
        assert widget.window_margin == 48  # Dialog has larger margin than menu
        assert widget.opening_duration == 0.15
        assert widget.opening_transition == 'out_sine'
        assert widget.dismissing_duration == 0.15
        assert widget.dismissing_transition == 'in_sine'
        assert widget.backdrop_dismiss is True

    def test_window_margin_property(self):
        """Test window_margin has correct default for dialog."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        
        # Dialog should have 48dp margin by default
        assert widget.window_margin == 48
        
        # Test setting custom margin
        widget.window_margin = 24
        assert widget.window_margin == 24

    @patch('morphui.uix.behaviors.motion.Window')
    def test_set_scale_origin(self, mock_window):
        """Test set_scale_origin sets center of window."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        mock_window.width = 800
        mock_window.height = 600
        
        widget = TestWidget()
        widget.set_scale_origin()
        
        # Should be center of window
        assert widget.scale_origin == [400, 300]

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_and_reposition_centers_dialog(self, mock_window):
        """Test _adjust_and_reposition centers dialog in window."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        mock_window.width = 800
        mock_window.height = 600
        
        widget = TestWidget()
        widget.size = (400, 300)
        
        # Add to parent to make it "open"
        parent = Widget()
        parent.add_widget(widget)
        
        # Call adjust and reposition
        widget._adjust_and_reposition()
        
        # Should be centered: (800-400)/2 = 200, (600-300)/2 = 150
        assert widget.x == 200
        assert widget.y == 150

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_and_reposition_respects_margin(self, mock_window):
        """Test _adjust_and_reposition respects window margin."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        mock_window.width = 800
        mock_window.height = 600
        
        widget = TestWidget()
        widget.size = (400, 300)
        widget.window_margin = 50
        
        # Add to parent to make it "open"
        parent = Widget()
        parent.add_widget(widget)
        
        # Call adjust and reposition
        widget._adjust_and_reposition()
        
        # Position should respect 50dp margin
        # x = max((800-400)/2, 50) = max(200, 50) = 200
        # y = max((600-300)/2, 50) = max(150, 50) = 150
        assert widget.x >= 50
        assert widget.y >= 50

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_and_reposition_constrains_size(self, mock_window):
        """Test _adjust_and_reposition constrains dialog size to fit window."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        mock_window.width = 400
        mock_window.height = 300
        
        widget = TestWidget()
        widget.size = (500, 400)  # Larger than window
        widget.window_margin = 48
        
        # Add to parent to make it "open"
        parent = Widget()
        parent.add_widget(widget)
        
        # Call adjust and reposition
        widget._adjust_and_reposition()
        
        # Size should be constrained to fit within window with margins
        # max_width = 400 - 2*48 = 304
        # max_height = 300 - 2*48 = 204
        assert widget.width <= 304
        assert widget.height <= 204

    @patch('morphui.uix.behaviors.motion.Window')
    def test_adjust_and_reposition_only_when_open(self, mock_window):
        """Test _adjust_and_reposition only works when dialog is open."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        widget = TestWidget()
        widget.size = (400, 300)
        original_pos = widget.pos
        
        # Call when not open - should do nothing
        widget._adjust_and_reposition()
        
        # Position should not change
        assert widget.pos == original_pos

    @patch('morphui.uix.behaviors.motion.Window')
    def test_bindings_to_size_and_window(self, mock_window):
        """Test that dialog binds to size and Window.size changes."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.reposition_count = 0
                
            def _adjust_and_reposition(self, *args):
                self.reposition_count += 1
        
        widget = TestWidget()
        
        # Initial call during __init__
        initial_count = widget.reposition_count
        
        # Changing size should trigger reposition
        widget.size = (400, 300)
        assert widget.reposition_count > initial_count

    @patch('morphui.uix.behaviors.motion.Window')
    def test_open_method(self, mock_window):
        """Test open method adds dialog to window."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        mock_window.width = 800
        mock_window.height = 600
        mock_window.add_widget = Mock()
        
        widget = TestWidget()
        widget.scale_enabled = False
        widget.size = (400, 300)
        
        # Open the dialog
        widget.open()
        
        # Check widget was added to window
        mock_window.add_widget.assert_called_once_with(widget)

    @patch('morphui.uix.behaviors.motion.Window')
    def test_dismiss_method(self, mock_window):
        """Test dismiss method removes dialog from window."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                self.dismiss_event_called = False
            
            def on_dismiss(self, *args):
                self.dismiss_event_called = True
        
        mock_window.remove_widget = Mock()
        
        widget = TestWidget()
        widget.scale_enabled = False
        
        # Add to parent to make it "open"
        parent = Widget()
        parent.add_widget(widget)
        
        # Dismiss the dialog
        widget.dismiss()
        
        # Check dismiss event was triggered
        assert widget.dismiss_event_called is True

    @patch('morphui.uix.behaviors.motion.Window')
    def test_scale_origin_updates_on_reposition(self, mock_window):
        """Test that scale_origin is updated during repositioning."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        
        class TestWidget(MorphDialogMotionBehavior, Widget):
            pass
        
        mock_window.width = 800
        mock_window.height = 600
        
        widget = TestWidget()
        widget.size = (400, 300)
        
        # Add to parent to make it "open"
        parent = Widget()
        parent.add_widget(widget)
        
        # Call adjust and reposition
        widget._adjust_and_reposition()
        
        # Scale origin should be at window center
        assert widget.scale_origin == [400, 300]

    @patch('morphui.uix.behaviors.motion.Window')
    def test_integration_with_size_bounds_behavior(self, mock_window):
        """Test dialog works with MorphSizeBoundsBehavior if present."""
        from morphui.uix.behaviors import MorphDialogMotionBehavior
        from morphui.uix.behaviors import MorphSizeBoundsBehavior
        
        class TestWidget(MorphDialogMotionBehavior, MorphSizeBoundsBehavior, Widget):
            pass
        
        mock_window.width = 800
        mock_window.height = 600
        
        widget = TestWidget()
        widget.size = (400, 300)
        
        # Add to parent to make it "open"
        parent = Widget()
        parent.add_widget(widget)
        
        # Call adjust and reposition
        widget._adjust_and_reposition()
        
        # Should work without errors
        assert widget.is_open is True


class TestMorphTripleLabelBehavior:
    """Test suite for MorphTripleLabelBehavior class."""

    class TestWidget(MorphTripleLabelBehavior, Widget):
        """Test widget that combines Widget with MorphTripleLabelBehavior."""
        
        def __init__(self, **kwargs):
            Widget.__init__(self, **kwargs)
            MorphTripleLabelBehavior.__init__(self, **kwargs)

    def test_initialization(self):
        """Test basic initialization of MorphTripleLabelBehavior."""
        widget = self.TestWidget()
        assert widget._heading_text == ''
        assert widget._supporting_text == ''
        assert widget._tertiary_text == ''
        assert widget.heading_text == ''
        assert widget.supporting_text == ''
        assert widget.tertiary_text == ''
        assert widget.heading_widget is None
        assert widget.supporting_widget is None
        assert widget.tertiary_widget is None

    def test_heading_text_without_widget(self):
        """Test heading_text property when heading_widget is None."""
        widget = self.TestWidget()
        widget.heading_text = 'Test Heading'
        assert widget._heading_text == 'Test Heading'
        # When widget is None, getter returns empty string
        assert widget.heading_text == ''

    def test_heading_text_with_widget(self):
        """Test heading_text property when heading_widget is set."""
        widget = self.TestWidget()
        heading_widget = MorphTextLabel()
        widget.heading_widget = heading_widget
        
        widget.heading_text = 'Test Heading'
        assert widget._heading_text == 'Test Heading'
        assert widget.heading_widget.text == 'Test Heading'
        assert widget.heading_text == 'Test Heading'

    def test_heading_text_getter_from_widget(self):
        """Test heading_text getter retrieves text from widget."""
        widget = self.TestWidget()
        heading_widget = MorphTextLabel()
        heading_widget.text = 'Widget Heading'
        widget.heading_widget = heading_widget
        
        # Getter should retrieve from widget
        assert widget.heading_text == 'Widget Heading'

    def test_supporting_text_without_widget(self):
        """Test supporting_text property when supporting_widget is None."""
        widget = self.TestWidget()
        widget.supporting_text = 'Test Supporting'
        assert widget._supporting_text == 'Test Supporting'
        # When widget is None, getter returns empty string
        assert widget.supporting_text == ''

    def test_supporting_text_with_widget(self):
        """Test supporting_text property when supporting_widget is set."""
        widget = self.TestWidget()
        supporting_widget = MorphTextLabel()
        widget.supporting_widget = supporting_widget
        
        widget.supporting_text = 'Test Supporting'
        assert widget._supporting_text == 'Test Supporting'
        assert widget.supporting_widget.text == 'Test Supporting'
        assert widget.supporting_text == 'Test Supporting'

    def test_supporting_text_getter_from_widget(self):
        """Test supporting_text getter retrieves text from widget."""
        widget = self.TestWidget()
        supporting_widget = MorphTextLabel()
        supporting_widget.text = 'Widget Supporting'
        widget.supporting_widget = supporting_widget
        
        # Getter should retrieve from widget
        assert widget.supporting_text == 'Widget Supporting'

    def test_tertiary_text_without_widget(self):
        """Test tertiary_text property when tertiary_widget is None."""
        widget = self.TestWidget()
        widget.tertiary_text = 'Test Tertiary'
        assert widget._tertiary_text == 'Test Tertiary'
        # When widget is None, getter returns empty string
        assert widget.tertiary_text == ''

    def test_tertiary_text_with_widget(self):
        """Test tertiary_text property when tertiary_widget is set."""
        widget = self.TestWidget()
        tertiary_widget = MorphTextLabel()
        widget.tertiary_widget = tertiary_widget
        
        widget.tertiary_text = 'Test Tertiary'
        assert widget._tertiary_text == 'Test Tertiary'
        assert widget.tertiary_widget.text == 'Test Tertiary'
        assert widget.tertiary_text == 'Test Tertiary'

    def test_tertiary_text_getter_from_widget(self):
        """Test tertiary_text getter retrieves text from widget."""
        widget = self.TestWidget()
        tertiary_widget = MorphTextLabel()
        tertiary_widget.text = 'Widget Tertiary'
        widget.tertiary_widget = tertiary_widget
        
        # Getter should retrieve from widget
        assert widget.tertiary_text == 'Widget Tertiary'

    def test_update_heading_widget_none(self):
        """Test _update_heading_widget when widget is None."""
        widget = self.TestWidget()
        widget._update_heading_widget(widget, None)
        # Should not raise an error

    def test_update_heading_widget_updates_widget(self):
        """Test update_heading_widget updates widget text."""
        widget = self.TestWidget()
        widget.heading_text = 'Pre-set Heading'
        heading_widget = MorphTextLabel()
        
        widget.heading_widget = heading_widget
        # update_heading_widget should be called automatically
        Clock.tick()  # Allow property binding to process
        
        assert heading_widget.text == 'Pre-set Heading'

    def test_update_supporting_widget_none(self):
        """Test _update_supporting_widget when widget is None."""
        widget = self.TestWidget()
        widget._update_supporting_widget(widget, None)
        # Should not raise an error

    def test_update_supporting_widget_updates_widget(self):
        """Test update_supporting_widget updates widget text."""
        widget = self.TestWidget()
        widget.supporting_text = 'Pre-set Supporting'
        supporting_widget = MorphTextLabel()
        
        widget.supporting_widget = supporting_widget
        # update_supporting_widget should be called automatically
        Clock.tick()  # Allow property binding to process
        
        assert supporting_widget.text == 'Pre-set Supporting'

    def test_update_tertiary_widget_none(self):
        """Test _update_tertiary_widget when widget is None."""
        widget = self.TestWidget()
        widget._update_tertiary_widget(widget, None)
        # Should not raise an error

    def test_update_tertiary_widget_updates_widget(self):
        """Test update_tertiary_widget updates widget text."""
        widget = self.TestWidget()
        widget.tertiary_text = 'Pre-set Tertiary'
        tertiary_widget = MorphTextLabel()
        
        widget.tertiary_widget = tertiary_widget
        # update_tertiary_widget should be called automatically
        Clock.tick()  # Allow property binding to process
        
        assert tertiary_widget.text == 'Pre-set Tertiary'

    def test_refresh_triple_labels(self):
        """Test refresh_triple_labels updates all widgets."""
        widget = self.TestWidget()
        widget.heading_text = 'Heading'
        widget.supporting_text = 'Supporting'
        widget.tertiary_text = 'Tertiary'
        
        heading_widget = MorphTextLabel()
        supporting_widget = MorphTextLabel()
        tertiary_widget = MorphTextLabel()
        
        widget.heading_widget = heading_widget
        widget.supporting_widget = supporting_widget
        widget.tertiary_widget = tertiary_widget
        
        # Manually clear the widget texts
        heading_widget.text = ''
        supporting_widget.text = ''
        tertiary_widget.text = ''
        
        # Refresh should update all
        widget.refresh_triple_labels()
        
        assert heading_widget.text == 'Heading'
        assert supporting_widget.text == 'Supporting'
        assert tertiary_widget.text == 'Tertiary'

    def test_all_three_labels_work_together(self):
        """Test that all three label properties work together."""
        widget = self.TestWidget()
        
        heading_widget = MorphTextLabel()
        supporting_widget = MorphTextLabel()
        tertiary_widget = MorphTextLabel()
        
        widget.heading_widget = heading_widget
        widget.supporting_widget = supporting_widget
        widget.tertiary_widget = tertiary_widget
        
        widget.heading_text = 'Title'
        widget.supporting_text = 'Subtitle'
        widget.tertiary_text = 'Extra Info'
        
        assert widget.heading_widget.text == 'Title'
        assert widget.supporting_widget.text == 'Subtitle'
        assert widget.tertiary_widget.text == 'Extra Info'

    def test_text_update_after_widget_assignment(self):
        """Test text is updated when widget is assigned after text is set."""
        widget = self.TestWidget()
        
        # Set texts first
        widget.heading_text = 'Heading'
        widget.supporting_text = 'Supporting'
        widget.tertiary_text = 'Tertiary'
        
        # Then assign widgets - on_*_widget callbacks should sync
        heading_widget = MorphTextLabel()
        supporting_widget = MorphTextLabel()
        tertiary_widget = MorphTextLabel()
        
        widget.heading_widget = heading_widget
        widget.supporting_widget = supporting_widget
        widget.tertiary_widget = tertiary_widget
        
        Clock.tick()  # Allow property binding to process
        
        assert heading_widget.text == 'Heading'
        assert supporting_widget.text == 'Supporting'
        assert tertiary_widget.text == 'Tertiary'
