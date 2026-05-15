"""
Search algorithm implementations for solving the Rush Hour puzzle.
Contains various search strategies including BFS, DFS, UCS, and A*.
"""

from abc import ABC, abstractmethod
from collections import deque
from typing import List, Optional, Set, Tuple
import heapq
import time
from dataclasses import dataclass
import sys

from models import Board, State, Orientation
import tracemalloc 


@dataclass
class SearchStats:
    """
    Container for search algorithm performance statistics.
    
    Attributes:
        expanded_nodes: Number of nodes expanded during search
        search_time: Time taken to find solution (in seconds)
        memory_usage: Peak memory usage during search
        solution_length: Number of moves in the solution
        solution_cost: Total cost of the solution path
    """
    expanded_nodes: int = 0
    search_time: float = 0.0
    memory_usage: int = 0
    solution_length: int = 0
    solution_cost: int = 0
    
    def reset(self):
        """
        Reset all statistics to zero.
        """
        self.expanded_nodes = 0
        self.search_time = 0.0
        self.memory_usage = 0
        self.solution_length = 0
        self.solution_cost = 0


class Solver(ABC):
    """
    Abstract base class for all search algorithm implementations.
    Provides common interface and statistics tracking.
    """
    
    def __init__(self):
        """
        Initialize the solver with empty statistics.
        """
        self.stats = SearchStats()
        self.current_cost = 0
        self.is_solving = False
    
    @abstractmethod
    def solve(self, initial_board: Board) -> Optional[List[State]]:
        """
        Solve the puzzle using the specific search algorithm.
        
        Args:
            initial_board: The starting board configuration
            
        Returns:
            List of (vehicle_id, direction) moves to solve the puzzle,
            or None if no solution exists
        """
        pass
    

class BFSSolver(Solver):
    """
    Breadth-First Search solver implementation.
    
    Guarantees finding the shortest solution by number of moves.
    Uses a FIFO queue to explore states level by level.
    """
   
    def solve(self, initial_board: Board) -> Optional[List[State]]:
        """
        Find solution using breadth-first search.

        Explores all states at depth n before moving to depth n+1.
        Memory intensive but guarantees optimal solution by move count.
        """
        self.is_solving = True
        self.current_cost = 0
        tracemalloc.start()
        start_time = time.time()

        initial_state = State(initial_board)

        if initial_board.is_goal_state():
            self.stats.search_time = time.time() - start_time
            self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            return [initial_state]

        queue = deque([initial_state])
        visited = set()
        visited.add(initial_board.matrix_hash)
        
        goal_exit_x, goal_exit_y = initial_board.exit_position

        while queue:
            current_state = queue.popleft()
            self.stats.expanded_nodes += 1
            
            current_board = current_state.board
            self.current_cost = current_state.depth
            
            for vehicle_id, direction in current_board.get_possible_moves():
                if vehicle_id == current_board.goal_vehicle_id:
                    vehicle = current_board.vehicles[vehicle_id]
                    if vehicle.orientation == Orientation.HORIZONTAL and direction == 1:
                        if vehicle.x + vehicle.length == goal_exit_x and vehicle.y == goal_exit_y:
                            new_board = current_board.apply_move(vehicle_id, direction)
                            new_state = State(new_board, current_state, (vehicle_id, direction))
                            path = new_state.get_path()
                            self.stats.search_time = time.time() - start_time
                            self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
                            self.stats.solution_length = len(path) - 1
                            self.stats.solution_cost = len(path) - 1
                            tracemalloc.stop()
                            self.is_solving = False
                            return path
                
                new_board = current_board.apply_move(vehicle_id, direction)
                board_hash = new_board.matrix_hash
                
                if board_hash not in visited:
                    visited.add(board_hash)
                    new_state = State(new_board, current_state, (vehicle_id, direction))
                    queue.append(new_state)

        self.stats.search_time = time.time() - start_time
        self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        self.is_solving = False
        return None
        

        
