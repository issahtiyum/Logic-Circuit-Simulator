# Stage 4 Demo - Advanced Simulation & Analysis
# Implements robust simulation using topological sort and cycle detection

import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QSplitter, QListWidget, 
                             QGraphicsView, QGraphicsScene, QTabWidget, 
                             QTableWidget, QTextEdit, QWidget, QVBoxLayout, QTableWidgetItem,
                             QMessageBox)
from PyQt6.QtGui import QPainter, QDrag
from PyQt6.QtCore import Qt, QMimeData

# Import backend components
sys.path.append('..')
from components import Switch, AndGate, OrGate, NotGate, LED

# Import visual components
from visual_components import (VisualSwitch, VisualGate, VisualLED, Wire, 
                              VisualAndGate, VisualOrGate, VisualNotGate)


class SimulationEngine:
    """
    Handles circuit simulation using topological sort.
    """
    def __init__(self, components):
        self.components = components
    
    def build_dependency_graph(self):
        """
        Build adjacency list representing the circuit graph.
        Returns:
            graph: Dict mapping component -> list of components that depend on it
            in_degree: Dict mapping component -> number of inputs it has
        """
        graph = {c: [] for c in self.components}
        in_degree = {c: 0 for c in self.components}
        
        for component in self.components:
            # For each input of this component
            for input_comp in component.inputs:
                if input_comp in graph:
                    graph[input_comp].append(component)
                    in_degree[component] += 1
        
        return graph, in_degree

    def get_evaluation_order(self):
        """
        Get components in topological order (Kahn's algorithm).
        Returns:
            list: Components in evaluation order
            bool: True if successful, False if cycle detected
        """
        graph, in_degree = self.build_dependency_graph()
        
        # Queue of components with 0 in-degree (Switches and unconnected gates)
        queue = [c for c in self.components if in_degree[c] == 0]
        order = []
        
        while queue:
            u = queue.pop(0)
            order.append(u)
            
            for v in graph[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)
        
        if len(order) != len(self.components):
            return None, False  # Cycle detected
            
        return order, True

    def run(self):
        """
        Run the simulation.
        Returns:
            bool: True if successful, False if cycle detected
        """
        order, success = self.get_evaluation_order()
        
        if not success:
            return False
        
        for component in order:
            component.evaluate()
            
        return True


