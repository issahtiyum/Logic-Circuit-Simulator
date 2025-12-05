# Visual LED - LED output component

from PyQt6.QtWidgets import QGraphicsItem
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush
from PyQt6.QtCore import Qt, QRectF, QPointF
from visual_base import InputPort


class VisualLED(QGraphicsItem):
    """
    Visual representation of an Output (LED) component.
    """
    def __init__(self, logic_component, name="Output"):
        super().__init__()
        self.logic = logic_component
        self.name = name
        self.width = 60
        self.height = 60
        
        # Enable interaction
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Create input port
        self.input_port = InputPort(self, QPointF(0, self.height / 2 - 5))
    
    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)
    
    def paint(self, painter, option, widget):
        """Draw the LED."""
        # Determine color based on output state
        if self.logic.output_value:
            fill_color = QColor(255, 50, 50)  # Bright red for True/On
        else:
            fill_color = QColor(100, 50, 50)  # Dark red for False/Off
        
        # Draw LED circle
        painter.setBrush(QBrush(fill_color))
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.drawEllipse(10, 10, 40, 40)
        
        # Draw label
        painter.setPen(QPen(Qt.GlobalColor.black))
        painter.drawText(QRectF(0, 0, self.width, 10), 
                        Qt.AlignmentFlag.AlignCenter, self.name)
        
        # Draw selection border
        if self.isSelected():
            painter.setPen(QPen(Qt.GlobalColor.blue, 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(self.boundingRect())
    
    def update_visual_state(self):
        """Update the visual appearance based on backend state."""
        self.update()
    
    def itemChange(self, change, value):
        """Handle item changes, especially position changes."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # Update connected wire when LED is moved
            if self.input_port and self.input_port.connected_wire:
                self.input_port.connected_wire.update_path()
        return super().itemChange(change, value)