class DFSSolver(Solver):
    """
    Depth-First Search solver implementation.
    
    Memory efficient but may not find optimal solution.
    Includes depth limit to prevent infinite loops.
    """
    
    def __init__(self):
        """
        Initialize the DFS solver with empty statistics.
        """
        super().__init__()
        self.found_solution = False
        
    def dfs(self, current_board: Board, current_state: State, depth, max_depth, depth_map: dict[int, int], visited: Set[int]) -> Optional[List[State]]:
        """
        Recursive depth-first search helper function.
        
        Args:
            current_board: Current board state
            current_state: Current state in the search tree
            depth: Current depth in the search tree
            max_depth: Maximum depth limit to prevent infinite loops
            visited: Set of visited board states to avoid cycles
        Returns:
            List of (vehicle_id, direction) moves to solve the puzzle,
            or None if no solution exists
        """
        if self.found_solution:
            return None
        
        hash_key = current_board.matrix_hash
        # if depth_map.get(hash_key, float('inf')) <= depth or depth > max_depth:
        #     return None
        
        if hash_key in visited or depth > max_depth:
            return None

        # depth_map[hash_key] = depth
        visited.add(hash_key)
        self.stats.expanded_nodes += 1
        self.current_cost = depth
        
        if current_board.is_goal_state():
            self.found_solution = True
            return current_state.get_path()
        
        for vehicle_id, direction in current_board.get_possible_moves():
            
            if current_state.parent is not None and current_state.parent.action is not None:
                parent_vehicle_id, parent_direction = current_state.parent.action
                if vehicle_id == parent_vehicle_id and direction == -parent_direction:
                    continue
                
            new_board = current_board.apply_move(vehicle_id, direction)
            new_state = State(new_board, current_state, (vehicle_id, direction))
            
            result = self.dfs(new_board, new_state, depth + 1, max_depth, depth_map, visited)
            if result is not None:
                return result
            
        return None

    def solve(self, initial_board: Board) -> Optional[List[State]]:
        """
        Find solution using depth-first search with depth limit.
        
        Uses a stack (LIFO) to explore deeply before backtracking.
        Max depth limit prevents infinite loops in cyclic state space.
        """

        self.is_solving = True
        self.current_cost = 0
        
        # Increase recursion limit for deep searches
        old_recursion_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(1000000)  # Increase from default ~1000
        
        tracemalloc.start()
        start_time = time.time()
        max_depth = 100000
        path = None
       
        
        self.found_solution = False
        initial_state = State(initial_board)
        depth_map = {}
        visited = set()
        path = self.dfs(initial_board, initial_state, 0, max_depth, depth_map, visited)
        
        if path is not None:
            self.stats.solution_length = len(path) - 1
            self.stats.solution_cost = len(path) - 1
        
        self.stats.search_time = time.time() - start_time
        self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        
        # Restore original recursion limit
        sys.setrecursionlimit(old_recursion_limit)
        
        self.is_solving = False
        return path


class UCSSolver(Solver):
    """
    Uniform-Cost Search solver implementation.
    
    Finds the optimal solution based on path cost.
    Cost function: moving longer vehicles costs more.
    """
    
    def solve(self, initial_board: Board) -> Optional[List[State]]:
        """
        Find optimal solution using uniform-cost search.
        
        Uses a priority queue ordered by path cost.
        Each move's cost equals the length of the vehicle being moved.
        """
        self.is_solving = True
        self.current_cost = 0
        tracemalloc.start()
        start_time = time.time()

        initial_state = State(initial_board, None, None, cost=0)

        if initial_board.is_goal_state():
            self.stats.search_time = time.time() - start_time
            self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            return [initial_state]

        frontier = []
        counter = 0
        heapq.heappush(frontier, (0, counter, initial_state))
        visited = {}

        while frontier:
            current_cost, _, current_state = heapq.heappop(frontier)
            board = current_state.board
            board_hash = board.matrix_hash

            if board_hash in visited and visited[board_hash] <= current_cost:
                continue
            visited[board_hash] = current_cost
            self.stats.expanded_nodes += 1
            self.current_cost = current_cost

            if board.is_goal_state():
                path = current_state.get_path()
                self.stats.search_time = time.time() - start_time
                self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
                self.stats.solution_length = len(path) - 1
                self.stats.solution_cost = current_cost
                tracemalloc.stop()
                self.is_solving = False
                return path

            for vehicle_id, direction in board.get_possible_moves():
                new_board = board.apply_move(vehicle_id, direction)
                move_cost = new_board.vehicles[vehicle_id].length
                total_cost = current_cost + move_cost
                new_state = State(new_board, current_state, (vehicle_id, direction), total_cost)
                new_board_hash = new_board.matrix_hash

                if new_board_hash not in visited or visited[new_board_hash] > total_cost:
                    counter += 1
                    heapq.heappush(frontier, (total_cost, counter, new_state))

        self.stats.search_time = time.time() - start_time
        self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        self.is_solving = False
        return None

    def _calculate_move_cost(self, board: Board, vehicle_id: str) -> int:
        """
        Calculate the cost of moving a specific vehicle.
        
        Args:
            board: Current board state
            vehicle_id: ID of the vehicle to move
            
        Returns:
            Cost of the move (equal to vehicle length)
        """
        vehicle = board.vehicles[vehicle_id]
        return vehicle.length


