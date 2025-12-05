# Visual Components - Main import module for backward compatibility
# This file re-exports all visual components from their respective modules

from visual_base import VisualGate, InputPort, OutputPort
from visual_gates import VisualAndGate, VisualOrGate, VisualNotGate
from visual_switch import VisualSwitch
from visual_led import VisualLED
from visual_wire import Wire, TempWire

__all__ = [
    'VisualGate',
    'InputPort',
    'OutputPort',
    'VisualAndGate',
    'VisualOrGate',
    'VisualNotGate',
    'VisualSwitch',
    'VisualLED',
    'Wire',
    'TempWire',
]
