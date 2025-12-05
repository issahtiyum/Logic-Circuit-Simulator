# Visual Switch - Switch input component

from PyQt6.QtWidgets import QGraphicsItem
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush
from PyQt6.QtCore import Qt, QRectF, QPointF
from visual_base import OutputPort


class VisualSwitch(QGraphicsItem):
    """
    Visual representation of a Switch (input component).
    Can be clicked to toggle state.
    """
    def __init__(self, logic_component, name="Switch"):
        super().__init__()
        self.logic = logic_component
        self.name = name
        self.width = 80
        self.height = 50
        
        # Enable interaction
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Track mouse press position to distinguish click from drag
        self.mouse_press_pos = None
        
        # Create output port
        self.output_port = OutputPort(self, QPointF(self.width, self.height / 2 - 5))
    
    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)
    
    def paint(self, painter, option, widget):
        """Draw the switch."""
        # Determine color based on state
        if self.logic.state:
            fill_color = QColor(100, 255, 100)  # Green for True/On
        else:
            fill_color = QColor(200, 200, 200)  # Gray for False/Off
        
        # Draw switch body
        painter.setBrush(QBrush(fill_color))
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.drawRoundedRect(0, 0, self.width, self.height, 5, 5)
        
        # Draw label
        painter.setPen(QPen(Qt.GlobalColor.black))
        state_text = "ON" if self.logic.state else "OFF"
        painter.drawText(self.boundingRect(), Qt.AlignmentFlag.AlignCenter, 
                        f"{self.name}\n{state_text}")
        
        # Draw selection border
        if self.isSelected():
            painter.setPen(QPen(Qt.GlobalColor.blue, 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(0, 0, self.width, self.height, 5, 5)
    
    def mousePressEvent(self, event):
        """Record mouse press position."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.mouse_press_pos = event.pos()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Toggle only if this was a click (not a drag)."""
        if event.button() == Qt.MouseButton.LeftButton and self.mouse_press_pos:
            # Calculate distance moved
            distance = (event.pos() - self.mouse_press_pos).manhattanLength()
            
            # Only toggle if mouse didn't move much (< 5 pixels = click, not drag)
            if distance < 5:
                self.logic.toggle()
                self.update()  # Repaint
                # Update connected wires and trigger simulation
                if self.output_port:
                    self.output_port.update_wires()
                # Trigger simulation update
                if self.scene() and self.scene().views() and hasattr(self.scene().views()[0], 'run_simulation'):
                    self.scene().views()[0].run_simulation()
            
            self.mouse_press_pos = None
        super().mouseReleaseEvent(event)
    
    def update_visual_state(self):
        """Update the visual appearance based on backend state."""
        self.update()
        # Update connected wires
        if self.output_port:
            self.output_port.update_wires()
    
    def itemChange(self, change, value):
        """Handle item changes, especially position changes."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # Update all connected wires when switch is moved
            if self.output_port:
                self.output_port.update_wires()
        return super().itemChange(change, value)
