# Model Layer - Backend Logic Components
# Implements the logic circuit components following MVC architecture

class Component:
    """
    Base class for all circuit components.
    Defines the interface that all components must implement.
    """
    def __init__(self):
        self.inputs = []  # List of Component references connected to this component
        self.output_value = False  # Cached output state
        self.max_inputs = 2  # Default max inputs (can be overridden)
    
    def add_input(self, source_component):
        """
        Add an input connection from another component.
        Enforces the maximum input limit.
        
        Args:
            source_component: The Component object to connect as input
            
        Raises:
            ValueError: If maximum input limit is exceeded
        """
        if len(self.inputs) >= self.max_inputs:
            raise ValueError(f"Cannot add input: {self.__class__.__name__} already has {self.max_inputs} input(s)")
        self.inputs.append(source_component)
    
    def remove_input(self, source_component):
        """Remove an input connection."""
        if source_component in self.inputs:
            self.inputs.remove(source_component)
    
    def get_output(self):
        """
        Get the current output value of this component.
        Calls evaluate() to update the cached value first.
        
        Returns:
            bool: The output state (True/False)
        """
        self.evaluate()
        return self.output_value
    
    def evaluate(self):
        """
        Calculate and cache the output value based on inputs.
        Must be overridden by subclasses.
        """
        raise NotImplementedError("Subclasses must implement evaluate()")
    
    def get_expression(self):
        """
        Get the Boolean algebra expression for this component.
        Must be overridden by subclasses.
        
        Returns:
            str: Boolean expression (e.g., "(A AND B)")
        """
        raise NotImplementedError("Subclasses must implement get_expression()")


class Switch(Component):
    """
    Input component that can be toggled by the user.
    Represents a binary input (True/False).
    """
    def __init__(self, state=False, name="Switch"):
        super().__init__()
        self.state = state
        self.name = name
        self.max_inputs = 0  # Switches don't have inputs
    
    def toggle(self):
        """Toggle the switch state between True and False."""
        self.state = not self.state
        self.output_value = self.state
    
    def evaluate(self):
        """Switches simply output their current state."""
        self.output_value = self.state
    
    def get_expression(self):
        """Return the switch name as the expression."""
        return self.name


class AndGate(Component):
    """
    Two-input AND gate.
    Output is True only if both inputs are True.
    """
    def __init__(self):
        super().__init__()
        self.max_inputs = 2
    
    def evaluate(self):
        """
        Evaluate AND logic.
        - Empty inputs: returns False
        - Partial connections: treats missing inputs as False
        """
        if len(self.inputs) == 0:
            self.output_value = False
            return
        
        # Get values from all connected inputs
        result = True
        for input_component in self.inputs:
            result = result and input_component.get_output()
        
        self.output_value = result
    
    def get_expression(self):
        """Return Boolean expression like '(A AND B)' or '(A AND ?)'."""
        if len(self.inputs) == 0:
            return "AND(?)"
        elif len(self.inputs) == 1:
            return f"({self.inputs[0].get_expression()} AND ?)"
        else:
            return f"({self.inputs[0].get_expression()} AND {self.inputs[1].get_expression()})"


class OrGate(Component):
    """
    Two-input OR gate.
    Output is True if at least one input is True.
    """
    def __init__(self):
        super().__init__()
        self.max_inputs = 2
    
    def evaluate(self):
        """
        Evaluate OR logic.
        - Empty inputs: returns False
        - Partial connections: treats missing inputs as False
        """
        if len(self.inputs) == 0:
            self.output_value = False
            return
        
        # Get values from all connected inputs
        result = False
        for input_component in self.inputs:
            result = result or input_component.get_output()
        
        self.output_value = result
    
    def get_expression(self):
        """Return Boolean expression like '(A OR B)' or '(A OR ?)'."""
        if len(self.inputs) == 0:
            return "OR(?)"
        elif len(self.inputs) == 1:
            return f"({self.inputs[0].get_expression()} OR ?)"
        else:
            return f"({self.inputs[0].get_expression()} OR {self.inputs[1].get_expression()})"


class NotGate(Component):
    """
    Single-input NOT gate (inverter).
    Output is the inverse of the input.
    """
    def __init__(self):
        super().__init__()
        self.max_inputs = 1
    
    def evaluate(self):
        """
        Evaluate NOT logic.
        - Empty input: returns True (inverse of default False)
        """
        if len(self.inputs) == 0:
            self.output_value = True
            return
        
        self.output_value = not self.inputs[0].get_output()
    
    def get_expression(self):
        """Return Boolean expression like 'NOT A' or 'NOT ?'."""
        if len(self.inputs) == 0:
            return "NOT ?"
        else:
            return f"NOT {self.inputs[0].get_expression()}"


class LED(Component):
    """
    Output component that displays the circuit result.
    Simply passes through its input value.
    """
    def __init__(self, name="LED"):
        super().__init__()
        self.name = name
        self.max_inputs = 1
    
    def evaluate(self):
        """LED simply copies its input value."""
        if len(self.inputs) == 0:
            self.output_value = False
        else:
            self.output_value = self.inputs[0].get_output()
    
    def get_expression(self):
        """Return the expression of the connected input."""
        if len(self.inputs) == 0:
            return f"{self.name}(?)"
        else:
            return self.inputs[0].get_expression()