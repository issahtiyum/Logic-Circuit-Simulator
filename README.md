# Logic Circuit Simulator

A robust, interactive Logic Circuit Simulator built with Python and PyQt6. This application allows users to build, simulate, and analyze digital logic circuits using a drag-and-drop interface.

![Logic Circuit Simulator Screenshot](images/screenshot.png)

## Features

*   **Interactive Canvas:** Drag and drop components (Switch, AND, OR, NOT, Output) and connect them with wires.
*   **Real-time Simulation:** Toggle switches and see the logic propagate instantly.
*   **Analysis Tools:**
    *   **Truth Table:** Automatically generates truth tables for your circuit.
    *   **Boolean Expression:** Derives the symbolic boolean expression for your output.
*   **Robust Engine:** Uses topological sorting (Kahn's Algorithm) for correct evaluation order and cycle detection.

## Prerequisites

*   Python 3.6 or higher
*   pip (Python package installer)

## Installation

1.  **Unzip the project** (if you received it as a zip file).
2.  **Open a terminal/command prompt** and navigate to the project folder.
3.  **Install dependencies** using `requirements.txt`:

    ```bash
    pip install -r requirements.txt
    ```

    *Note: If you are using a virtual environment (recommended), activate it first.*

## How to Run

1.  Navigate to the `gui` directory:

    ```bash
    cd gui
    ```

2.  Run the main application file:

    ```bash
    python final.py
    ```

    *(On some systems, you might need to use `python3` instead of `python`)*

## Project Structure

*   `gui/final.py`: The main entry point and application controller.
*   `gui/visual_*.py`: Modular visual components (View).
*   `components.py`: Backend logic classes (Model).
*   `requirements.txt`: List of dependencies.

## Usage

1.  **Add Components:** Drag items from the "Components" list on the top left to the canvas.
2.  **Connect:** Click a Red output port, drag, and release on a Blue input port.
3.  **Simulate:** Click switches to toggle them ON/OFF.
4.  **Analyze:** Check the tabs at the bottom for the Truth Table and Boolean Expression.
