"""
Entry point for the Rush Hour puzzle game application.
Provides both GUI mode for interactive play and test mode for algorithm comparison.
"""

import sys
from typing import List, Tuple
from models import Board
from solvers import BFSSolver, DFSSolver, UCSSolver, AStarSolver
from gui import RushHourGUI
from map_loader import MapLoader
import threading

sys.setrecursionlimit(20000)  # Increase recursion limit for deep searches
threading.stack_size(2 ** 27)  # Increase thread stack size for deep recursion

def test_solvers() -> None:
    """
    Placeholder for testing and comparing search algorithms.
    Currently not implemented.
    """
    pass


def main() -> None:
    """
    Main entry point for the Rush Hour puzzle solver.
    Launches the GUI for interactive gameplay.
    """
    print("Running Rush Hour Solver...")
    gui = RushHourGUI()
    gui.run()


if __name__ == "__main__":
    main()