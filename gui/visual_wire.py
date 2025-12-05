# Visual Wire - Wire connection components

from PyQt6.QtWidgets import QGraphicsItem, QGraphicsPathItem
from PyQt6.QtGui import QPainter, QColor, QPen, QPainterPath
from PyQt6.QtCore import Qt


class TempWire(QGraphicsPathItem):
    """
    Temporary wire shown during the drawing process.
    Provides visual feedback as user drags from output to input port.
    """
    def __init__(self, start_pos, end_pos):
        super().__init__()
        self.start_pos = start_pos
        self.end_pos = end_pos
        
        # Visual styling - dashed line to indicate temporary state
        pen = QPen(QColor(100, 100, 255), 2, Qt.PenStyle.DashLine)
        self.setPen(pen)
        self.setZValue(-1)  # Draw behind gates
        
        self.update_path()
    
    def update_end_point(self, new_end_pos):
        """Update the end point of the temporary wire."""
        self.end_pos = new_end_pos
        self.update_path()
    
    def update_path(self):
        """Update the wire path."""
        path = QPainterPath()
        path.moveTo(self.start_pos)
        path.lineTo(self.end_pos)
        self.setPath(path)


class Wire(QGraphicsPathItem):
    """
    Visual connection between an output port and an input port.
    Represents a signal connection in the circuit.
    """
    def __init__(self, source_port, target_port):
        super().__init__()
        self.source_port = source_port  # OutputPort
        self.target_port = target_port  # InputPort
        
        # Visual styling
        self.setPen(QPen(Qt.GlobalColor.gray, 3))
        self.setZValue(-1)  # Draw behind gates
        
        # Make wire selectable and focusable for deletion
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsFocusable)
        
        # Register with ports
        source_port.add_wire(self)
        target_port.connected_wire = self
        
        # Draw initial path
        self.update_path()
    
    def update_path(self):
        """Update the wire path based on current port positions."""
        start = self.source_port.get_scene_center()
        end = self.target_port.get_scene_center()
        
        # Create a simple straight line path
        path = QPainterPath()
        path.moveTo(start)
        path.lineTo(end)
        self.setPath(path)
        
        # Update color based on signal state
        if self.source_port.parent_gate.logic.output_value:
            self.setPen(QPen(QColor(100, 255, 100), 3))  # Green for True
        else:
            self.setPen(QPen(Qt.GlobalColor.gray, 3))  # Gray for False
    
    def keyPressEvent(self, event):
        """Handle key press events for wire deletion."""
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_wire()
            event.accept()
        else:
            super().keyPressEvent(event)
    
    def delete_wire(self):
        """
        Delete this wire and clean up both frontend and backend connections.
        """
        # Remove from backend (disconnect the logic components)
        target_logic = self.target_port.parent_gate.logic
        source_logic = self.source_port.parent_gate.logic
        target_logic.remove_input(source_logic)
        
        # Remove from frontend (ports)
        self.source_port.remove_wire(self)
        self.target_port.connected_wire = None
        
        # Remove from scene
        scene = self.scene()
        if scene:
            scene.removeItem(self)
            
            # Trigger simulation update
            if scene.views() and hasattr(scene.views()[0], 'run_simulation'):
                scene.views()[0].run_simulation()
        
        print("Wire deleted and backend disconnected")
