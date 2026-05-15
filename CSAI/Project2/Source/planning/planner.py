from utils.action import Action, ActionType
from inference import InferenceEngine, Literal, LiteralType
from collections import deque
import heapq
from utils.direction import Direction

class Planner:
    """Plans path using A*, Dijkstra, etc."""
    
    def __init__(self, world_size):
        self.world_size = world_size
        self.directions = ["NORTH", "EAST", "SOUTH", "WEST"]
        self.direction_vectors = {
            "NORTH": (-1, 0),   
            "EAST": (0, 1),     
            "SOUTH": (1, 0),   
            "WEST": (0, -1)    
        }
    
    def plan(self, kb, current_position, goal_position, current_direction, visited_cells, size):
        """Return sequence of actions to reach goal using A* algorithm."""
        self.world_size = max(self.world_size, size)
        
        if current_position == goal_position:
            return []
        

        path = self.a_star(current_position, goal_position, current_direction, kb, visited_cells)
        
      
        if not path:
            return []
        

        actions = self.path_to_actions(path)

        return actions
    
    def get_safe_cells(self, kb, visited_cells):
        """Determine which cells are safe based on knowledge base (only adjacent cells)."""
        safe_cells = set()
        ie = InferenceEngine()
        

        safe_cells.update(visited_cells)
        

        adjacent_cells = self.get_adjacent_to_visited(visited_cells)
        
        for pos in adjacent_cells:

            if pos in visited_cells:
                continue
            

            if self.is_potentially_dangerous(kb, pos):
                continue  
            
     
            pit_literal = Literal(LiteralType.P, pos)
            wumpus_literal = Literal(LiteralType.W, pos)

            no_pit = ie.infer(kb, -Literal(LiteralType.P, pos))
            no_wumpus = ie.infer(kb, -Literal(LiteralType.W, pos))
 
            if no_pit and no_wumpus:
                safe_cells.add(pos)
        
        return safe_cells
    
    def is_adjacent(self, pos1, pos2):
        """Check if two positions are adjacent (Manhattan distance = 1)."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1]) == 1
    
    def a_star_safe_only(self, start, goal, safe_cells, start_direction, kb):
        """A* pathfinding using ONLY safe cells."""
        print(f"🛡️ Trying safe-only path from {start} to {goal}")

        if start not in safe_cells or goal not in safe_cells:
            print(f"❌ Safe-only path impossible: start in safe:{start in safe_cells}, goal in safe:{goal in safe_cells}")
            return None
            
        def heuristic(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

        def backtrack_path(start_pos, goal_pos, trace):
            """Reconstruct the path from start to goal."""
            path = []
            current = goal_pos
            while current != start_pos:
                path.append(current)
                current = trace.get(current)
                if current is None:
                    return None
            path.append(start_pos)
            return path[::-1]

        def get_direction_from_move(dx, dy):
            """Convert movement vector to direction string."""
            direction_map = {
                (-1, 0): "NORTH",
                (0, 1): "EAST",
                (1, 0): "SOUTH",
                (0, -1): "WEST"
            }
            return direction_map.get((dx, dy))
        
        if hasattr(start_direction, 'name'):
            start_direction = start_direction.name
        
        frontier = []
        heapq.heappush(frontier, (0, start, start_direction))
        visited = set()
        cost_map = {start: 0}
        trace = {start: None}

        while frontier:
            _, current_pos, current_dir = heapq.heappop(frontier)

            if current_pos in visited:
                continue
            
            visited.add(current_pos)

            if current_pos == goal:
                path = backtrack_path(start, goal, trace)
                print(f"✅ Safe-only path found: {path}")
                return path
            
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = (current_pos[0] + dx, current_pos[1] + dy)
                
                if neighbor not in safe_cells:
                    continue
                    
                if neighbor in visited:
                    continue
                
                required_dir = get_direction_from_move(dx, dy)
                turn_cost = 0
                if required_dir != current_dir:
                    turn_actions = self.get_turn_actions(current_dir, required_dir)
                    turn_cost = len(turn_actions)
                
                new_cost = cost_map[current_pos] + 1 + turn_cost
                
                if new_cost < cost_map.get(neighbor, float('inf')):
                    cost_map[neighbor] = new_cost
                    priority = new_cost + heuristic(neighbor)
                    heapq.heappush(frontier, (priority, neighbor, required_dir))
                    trace[neighbor] = current_pos

        print("❌ No safe-only path found")
        return None


    def risk_estimate(self, pos, knowledge_base, visited):
        """Estimate the risk of a position based on known hazards."""

        IE = InferenceEngine()
        
        
        if IE.infer(knowledge_base, Literal(LiteralType.P, pos)) or IE.infer(knowledge_base, Literal(LiteralType.W, pos)):
            return float('inf')
        
        if pos in visited:
            return 0
        
        risk = 0
        
        if not IE.infer(knowledge_base, -Literal(LiteralType.P, pos)):
            risk += 500
        if not IE.infer(knowledge_base, -Literal(LiteralType.W, pos)):
            risk += 500
            
        return risk

    def a_star(self, start, goal, start_direction, kb, visited):
        """A* pathfinding algorithm."""
        def heuristic(pos):
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])


        def backtrack_path(start_state, goal_state, trace):
            """Reconstruct the path from start to goal."""
            path = []
            current = goal_state
            while current != start_state:
                path.append(current)
                current = trace.get(current)
                if current is None:  
                    return None
            path.append(start_state)
            return path[::-1]  

        def get_direction_from_move(dx, dy):
            """Convert movement vector to direction string."""
            direction_map = {
                (-1, 0): Direction.NORTH,  
                (0, 1): Direction.EAST,    
                (1, 0): Direction.SOUTH,   
                (0, -1): Direction.WEST    
            }
            return direction_map.get((dx, dy))
        
        
    
       
        
        
        frontier = []
        start_state = (start, start_direction)
        heapq.heappush(frontier, (0, start_state))  
        tf = set()
        cost_map = {start_state: 0}
        trace = {start_state: None}

        while frontier:
            _, current_state = heapq.heappop(frontier)
            current_position, current_direction = current_state
            if current_state in tf:
                continue

            tf.add(current_state)

            if current_state[0] == goal:
                return backtrack_path(start_state, current_state, trace)
            
           
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = (current_state[0][0] + dx, current_state[0][1] + dy)
                direction = get_direction_from_move(dx, dy)
                
                
                if not self.is_valid_position(neighbor):
                    continue
                    
                
                risk_cost = self.risk_estimate(neighbor, kb, visited)
                if risk_cost == float('inf'):
                    continue
                    
                turn_cost = 0
                
                if current_direction.turn_left() == direction:
                    turn_cost = 1
                elif current_direction.turn_right() == direction:
                    turn_cost = 1
                elif current_direction == direction:
                    turn_cost = 0
                else:
                    turn_cost = 2  
                new_cost = cost_map[current_state] + 1 + turn_cost + risk_cost

                if new_cost < cost_map.get((neighbor, direction), float('inf')):
                    cost_map[(neighbor, direction)] = new_cost
                    priority = new_cost + heuristic(neighbor)
                    heapq.heappush(frontier, (priority, (neighbor, direction)))
                    trace[(neighbor, direction)] = current_state

        return None  

    def is_valid_position(self, pos):
        """Check if position is within world bounds."""
        x, y = pos
        if self.world_size == -1:
            return 0 <= x and 0 <= y
        
 
        return 0 <= x < self.world_size and 0 <= y < self.world_size
    
    def path_to_actions(self, path):
        """Convert path to sequence of actions."""
        if len(path) < 2:
            return []
        
        actions = []
        
        pos = path[0][0]
        dir = path[0][1]
        for i in range(1, len(path)):
            next_pos = path[i][0]
            next_dir = path[i][1]
           
            
            if dir == next_dir:
                actions.append(Action(ActionType.FORWARD, pos))
            elif dir.turn_left() == next_dir:
                actions.append(Action(ActionType.TURN_LEFT, pos))
                actions.append(Action(ActionType.FORWARD, next_pos))
            elif dir.turn_right() == next_dir:
                actions.append(Action(ActionType.TURN_RIGHT, pos))
                actions.append(Action(ActionType.FORWARD, next_pos))
            else:
                actions.append(Action(ActionType.TURN_LEFT, pos))
                actions.append(Action(ActionType.TURN_LEFT, pos))
                actions.append(Action(ActionType.FORWARD, next_pos))

            pos = next_pos
            dir = next_dir

        return actions
    

    
    def find_safe_unexplored_cells(self, kb, visited_cells):
        """Find safe unexplored cells adjacent to visited cells based on knowledge base."""
        safe_unexplored = set()
        ie = InferenceEngine()
        
       
        adjacent_cells = self.get_adjacent_to_visited(visited_cells)
        
        for pos in adjacent_cells:
           
            if pos in visited_cells:
                continue
            
           
            is_potentially_dangerous = self.is_potentially_dangerous(kb, pos)
            
            if is_potentially_dangerous:
                print(f"🚨 Position {pos} is potentially dangerous (in disjunction)")
                continue
            
           
            pit_literal = Literal(LiteralType.P, pos)
            wumpus_literal = Literal(LiteralType.W, pos)
            
         
            no_pit = ie.infer(kb, -Literal(LiteralType.P, pos))
            no_wumpus = ie.infer(kb, -Literal(LiteralType.W, pos))

          
            has_pit = ie.infer(kb, Literal(LiteralType.P, pos))
            has_wumpus = ie.infer(kb, Literal(LiteralType.W, pos))
            
        
            if no_pit and no_wumpus and not has_pit and not has_wumpus:
                safe_unexplored.add(pos)
                print(f"✅ Position {pos} is provably safe")
            else:
                print(f"❓ Position {pos} safety unclear - no_pit:{no_pit}, no_wumpus:{no_wumpus}, has_pit:{has_pit}, has_wumpus:{has_wumpus}")
        
        print(f"🔍 Safe unexplored cells found: {list(safe_unexplored)}")
        return list(safe_unexplored)
    
    def is_potentially_dangerous(self, kb, position):
        """
        Check if a position is potentially dangerous by being part of any disjunctive clause.
        A position is potentially dangerous if it appears in any disjunction as a positive pit or wumpus literal.
        """
        from inference.literal import LiteralType
        
        for clause in kb.facts:
           
            if len(clause.literals) > 1:
                for literal in clause.literals:
                    if (literal.position == position and 
                        not literal.is_negative and 
                        literal.literal_type in [LiteralType.P, LiteralType.W]):
                        return True
        return False
    
    def get_adjacent_to_visited(self, visited_cells):
        """Get all cells adjacent to visited cells."""
        adjacent_cells = set()
        
        for visited_pos in visited_cells:
            x, y = visited_pos
  
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = (x + dx, y + dy)
          
                if self.is_valid_position(neighbor):
                    adjacent_cells.add(neighbor)
        
        return adjacent_cells

    def find_closest_safe_cell(self, current_position, safe_cells):
        """Find the closest safe cell to current position considering turn cost."""
        if not safe_cells:
            return None

        closest_cell = min(safe_cells, key=lambda cell: abs(cell[0] - current_position[0]) + abs(cell[1] - current_position[1]))

        return closest_cell
    
    def calculate_movement_cost(self, start_pos, target_pos, current_direction):
        """Calculate total cost in terms of score points."""
        if start_pos == target_pos:
            return 0
        
     
        dx = target_pos[0] - start_pos[0]
        dy = target_pos[1] - start_pos[1]
        
        required_direction = None
        if abs(dx) > abs(dy): 
            required_direction = "EAST" if dx > 0 else "WEST"
        else:  
            required_direction = "NORTH" if dy > 0 else "SOUTH"
        
   
        turn_actions = self.get_turn_actions(current_direction, required_direction)
        turn_cost = len(turn_actions)  
        

        move_cost = abs(dx) + abs(dy)  
        
        return turn_cost + move_cost  