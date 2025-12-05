# Visual Base Components - Base classes and ports for circuit visualization

from PyQt6.QtWidgets import QGraphicsItem, QGraphicsEllipseItem
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush
from PyQt6.QtCore import Qt, QRectF, QPointF


class VisualGate(QGraphicsItem):
    """
    Base class for visual representation of logic gates.
    Links to a backend Component object and displays its state.
    """
    def __init__(self, logic_component, name, width=100, height=60):
        super().__init__()
        self.logic = logic_component  # Reference to backend Component
        self.name = name
        self.width = width
        self.height = height
        
        # Enable interaction
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Create input and output ports
        self.input_ports = []
        self.output_port = None
        self._create_ports()
    
    def _create_ports(self):
        """Create input and output port visual elements."""
        # Create 2 input ports on the left side
        port_spacing = self.height / 3
        for i in range(2):
            y_pos = port_spacing * (i + 1) - 5
            port = InputPort(self, QPointF(0, y_pos))
            self.input_ports.append(port)
        
        # Create output port on the right side
        self.output_port = OutputPort(self, QPointF(self.width, self.height / 2 - 5))
    
    def boundingRect(self):
        """Define the bounding rectangle for this item."""
        return QRectF(0, 0, self.width, self.height)
    
    def paint(self, painter, option, widget):
        """Draw the gate."""
        # Determine color based on output state
        if self.logic.output_value:
            fill_color = QColor(100, 255, 100)  # Green for True
        else:
            fill_color = QColor(200, 200, 200)  # Gray for False
        
        # Draw gate body
        painter.setBrush(QBrush(fill_color))
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.drawRect(0, 0, self.width, self.height)
        
        # Draw gate label
        painter.setPen(QPen(Qt.GlobalColor.black))
        painter.drawText(self.boundingRect(), Qt.AlignmentFlag.AlignCenter, self.name)
        
        # Draw selection border
        if self.isSelected():
            painter.setPen(QPen(Qt.GlobalColor.blue, 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(self.boundingRect())
    
    def update_visual_state(self):
        """Update the visual appearance based on backend state."""
        self.update()  # Trigger repaint
        # Update connected wires
        if self.output_port:
            self.output_port.update_wires()
    
    def itemChange(self, change, value):
        """Handle item changes, especially position changes."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # Update all connected wires when gate is moved
            for port in self.input_ports:
                if port.connected_wire:
                    port.connected_wire.update_path()
            if self.output_port:
                self.output_port.update_wires()
        return super().itemChange(change, value)


class InputPort(QGraphicsEllipseItem):
    """
    Small circle representing an input connection point on a gate.
    """
    def __init__(self, parent_gate, position):
        super().__init__(0, 0, 10, 10, parent_gate)
        self.parent_gate = parent_gate
        self.setPos(position)
        self.connected_wire = None  # Reference to connected Wire object
        
        # Visual styling
        self.setBrush(QBrush(QColor(50, 50, 200)))
        self.setPen(QPen(Qt.GlobalColor.black, 1))
    
    def get_scene_center(self):
        """Get the center position of this port in scene coordinates."""
        return self.sceneBoundingRect().center()


class OutputPort(QGraphicsEllipseItem):
    """
    Small circle representing an output connection point on a gate.
    """
    def __init__(self, parent_gate, position):
        super().__init__(0, 0, 10, 10, parent_gate)
        self.parent_gate = parent_gate
        self.setPos(position)
        self.connected_wires = []  # List of Wire objects (supports fan-out)
        
        # Visual styling
        self.setBrush(QBrush(QColor(200, 50, 50)))
        self.setPen(QPen(Qt.GlobalColor.black, 1))
        
        # Enable mouse interaction for wire drawing
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        
        # Wire drawing state
        self.drawing_wire = False
        self.temp_wire = None
    
    def get_scene_center(self):
        """Get the center position of this port in scene coordinates."""
        return self.sceneBoundingRect().center()
    
    def add_wire(self, wire):
        """Add a wire to the list of connected wires."""
        if wire not in self.connected_wires:
            self.connected_wires.append(wire)
    
    def remove_wire(self, wire):
        """Remove a wire from the list of connected wires."""
        if wire in self.connected_wires:
            self.connected_wires.remove(wire)
    
    def update_wires(self):
        """Update all connected wires (called when gate moves or state changes)."""
        for wire in self.connected_wires:
            wire.update_path()
    
    def mousePressEvent(self, event):
        """Start drawing a wire when output port is clicked."""
        if event.button() == Qt.MouseButton.LeftButton:
            # Import here to avoid circular dependency
            from visual_wire import TempWire
            
            self.drawing_wire = True
            # Create temporary wire for preview
            start_pos = self.get_scene_center()
            self.temp_wire = TempWire(start_pos, event.scenePos())
            self.scene().addItem(self.temp_wire)
            event.accept()
        else:
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Update temporary wire path as mouse moves."""
        if self.drawing_wire and self.temp_wire:
            self.temp_wire.update_end_point(event.scenePos())
            event.accept()
        else:
            super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Finish wire drawing when mouse is released."""
        if event.button() == Qt.MouseButton.LeftButton and self.drawing_wire:
            self.drawing_wire = False
            
            # Check if released on an input port
            items = self.scene().items(event.scenePos())
            target_port = None
            
            for item in items:
                if isinstance(item, InputPort) and item.parent_gate != self.parent_gate:
                    target_port = item
                    break
            
            # Remove temporary wire
            if self.temp_wire:
                self.scene().removeItem(self.temp_wire)
                self.temp_wire = None
            
            # Create permanent wire if valid target found
            if target_port:
                self._create_connection(target_port)
            
            event.accept()
        else:
            super().mouseReleaseEvent(event)
    
    def _create_connection(self, target_port):
        """
        Create a permanent wire connection to the target input port.
        Validates connection and updates both backend and frontend.
        """
        # Import here to avoid circular dependency
        from visual_wire import Wire
        
        # Check if target port already has a connection
        if target_port.connected_wire is not None:
            print(f"Connection rejected: Input port already connected")
            return
        
        # Check if target gate can accept more inputs
        target_gate_logic = target_port.parent_gate.logic
        try:
            # Try to add the connection to the backend
            target_gate_logic.add_input(self.parent_gate.logic)
            
            # If successful, create the visual wire
            wire = Wire(self, target_port)
            self.scene().addItem(wire)
            
            # Trigger simulation update
            if hasattr(self.scene().views()[0], 'run_simulation'):
                self.scene().views()[0].run_simulation()
            
            print(f"Connection created successfully")
            
        except ValueError as e:
            print(f"Connection rejected: {e}")