class DraggableListWidget(QListWidget):
    """Custom ListWidget that supports dragging items."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragEnabled(True)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
    
    def startDrag(self, supportedActions):
        item = self.currentItem()
        if not item: return
        mime_data = QMimeData()
        mime_data.setText(item.text())
        drag = QDrag(self)
        drag.setMimeData(mime_data)
        drag.exec(Qt.DropAction.CopyAction)


class DropGraphicsView(QGraphicsView):
    """Custom GraphicsView that accepts dropped components."""
    def __init__(self, scene, parent_window):
        super().__init__(scene)
        self.parent_window = parent_window
        self.setAcceptDrops(True)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    def dragEnterEvent(self, event):
        if event.mimeData().hasText(): event.acceptProposedAction()
    
    def dragMoveEvent(self, event):
        if event.mimeData().hasText(): event.acceptProposedAction()
    
    def dropEvent(self, event):
        if event.mimeData().hasText():
            component_type = event.mimeData().text()
            position = self.mapToScene(event.position().toPoint())
            self.parent_window.create_component(component_type, position)
            event.acceptProposedAction()


class Stage4Demo(QMainWindow):
    """
    Stage 4: Final Application with Robust Simulation
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Logic Circuit Simulator - Final")
        self.resize(1200, 800)
        
        self.all_components = []
        self.all_visual_components = []
        self.component_counts = {"Switch": 0, "AND Gate": 0, "OR Gate": 0, "NOT Gate": 0, "LED": 0}
        
        self._create_layout()
        
        # Initialize simulation engine
        self.engine = SimulationEngine(self.all_components)
    
    def _create_layout(self):
        main_splitter = QSplitter(Qt.Orientation.Vertical)
        self.setCentralWidget(main_splitter)
        
        top_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.addWidget(top_splitter)
        
        # Left panel with two sections
        left_layout = QWidget()
        left_vbox = QVBoxLayout(left_layout)
        
        # Components toolbox (draggable) - TOP SECTION
        self.toolbox = DraggableListWidget()
        self.toolbox.addItem("Switch")
        self.toolbox.addItem("AND Gate")
        self.toolbox.addItem("OR Gate")
        self.toolbox.addItem("NOT Gate")
        self.toolbox.addItem("Output")
        left_vbox.addWidget(self.toolbox)
        
        # Instructions section (non-draggable) - BOTTOM SECTION
        self.instructions = QListWidget()
        self.instructions.addItem("Logic Circuit Simulator - Instructions")
        self.instructions.addItem("")
        self.instructions.addItem("Canvas (Center):")
        self.instructions.addItem("Build your circuit here")
        self.instructions.addItem("")
        self.instructions.addItem("Analysis (Bottom):")
        self.instructions.addItem("Made up of two tabs:")
        self.instructions.addItem("1. Truth Table: Shows all")
        self.instructions.addItem("   intermediate steps")
        self.instructions.addItem("2. Boolean Expression:")
        self.instructions.addItem("   Shows final formula")
        self.instructions.addItem("")
        self.instructions.addItem("How to Use:")
        self.instructions.addItem("")
        self.instructions.addItem("1. Add Components:")
        self.instructions.addItem("   Drag items above to")
        self.instructions.addItem("   the canvas")
        self.instructions.addItem("")
        self.instructions.addItem("2. Connect:")
        self.instructions.addItem("  - Click red output port")
        self.instructions.addItem("  - Drag to blue input port")
        self.instructions.addItem("  - Release to connect")
        self.instructions.addItem("")
        self.instructions.addItem("3. Toggle Switches:")
        self.instructions.addItem("  - Click on a switch to")
        self.instructions.addItem("    toggle ON/OFF")
        self.instructions.addItem("")
        self.instructions.addItem("4. Delete:")
        self.instructions.addItem("  - Click item to select")
        self.instructions.addItem("    (blue dashed border)")
        self.instructions.addItem("  - Press Delete/Backspace")
        left_vbox.addWidget(self.instructions)
        
        top_splitter.addWidget(left_layout)
        
        # Canvas
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, 2000, 2000)
        self.view = DropGraphicsView(self.scene, self)
        self.view.run_simulation = self.run_simulation
        top_splitter.addWidget(self.view)
        
        # Analysis Panel
        self.analysis_panel = QTabWidget()
        self.truth_table = QTableWidget()
        self.analysis_panel.addTab(self.truth_table, "Truth Table")
        self.expression_display = QTextEdit()
        self.expression_display.setReadOnly(True)
        self.analysis_panel.addTab(self.expression_display, "Boolean Expression")
        main_splitter.addWidget(self.analysis_panel)
        
        main_splitter.setSizes([600, 200])
        top_splitter.setSizes([250, 950])

    def create_component(self, component_type, position):
        backend, visual = None, None
        
        # Map "Output" to "LED" for backend
        backend_type = "LED" if component_type == "Output" else component_type
        
        self.component_counts[backend_type] = self.component_counts.get(backend_type, 0) + 1
        count = self.component_counts[backend_type]
        
        if component_type == "Switch":
            name = f"S{count}"
            backend = Switch(False, name)
            visual = VisualSwitch(backend, name)
        elif component_type == "AND Gate":
            backend = AndGate()
            backend.name = f"AND{count}"
            visual = VisualAndGate(backend, "AND")
        elif component_type == "OR Gate":
            backend = OrGate()
            backend.name = f"OR{count}"
            visual = VisualOrGate(backend, "OR")
        elif component_type == "NOT Gate":
            backend = NotGate()
            backend.name = f"NOT{count}"
            visual = VisualNotGate(backend, "NOT")
        elif component_type == "Output":
            name = f"O{count}"
            backend = LED(name)
            visual = VisualLED(backend, name)
        
        if backend and visual:
            visual.setPos(position)
            self.scene.addItem(visual)
            self.all_components.append(backend)
            self.all_visual_components.append(visual)
            self.run_simulation()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_selected_items()
            event.accept()
        else:
            super().keyPressEvent(event)
    
    def delete_selected_items(self):
        items = self.scene.selectedItems()
        if not items: return
        
        wires = [i for i in items if isinstance(i, Wire)]
        components = [i for i in items if isinstance(i, (VisualGate, VisualSwitch, VisualLED))]
        
        for wire in wires: wire.delete_wire()
        for component in components: self.delete_component(component)
        
        self.run_simulation()

    def delete_component(self, visual_item):
        # Remove connected wires
        if hasattr(visual_item, 'input_ports'):
            for port in visual_item.input_ports:
                if port.connected_wire: port.connected_wire.delete_wire()
        elif hasattr(visual_item, 'input_port'):
            if visual_item.input_port.connected_wire: visual_item.input_port.connected_wire.delete_wire()
        
        if hasattr(visual_item, 'output_port') and visual_item.output_port:
            wires = list(visual_item.output_port.connected_wires)
            for wire in wires: wire.delete_wire()
        
        if visual_item in self.all_visual_components: self.all_visual_components.remove(visual_item)
        if hasattr(visual_item, 'logic') and visual_item.logic in self.all_components: self.all_components.remove(visual_item.logic)
        self.scene.removeItem(visual_item)

    def run_simulation(self):
        """Run simulation using the engine."""
        success = self.engine.run()
        
        if not success:
            # Cycle detected
            # Visual feedback could be added here (e.g., turn wires red)
            print("Cycle detected! Simulation aborted.")
            return
        
        # Update visual states
        for visual in self.all_visual_components:
            visual.update_visual_state()
        
        # Update analysis panel
        self.update_analysis()
    
    def update_analysis(self):
        """Update truth table and expression."""
        led = next((c for c in self.all_components if isinstance(c, LED)), None)
        if not led:
            self.expression_display.setText("No Output found")
            return
        
        # Update expression with symbols
        raw_expr = led.get_expression()
        sym_expr = raw_expr.replace(" AND ", " ∧ ").replace(" OR ", " ∨ ").replace("NOT ", "¬")
        self.expression_display.setText(f"Output = {sym_expr}")
        
        switches = [c for c in self.all_components if isinstance(c, Switch)]
        
        # Get evaluation order to show columns in logical order
        eval_order, success = self.engine.get_evaluation_order()
        if not success:
            self.truth_table.setRowCount(0)
            self.truth_table.setColumnCount(1)
            self.truth_table.setHorizontalHeaderLabels(["Cycle Detected!"])
            return

        # Filter order to get intermediate gates (exclude switches, they go first)
        intermediates = [c for c in eval_order if not isinstance(c, (Switch, LED))]
        
        if 1 <= len(switches) <= 4:
            # Columns: Switches + Intermediates
            # We exclude LED if it's just copying an input that is already shown
            all_cols = switches + intermediates
            
            # If LED is not connected to anything in the list, or list is empty, we might need it?
            # But usually LED is connected to one of these. 
            # If LED is unconnected, it shows "?"
            
            # Generate headers with symbols
            col_headers = []
            for c in all_cols:
                if isinstance(c, Switch):
                    col_headers.append(c.name)
                else:
                    # Get expression and replace with symbols
                    expr = c.get_expression()
                    expr = expr.replace(" AND ", " ∧ ").replace(" OR ", " ∨ ").replace("NOT ", "¬")
                    
                    # Mark the final output column
                    if led.inputs and c == led.inputs[0]:
                        expr += " (Out)"
                    
                    col_headers.append(expr)
            
            cols = len(all_cols)
            rows = 2 ** len(switches)
            self.truth_table.setRowCount(rows)
            self.truth_table.setColumnCount(cols)
            self.truth_table.setHorizontalHeaderLabels(col_headers)
            
            orig_states = [s.state for s in switches]
            import itertools
            combinations = list(itertools.product([False, True], repeat=len(switches)))
            
            for row_idx, combo in enumerate(combinations):
                for i, state in enumerate(combo):
                    switches[i].state = state
                
                # Run logic
                self.engine.run()
                
                # Fill row
                for col_idx, component in enumerate(all_cols):
                    val = component.output_value
                    item = QTableWidgetItem(str(int(val)))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.truth_table.setItem(row_idx, col_idx, item)
            
            # Restore state
            for i, s in enumerate(switches): s.state = orig_states[i]
            self.engine.run()
            for visual in self.all_visual_components: visual.update_visual_state()


def main():
    app = QApplication(sys.argv)
    window = Stage4Demo()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
