Rush Hour Puzzle Game - Source Code Backbone
==========================================

This is a skeleton implementation of the Rush Hour puzzle game.
All classes and functions are defined with empty bodies and descriptive docstrings.

Project Structure:
-----------------
- models.py: Core game data structures (Vehicle, Board, State)
- solvers.py: Search algorithm implementations (BFS, DFS, UCS, A*)
- gui.py: Pygame-based graphical user interface
- map_loader.py: Map file loading/saving functionality
- main.py: Application entry point
- Map/: Directory for puzzle configuration files

To implement:
------------
1. Fill in the empty class methods in models.py
2. Implement search algorithms in solvers.py
3. Build the GUI components in gui.py
4. Add file I/O logic in map_loader.py
5. Connect everything in main.py

Game Rules:
----------
- 6x6 grid board
- Goal: Move the red vehicle to the exit at position (5, 2)
- Vehicles can only move along their orientation (horizontal/vertical)
- Vehicles cannot overlap or move through each other

Running the Application:
-----------------------
1. Install dependencies: pip install -r requirements.txt
2. GUI mode: python main.py
3. Test mode: python main.py --test