"""
Core data structures and game models for the Rush Hour puzzle game.
This module contains the fundamental classes that represent the game state.
"""

from enum import Enum
from typing import List, Tuple, Optional, Set


class Orientation(Enum):
    """
    Represents the orientation of a vehicle on the board.
    Vehicles can only move along their orientation axis.
    """
    HORIZONTAL = 'H'
    VERTICAL = 'V'


class Vehicle:
    """
    Represents a movable vehicle (car or truck) on the board.
    
    Attributes:
        id: Unique identifier for the vehicle
        x: X-coordinate of the vehicle's top-left position
        y: Y-coordinate of the vehicle's top-left position
        length: Length of the vehicle (2 for cars, 3 for trucks)
        orientation: Direction the vehicle faces (HORIZONTAL or VERTICAL)
        is_goal: Whether this is the goal vehicle that needs to reach the exit
    """
    
    def __init__(self, id: str, x: int, y: int, length: int, 
                 orientation: Orientation, is_goal: bool = False):
        """
        Initialize a new vehicle with the given properties.
        """
        self.id = id
        self.x = x
        self.y = y
        self.length = length
        self.orientation = orientation
        self.is_goal = is_goal
        
    def get_occupied_cells(self) -> List[Tuple[int, int]]:
        if self.orientation == Orientation.HORIZONTAL:
            return [(self.x + i, self.y) for i in range(self.length)]
        elif self.orientation == Orientation.VERTICAL:
            return [(self.x, self.y + i) for i in range(self.length)]
        else:
            raise ValueError(f"Unknown orientation: {self.orientation}")

    def can_move(self, direction: int, board: 'Board') -> bool:
        """
        Check if the vehicle can move in the given direction.
        
        Args:
            direction: -1 for left/up, 1 for right/down
            board: The current board state
            
        Returns:
            True if the move is valid, False otherwise
        """
        # Check the cell we're moving into
        if self.orientation == Orientation.HORIZONTAL:
            if direction == -1:  # Moving left
                new_x = self.x - 1
                if new_x < 0:
                    return False
                return board.matrix[self.y][new_x] is None
            else:
                new_x = self.x + self.length
                if new_x >= board.size:
                    return False
                return board.matrix[self.y][new_x] is None
        else:
            if direction == -1:
                new_y = self.y - 1
                if new_y < 0:
                    return False
                return board.matrix[new_y][self.x] is None
            else:
                new_y = self.y + self.length
                if new_y >= board.size:
                    return False
                return board.matrix[new_y][self.x] is None
    
    def move(self, direction: int) -> 'Vehicle':
        """
        Create a new vehicle instance with updated position after moving.
        
        Args:
            direction: -1 for left/up, 1 for right/down
            
        Returns:
            New Vehicle instance with updated position
        """
        if self.orientation == Orientation.HORIZONTAL:
            return Vehicle(self.id, self.x + direction, self.y, self.length, self.orientation, self.is_goal)
        else:
            return Vehicle(self.id, self.x, self.y + direction, self.length, self.orientation, self.is_goal)
    
    def __eq__(self, other: object) -> bool:
        """
        Check equality between vehicles based on their properties.
        """
        if not isinstance(other, Vehicle):
            return False
        return (
            self.id == other.id and self.x == other.x and 
            self.y == other.y and self.length == other.length and
            self.orientation == other.orientation and
            self.is_goal == other.is_goal
        )
    
    def __hash__(self) -> int:
        """
        Generate hash for the vehicle to enable use in sets and as dict keys.
        """
        return hash((self.id, self.x, self.y, self.length, self.orientation, self.is_goal))


