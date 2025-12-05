# Visual Gates - Logic gate visual components

from PyQt6.QtCore import QPointF
from visual_base import VisualGate


class VisualAndGate(VisualGate):
    def __init__(self, logic_component, name="AND"):
        super().__init__(logic_component, name)


class VisualOrGate(VisualGate):
    def __init__(self, logic_component, name="OR"):
        super().__init__(logic_component, name)


class VisualNotGate(VisualGate):
    def __init__(self, logic_component, name="NOT"):
        super().__init__(logic_component, name)
        # NOT gate only has 1 input
        # Remove the second input port created by base class
        if len(self.input_ports) > 1:
            # Remove from parent (this works even before being added to scene)
            second_port = self.input_ports.pop()
            second_port.setParentItem(None)
            # Re-center the remaining input port
            self.input_ports[0].setPos(0, self.height / 2 - 5)