class AStarSolver(Solver):
    """
    A* Search solver implementation.
    
    Uses heuristic to guide search towards goal state.
    Heuristic: number of vehicles blocking the goal vehicle's path to exit.
    """
    
    def solve(self, initial_board: Board) -> Optional[List[State]]:
        """
        Find optimal solution using A* search with blocking heuristic.
        
        Combines path cost with heuristic estimate to prioritize exploration.
        Generally the most efficient solver for this puzzle.
        """
        self.is_solving = True
        self.current_cost = 0
        tracemalloc.start()
        start_time = time.time()
        
        initial_state = State(initial_board, None, None, cost=0)
        
        if initial_board.is_goal_state():
            self.stats.search_time = time.time() - start_time
            self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            return [initial_state]
        
        frontier = []
        counter = 0
        initial_h = self._heuristic(initial_board)
        heapq.heappush(frontier, (initial_h, counter, initial_state))
        
        g_scores = {initial_board.matrix_hash: 0}
        
        while frontier:
            _, _, current_state = heapq.heappop(frontier)
            current_board = current_state.board
            current_hash = current_board.matrix_hash
            current_g = current_state.cost
            
            if current_hash in g_scores and g_scores[current_hash] < current_g:
                continue
                
            self.stats.expanded_nodes += 1
            self.current_cost = current_g
            
            if current_board.is_goal_state():
                path = current_state.get_path()
                self.stats.search_time = time.time() - start_time
                self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
                self.stats.solution_length = len(path) - 1
                self.stats.solution_cost = current_g
                tracemalloc.stop()
                self.is_solving = False
                return path
            
            for vehicle_id, direction in current_board.get_possible_moves():
                new_board = current_board.apply_move(vehicle_id, direction)
                new_hash = new_board.matrix_hash
                
                move_cost = new_board.vehicles[vehicle_id].length
                new_g = current_g + move_cost
                
                if new_hash in g_scores and g_scores[new_hash] <= new_g:
                    continue
                
                g_scores[new_hash] = new_g
                
                h_score = self._heuristic(new_board)
                f_score = new_g + h_score
                
                new_state = State(new_board, current_state, (vehicle_id, direction), new_g)
                counter += 1
                heapq.heappush(frontier, (f_score, counter, new_state))
        
        self.stats.search_time = time.time() - start_time
        self.stats.memory_usage = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        self.is_solving = False
        return None
    
    def _heuristic(self, board: Board) -> int:
        """
        Calculate heuristic value for a board state.
        
        Counts the number of vehicles blocking the goal vehicle's
        path to the exit position.
        
        Args:
            board: Board state to evaluate
            
        Returns:
            Heuristic value (admissible: never overestimates true cost)
        """
        goal_vehicle = board.vehicles[board.goal_vehicle_id]
        goal_right_edge = goal_vehicle.x + goal_vehicle.length
        
        if goal_right_edge > 5:
            return 0
            
        blockers = 0
        goal_y = goal_vehicle.y
        matrix_row = board.matrix[goal_y]
        
        for x in range(goal_right_edge, 6):
            if matrix_row[x] is not None:
                blockers += 1
        
        distance = 5 - (goal_right_edge - 1)
        
        return blockers + distance