class Board:
    """
    Represents the 6x6 game board containing vehicles.
    The exit is located at position (5, 2) on the right side.
    """
    
    def __init__(self, size: int = 6):
        """
        Initialize an empty board with the given size.
        Default size is 6x6 as per Rush Hour standard.
        """
        self.size = size
        self.vehicles = {}
        self.goal_vehicle_id = None
        self.matrix = [[None for _ in range(size)] for _ in range(size)]
        self.exit_position = (5, 2)
        self.difficulty = "Unknown"
        self._cached_hash = None
        
        
    def reset(self) -> None:
        """
        Reset the board to its initial empty state.
        Clears all vehicles and goal vehicle ID.
        """
        self.vehicles.clear()
        self.goal_vehicle_id = None
        self.matrix = [[None for _ in range(self.size)] for _ in range(self.size)]
        
    
    def add_vehicle(self, vehicle: Vehicle) -> None:
        """
        Add a vehicle to the board.
        
        Args:
            vehicle: The vehicle to add
            
        Raises:
            ValueError: If vehicle position is invalid or causes collision
        """
        if not self.is_valid_position(vehicle):
            raise ValueError(f"Vehicle {vehicle.id} position is invalid")
        
        if self.has_collision(vehicle):
            raise ValueError(f"Vehicle {vehicle.id} would cause a collision")
        
        self.vehicles[vehicle.id] = vehicle
        
        for x, y in vehicle.get_occupied_cells():
            self.matrix[y][x] = vehicle.id
        
        if vehicle.is_goal:
            if self.goal_vehicle_id is not None:
                raise ValueError("Multiple goal vehicles are not allowed")
            self.goal_vehicle_id = vehicle.id
    
    def is_valid_position(self, vehicle: Vehicle) -> bool:
        """
        Check if a vehicle's position is within board boundaries.
        
        Args:
            vehicle: The vehicle to check
            
        Returns:
            True if position is valid, False otherwise
        """
        if vehicle.x not in range(self.size) or vehicle.y not in range(self.size):
            return False
        if vehicle.orientation == Orientation.HORIZONTAL:
            return vehicle.x + vehicle.length - 1 < self.size
        else:
            return vehicle.y + vehicle.length - 1 < self.size
        
    
    def has_collision(self, vehicle: Vehicle) -> bool:
        """
        Check if a vehicle collides with any existing vehicles on the board.
        
        Args:
            vehicle: The vehicle to check
            
        Returns:
            True if there's a collision, False otherwise
        """
        
        if not self.is_valid_position(vehicle):
            return True
        
        for x, y in vehicle.get_occupied_cells():
            if self.matrix[y][x] is not None and self.matrix[y][x] != vehicle.id:
                return True
        
        return False
    
    def is_goal_state(self) -> bool:
        """
        Check if the goal vehicle has reached the exit position.
        
        Returns:
            True if puzzle is solved, False otherwise
        """
        if self.goal_vehicle_id is None:
            return False
        goal_vehicle = self.vehicles.get(self.goal_vehicle_id)
        if goal_vehicle is None:
            return False
        return (goal_vehicle.x + goal_vehicle.length - 1, goal_vehicle.y) == self.exit_position
    
    def get_possible_moves(self) -> List[Tuple[str, int]]:
        """
        Get all valid moves from the current board state.
        
        Returns:
            List of (vehicle_id, direction) tuples representing valid moves
        """
        possible_moves = []
        
        if self.goal_vehicle_id:
            goal_vehicle = self.vehicles[self.goal_vehicle_id]
            for direction in [-1, 1]:
                if goal_vehicle.can_move(direction, self):
                    possible_moves.append((self.goal_vehicle_id, direction))
        
        for vehicle in self.vehicles.values():
            if vehicle.id != self.goal_vehicle_id:
                for direction in [-1, 1]:
                    if vehicle.can_move(direction, self):
                        possible_moves.append((vehicle.id, direction))
        return possible_moves
    
    def apply_move(self, vehicle_id: str, direction: int) -> 'Board':
        """
        Apply a move and return a new board state.
        
        Args:
            vehicle_id: ID of the vehicle to move
            direction: -1 for left/up, 1 for right/down
            
        Returns:
            New Board instance with the move applied
        """
        vehicle = self.vehicles[vehicle_id]
        
        new_board = Board(self.size)
        new_board.exit_position = self.exit_position
        new_board.goal_vehicle_id = self.goal_vehicle_id
        new_board.difficulty = self.difficulty
        
        new_board.matrix = [row[:] for row in self.matrix]
        
        new_board.vehicles = self.vehicles.copy()
        
        for x, y in vehicle.get_occupied_cells():
            new_board.matrix[y][x] = None
        
        new_vehicle = vehicle.move(direction)
        new_board.vehicles[vehicle_id] = new_vehicle
        
        for x, y in new_vehicle.get_occupied_cells():
            new_board.matrix[y][x] = vehicle_id
        
        new_board._cached_hash = None
        
        return new_board
    
    def __eq__(self, other: object) -> bool:
        """
        Check equality between boards based on vehicle positions.
        """
        if not isinstance(other, Board):
            return False
        if self.size != other.size:
            return False
        if self.goal_vehicle_id != other.goal_vehicle_id:
            return False
        if set(self.vehicles.keys()) != set(other.vehicles.keys()):
            return False
        for vehicle_id in self.vehicles:
            if self.vehicles[vehicle_id] != other.vehicles[vehicle_id]:
                return False
        return True
    
    @property
    def matrix_hash(self) -> int:
        """
        Generate a fast hash based on the board matrix for use in sets.
        This is much faster than hashing the vehicles dictionary.
        """
        if self._cached_hash is None:
            self._cached_hash = hash(tuple(tuple(row) for row in self.matrix))
        return self._cached_hash
    
    def __hash__(self) -> int:
        """
        Generate hash for the board state to detect duplicate states.
        """
        return hash((self.size, tuple(sorted(self.vehicles.items())), self.goal_vehicle_id))


class State:
    """
    Represents a node in the search tree for solving the puzzle.
    
    Attributes:
        board: The board configuration at this state
        parent: The parent state (None for root)
        action: The action taken to reach this state from parent
        cost: The cumulative cost to reach this state
        depth: The depth of this state in the search tree
    """
    
    def __init__(self, board: Board, parent: Optional['State'] = None,
                 action: Optional[Tuple[str, int]] = None, cost: int = 0, depth: int = 0):
        """
        Initialize a new state in the search tree.
        """
        self.board = board
        self.parent = parent
        self.action = action
        self.cost = cost
        self.depth = depth if parent is None else parent.depth + 1
        
    
    def get_path(self) -> List['State']:
        """
        Reconstruct the path from the initial state to this state.
        
        Returns:
            List of State objects from root to this state
        """
        path = []
        current = self
        while current is not None:
            path.append(current)
            current = current.parent
        return list(reversed(path))
    
    def __eq__(self, other: object) -> bool:
        """
        Check if two states are equal based on board configuration.
        """
        if not isinstance(other, State):
            return False
        return self.board == other.board
    
    def __hash__(self) -> int:
        """
        Generate hash based on board configuration.
        """
        return hash(self.board)