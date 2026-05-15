"""
Map file loading and saving functionality for the Rush Hour puzzle.
Handles JSON serialization/deserialization of board configurations.
"""

import json
import os
from typing import Dict, List, Any
from models import Board, Vehicle, Orientation


class MapLoader:
    """
    Handles loading and saving of puzzle configurations.
    Maps are stored as JSON files containing vehicle definitions.
    """

    @staticmethod
    def load_from_file(filename: str) -> Board:
        """
        Load a board configuration from a JSON file.

        Args:
            filename: Path to the JSON map file.

        Returns:
            Board object with vehicles and metadata loaded.

        Raises:
            FileNotFoundError: If the file is not found.
            ValueError: If the file content is invalid.
        """
        with open(filename, 'r') as f:
            data = json.load(f)

        MapLoader._validate_map_data(data)
        board = MapLoader._parse_json_data(data)
        return board

    @staticmethod
    def save_to_file(board: Board, filename: str) -> None:
        """
        Save a board configuration to a JSON file.

        Args:
            board: The Board object to be saved.
            filename: Path to the output JSON file.
        """

        dir_path = os.path.dirname(filename)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

        with open(filename, 'w') as f:
            data = {
                'size': board.size,
                'exit_position': list(board.exit_position) if board.exit_position else None,
                'vehicles': [MapLoader._vehicle_to_dict(v) for v in board.vehicles]
            }
            json.dump(data, f, indent=4)

    @staticmethod
    def _parse_json_data(data: Dict[str, Any]) -> Board:
        """
        Convert a parsed JSON dictionary into a Board object.

        Args:
            data: Dictionary parsed from JSON representing board configuration.

        Returns:
            A Board object constructed from the data.
        """
        board = Board(data.get('size', 6))

        if 'exit_position' in data:
            board.exit_position = tuple(data['exit_position'])

        board.difficulty = data.get("difficulty", "Unknown")

        for vehicle_data in data['vehicles']:
            vehicle = MapLoader._parse_vehicle_data(vehicle_data)
            board.add_vehicle(vehicle)

        return board

    @staticmethod
    def _parse_vehicle_data(data: dict) -> Vehicle:
        """
        Convert a vehicle dictionary from JSON into a Vehicle object.

        Args:
            data: Dictionary with vehicle attributes.

        Returns:
            A Vehicle object created from the given data.
        """
        return Vehicle(
            id=data['id'],
            x=data['x'],
            y=data['y'],
            length=data['length'],
            orientation=Orientation(data['orientation']),
            is_goal=data.get('is_goal', False)
        )

    @staticmethod
    def _vehicle_to_dict(vehicle: Vehicle) -> Dict[str, Any]:
        """
        Convert a Vehicle object into a dictionary for JSON output.

        Args:
            vehicle: Vehicle object to convert.

        Returns:
            Dictionary representing the vehicle.
        """
        return {
            'id': vehicle.id,
            'x': vehicle.x,
            'y': vehicle.y,
            'length': vehicle.length,
            'orientation': vehicle.orientation.value,
            'is_goal': vehicle.is_goal
        }

    @staticmethod
    def _validate_map_data(data: Dict[str, Any]) -> None:
        """
        Validate structure and contents of JSON map data.

        Args:
            data: Dictionary representing the board configuration.

        Raises:
            ValueError: If required fields are missing or invalid.
        """
        if 'vehicles' not in data:
            raise ValueError("Missing 'vehicles' in map data.")
        if not isinstance(data['vehicles'], list):
            raise ValueError("'vehicles' should be a list.")

        for v in data['vehicles']:
            for key in ['id', 'x', 'y', 'length', 'orientation']:
                if key not in v:
                    raise ValueError(f"Vehicle missing field: {key}")
            if v['orientation'] not in ['H', 'V']:
                raise ValueError(f"Invalid orientation: {v['orientation']}")
            if not isinstance(v['length'], int) or v['length'] < 1:
                raise ValueError("Vehicle length must be a positive integer.")

    @staticmethod
    def create_board_from_string(board_string: str) -> Board:
        """
        Quickly create a Board from a 6x6 ASCII string representation.

        Each character represents a vehicle ID; dots or spaces are empty.
        Assumes all vehicles are contiguous, aligned either horizontally or vertically.

        Args:
            board_string: Multiline string of the board layout.

        Returns:
            Board object reconstructed from the string.

        Example:
            board_string = '''
            ..AA..
            ..B...
            RRBCCC
            ..B...
            ..DEEE
            ..D...
            '''
        """
        board = Board(size=6)
        lines = [line.strip() for line in board_string.strip().splitlines()]
        grid = [list(line) for line in lines]

        seen = {}
        for y in range(6):
            for x in range(6):
                char = grid[y][x]
                if char == '.' or char == ' ':
                    continue
                if char not in seen:
                    seen[char] = [(x, y)]
                else:
                    seen[char].append((x, y))

        for vid, coords in seen.items():
            coords.sort()
            if len(coords) < 2:
                continue
            x0, y0 = coords[0]
            x1, y1 = coords[1]
            orientation = 'H' if y0 == y1 else 'V'
            length = len(coords)
            vehicle = Vehicle(
                id=vid,
                x=x0,
                y=y0,
                length=length,
                orientation=Orientation(orientation),
                is_goal=(vid == 'A')
            )
            board.add_vehicle(vehicle)

        return board
