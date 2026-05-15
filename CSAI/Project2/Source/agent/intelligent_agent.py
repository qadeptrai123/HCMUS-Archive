from abc import abstractmethod
from environment.world import WumpusWorld
from utils import *
from utils.direction import Direction
from .knowledge_base import KnowledgeBase  # Assuming you have a knowledge base module
from inference import *
from planning.planner import Planner
import time
import random
import copy
# from inference.inference_engine import InferenceEngine
# from inference.clause import Clause
# from inference.literal import Literal

class IntelligentAgent:
    def __init__(self, env):
        self.size = -1
        self.wumpus_number = env.wumpus_number
        self.position = env.agent_position
        self.direction = env.agent_direction
        self.last_stench_position = None
        self.has_gold = False
        self.is_winning = False
        self.is_terminated = False
        self.is_died = False
        self.scream_checked = False
        self.start_position = env.agent_position  # Store initial position as start position
        self.knowledge_base = KnowledgeBase()  # Initialize knowledge base
        self.planner = Planner(self.size)  # Initialize planner
        self.IE = InferenceEngine()  # Initialize inference engine
        # Score tracking as per project requirements
        self.score = 0
        self.action_count = 0
        self.action_log = []  # Log all actions for analysis
        self.visited = set()
        self.is_shoot = False  # Track if the agent has shot an arrow
        # Advanced setting: Moving Wumpus tracking
        self.wumpus_move_counter = 0  # Count actions for wumpus movement (every 5 actions)
        self.is_advanced = env.is_advanced  # Set to True for advanced setting

    def initialize_thinking(self, env: WumpusWorld):
        """
        Initialize the agent's thinking process.
        """
        self.knowledge_base = KnowledgeBase()
        percept = env.get_current_percept(self.position)
        # print(percept)
        self.perceive(percept, self.position, env)
        self.visited.add(self.position)
        neighbor = self.get_neighbor(self.position)
        for cell in neighbor:
            self.IE.infer(self.knowledge_base, Literal(LiteralType.P, cell))
            self.IE.infer(self.knowledge_base, Literal(LiteralType.W, cell))
            self.IE.infer(self.knowledge_base, -Literal(LiteralType.P, cell))
            self.IE.infer(self.knowledge_base, -Literal(LiteralType.W, cell))

        return percept

    def run(self, env: WumpusWorld):
        """
        Run the agent in the environment until it terminates.
        """
        # env.debug()  # Debugging: Show initial state
        random.seed()
        percept = self.initialize_thinking(env)
        if percept.stench:
            self.last_stench_position = self.position  # Lưu vị trí có breeze
        # print("After")
        # self.debug_facts()
        # exit()
        while not self.is_terminated_status() and not self.is_winning and not self.is_died:
            # self.debug(env, self.visited)
            actions = self.decide_actions(percept)
            # self.debug_facts()
            # self.debug_actions(actions)
            percept = self.apply_actions(actions, env)
        self.score += (1000 if self.is_winning else -1000 if self.is_died else 0)

    def debug_facts(self):
        with open("debug.txt", "w") as f:
            f.write("=" * 50 + "\n")
            f.write("KNOWLEDGE BASE DEBUG\n")
            f.write("=" * 50 + "\n")
            f.write("Facts in KB:\n")
            for i, fact in enumerate(self.knowledge_base.facts, 1):
                f.write(f"  {i}. {fact}\n")
            
            f.write(f"\nCached knowledge:\n")
            f.write(f"  has_pit: {self.knowledge_base.has_pit}\n")
            f.write(f"  not_has_pit: {self.knowledge_base.not_has_pit}\n")
            f.write(f"  has_wumpus: {self.knowledge_base.has_wumpus}\n")
            f.write(f"  not_has_wumpus: {self.knowledge_base.not_has_wumpus}\n")


    def debug_actions(self, actions):
        for action in actions:
            # print(action)
            pass
        
    def apply_actions(self, actions, env):
        if len(actions) == 0:
            # print("No actions to apply")
            exit()
    
        for action in actions:
            # input("wait...")
            percept = self.apply_action(action, env)
            # self.debug(env, self.visited)
            if env.is_advanced and self.action_count % 5 == 0:
                wm, dead = env.moving_wumpus()
                if dead:
                    self.is_died = True
                    # self.score -= 1000
                    break
                self.reset_knowledge_base()
                self.perceive(percept, position=self.position, env=env)
                break
            
            if percept.bump:
                break
        return percept

    def reset_knowledge_base(self):
        old_kb = copy.deepcopy(self.knowledge_base)
        self.knowledge_base = KnowledgeBase()
        self.knowledge_base.has_pit = set(old_kb.has_pit)
        self.knowledge_base.not_has_pit = set(old_kb.not_has_pit)
        # self.knowledge_base.has_wumpus = set(old_kb.has_wumpus)
        # self.knowledge_base.not_has_wumpus = set(old_kb.not_has_wumpus)

        self.knowledge_base.consider = set(old_kb.consider)
        # self.visited = set([self.position])

    def debug(self, env, visited_cells=None):
        """
        Hiển thị map hiện tại với các ký hiệu:
        A = Agent, W = Wumpus, P = Pit, G = Gold, S = Stench, B = Breeze, X = Visited, . = Empty
        Map được hiển thị với (0,0) ở góc trái dưới
        """
        if visited_cells is None:
            visited_cells = set()
            
        print("\n" + "="*60)
        print("WUMPUS WORLD MAP DEBUG")
        print("="*60)
        print("Symbols: A=Agent, W=Wumpus, P=Pit, G=Gold, S=Stench, B=Breeze, X=Visited, .=Empty")
        print("Multiple objects in same cell are combined (e.g., WG=Wumpus+Gold)")
        print("Coordinate (0,0) is at bottom-left corner")
        print("-"*60)
        
        # Hiển thị từ trên xuống dưới, nhưng row index ngược lại để (0,0) ở góc trái dưới
        for x in range(env.size):
            row_str = ""
            for y in range(env.size):
                cell_content = ""
                
                # Check for agent
                if (x, y) == env.agent_position:
                    if env.agent_direction == Direction.NORTH:
                        agent_symbol = "^"
                    elif env.agent_direction == Direction.EAST:
                        agent_symbol = ">"
                    elif env.agent_direction == Direction.SOUTH:
                        agent_symbol = "v"
                    elif env.agent_direction == Direction.WEST:
                        agent_symbol = "<"
                    cell_content += agent_symbol
                elif (x, y) in visited_cells:
                    # Mark visited cells that don't have the agent
                    cell_content += "X"

                # Check cell contents
                cell = env.board[x][y]
                if cell.has_wumpus:
                    cell_content += "W"
                if cell.has_pit:
                    cell_content += "P"
                if cell.has_gold:
                    cell_content += "G"
                
                # Check for stench (wumpus nearby)
                # has_stench = any(self.get_cell(neighbor).has_wumpus for neighbor in self.get_neighbor_positions((x, y)))
                # if has_stench and not cell.has_wumpus:  # Không hiển thị S nếu đã có W
                #     cell_content += "S"
                
                # # Check for breeze (pit nearby)
                # has_breeze = any(self.get_cell(neighbor).has_pit for neighbor in self.get_neighbor_positions((x, y)))
                # if has_breeze and not cell.has_pit:  # Không hiển thị B nếu đã có P
                #     cell_content += "B"
                
                # If empty, use dot
                if not cell_content:
                    cell_content = "."
                
                # Format cell content (pad to 4 characters for alignment)
                row_str += f"{cell_content:>4} "
            
            print(f"Row {x}: {row_str}")
        
        # Hiển thị column numbers
        col_header = "     "  # padding for "Row X: "
        for y in range(env.size):
            col_header += f"{y:>4} "
        print(col_header)
        
        print("-"*60)
        print(f"Map size: {env.size}x{env.size}")
        print(f"Agent position: {env.agent_position} (bottom-left origin)")
        print(f"Wumpus positions: {env.wumpus_positions}")
        print(f"Agent N: {self.size}")
        print(f"Score: {self.score}")
        print("="*60)

    def apply_action(self, action, env):
        """
        Agent thực hiện action và cập nhật knowledge base dựa trên percept nhận được
        """
        
        percept = env.receive_action(action)
        

        prev_position = self.position


        if action.action_type == ActionType.FORWARD:

            if not percept.bump:
                self.position = env.agent_position
                self.visited.add(self.position)
            else:

                self.size = max(self.position[0] + 1, self.position[1] + 1)
                self.knowledge_base.not_has_pit = {cell for cell in self.knowledge_base.not_has_pit if self.is_position_in_bounds(cell)}
                self.knowledge_base.not_has_wumpus = {cell for cell in self.knowledge_base.not_has_wumpus if self.is_position_in_bounds(cell)}
                self.knowledge_base.has_wumpus = {cell for cell in self.knowledge_base.has_wumpus if self.is_position_in_bounds(cell)}
                self.knowledge_base.has_pit = {cell for cell in self.knowledge_base.has_pit if self.is_position_in_bounds(cell)}
            self.score -= 1
            self.action_count += 1

        if action.action_type == ActionType.TURN_LEFT or action.action_type == ActionType.TURN_RIGHT:
            self.direction = env.agent_direction
            self.score -= 1
            self.action_count += 1
        

        if action.action_type == ActionType.GRAB and percept.glitter:
            self.has_gold = True
            self.score += 10
            self.action_count += 1
                
        if action.action_type == ActionType.CLIMB and self.position == (0, 0):
            if env.agent_has_gold:
                self.is_winning = True
  
            else:
                self.is_winning = False
            self.action_count += 1
                
        if action.action_type == ActionType.SHOOT:
            self.is_shoot = True
            self.score -= 10
            self.action_count += 1
            nx, ny = self.position[0] + self.direction.value[0], self.position[1] + self.direction.value[1]
            if percept.scream:
                self.wumpus_number -= 1
        
            self.knowledge_base.not_has_wumpus.add((nx, ny))
            self.knowledge_base.has_wumpus.discard((nx, ny))

            if not percept.stench and percept.scream:
                self.knowledge_base.not_has_pit.add((nx, ny))
                self.knowledge_base.has_pit.discard((nx, ny))

                for neighbor in self.get_neighbor(self.position):
                    lit = Literal(LiteralType.W, neighbor)
                    self.knowledge_base.resolve_conflict(lit)

        self.perceive(percept, self.position, env)
        neighbor = self.get_neighbor(self.position)
        for cell in neighbor:
            self.IE.infer(self.knowledge_base, Literal(LiteralType.P, cell))
            self.IE.infer(self.knowledge_base, Literal(LiteralType.W, cell))
            self.IE.infer(self.knowledge_base, -Literal(LiteralType.P, cell))
            self.IE.infer(self.knowledge_base, -Literal(LiteralType.W, cell))
        
        if percept.stench and not percept.breeze:
            self.last_stench_position = self.position
        if percept.stench and self.last_stench_position is not None:
            self.last_stench_position = self.position
        
        
        
        if not env.agent_alive:
            self.is_died = True
        
        if env.game_over:
            self.is_terminated = True
        
        return percept
    
    def update_knowledge_from_percept(self, percept):
        """Update knowledge base based on percept"""
        x, y = self.position

        if percept.stench:
            stench_fact = Clause([Literal(f"Stench_{x}_{y}", True)])
            self.add_knowledge(stench_fact)
            
            neighbors = self.get_neighbors(x, y)
            wumpus_literals = [Literal(f"Wumpus_{nx}_{ny}", True) for nx, ny in neighbors]
            if wumpus_literals:
                wumpus_rule = Clause(wumpus_literals)
                self.add_knowledge(wumpus_rule)
        else:
            no_stench_fact = Clause([Literal(f"Stench_{x}_{y}", False)])
            self.add_knowledge(no_stench_fact)
            
            neighbors = self.get_neighbors(x, y)
            for nx, ny in neighbors:
                no_wumpus_fact = Clause([Literal(f"Wumpus_{nx}_{ny}", False)])
                self.add_knowledge(no_wumpus_fact)
        
        if percept.breeze:
            breeze_fact = Clause([Literal(f"Breeze_{x}_{y}", True)])
            self.add_knowledge(breeze_fact)
            
            neighbors = self.get_neighbors(x, y)
            pit_literals = [Literal(f"Pit_{nx}_{ny}", True) for nx, ny in neighbors]
            if pit_literals:
                pit_rule = Clause(pit_literals)
                self.add_knowledge(pit_rule)
        else:
            no_breeze_fact = Clause([Literal(f"Breeze_{x}_{y}", False)])
            self.add_knowledge(no_breeze_fact)
            
            neighbors = self.get_neighbors(x, y)
            for nx, ny in neighbors:
                no_pit_fact = Clause([Literal(f"Pit_{nx}_{ny}", False)])
                self.add_knowledge(no_pit_fact)
        
        
        if percept.glitter:
            gold_fact = Clause([Literal(f"Gold_{x}_{y}", True)])
            self.add_knowledge(gold_fact)
    
        safe_fact = Clause([Literal(f"Safe_{x}_{y}", True)])
        self.add_knowledge(safe_fact)

    def add_wumpus_death_knowledge(self):
        """Knowledge base know about wumpus dead"""

        x, y = self.position

        if self.direction == Direction.NORTH:
            target_positions = [(x-i, y) for i in range(1, 8) if x-i >= 0]
        elif self.direction == Direction.EAST:
            target_positions = [(x, y+i) for i in range(1, 8) if y+i < 8]
        elif self.direction == Direction.SOUTH:
            target_positions = [(x+i, y) for i in range(1, 8) if x+i < 8]
        elif self.direction == Direction.WEST:
            target_positions = [(x, y-i) for i in range(1, 8) if y-i >= 0]

        for tx, ty in target_positions:
            no_wumpus_fact = Clause([Literal(f"Wumpus_{tx}_{ty}", False)])
            self.add_knowledge(no_wumpus_fact)

    def handle_scream_percept_advanced(self, percept):
        """
        Advanced scream handling based on ai-project-02 logic.
        Traces the arrow path and removes wumpus from knowledge base.
        """
        start_x, start_y = self.position
        dx, dy = self.direction.value
        
        current_x, current_y = start_x, start_y
        
        while True:
            current_x += dx
            current_y += dy
            
            if not self.is_position_in_bounds((current_x, current_y)):
                break
            
            no_wumpus_literal = Literal(LiteralType.W, (current_x, current_y), is_negative=True)
            if self.IE.infer(self.knowledge_base, no_wumpus_literal):
                continue
                
            wumpus_literal = Literal(LiteralType.W, (current_x, current_y))
            if self.IE.infer(self.knowledge_base, wumpus_literal):
                self.remove_wumpus_and_update_knowledge_advanced(current_x, current_y)
                break
                
            else:
                self.remove_wumpus_and_update_knowledge_advanced(current_x, current_y)
                break
    
    def handle_no_scream_percept(self):
        """
        Handle no scream - mark arrow path as wumpus-free.
        Based on ai-project-02's no scream logic.
        """
        start_x, start_y = self.position
        dx, dy = self.direction.value
        current_x, current_y = start_x, start_y
        
        while True:
            current_x += dx
            current_y += dy
            
            if not self.is_position_in_bounds((current_x, current_y)):
                break
                
            no_wumpus_literal = Literal(LiteralType.W, (current_x, current_y), is_negative=True)
            self.add_knowledge(Clause([no_wumpus_literal]))
            self.knowledge_base.not_has_wumpus.add((current_x, current_y))

    
    def remove_wumpus_and_update_knowledge_advanced(self, wumpus_x, wumpus_y):
        """
        Remove wumpus and update knowledge base comprehensively.
        Based on ai-project-02's wumpus removal logic.
        """

        no_wumpus_literal = Literal(LiteralType.W, (wumpus_x, wumpus_y), is_negative=True)
        self.add_knowledge(Clause([no_wumpus_literal]))

        if hasattr(self.knowledge_base, 'has_wumpus'):
            self.knowledge_base.has_wumpus.discard((wumpus_x, wumpus_y))
        if hasattr(self.knowledge_base, 'not_has_wumpus'):
            self.knowledge_base.not_has_wumpus.add((wumpus_x, wumpus_y))
        
        neighbors = self.get_neighbor((wumpus_x, wumpus_y))
        for neighbor_x, neighbor_y in neighbors:
            if self.is_position_in_bounds((neighbor_x, neighbor_y)):
                self.update_stench_after_wumpus_death_advanced(neighbor_x, neighbor_y)
        
 
        if hasattr(self.knowledge_base, 'not_has_pit'):
            self.knowledge_base.not_has_pit.add((wumpus_x, wumpus_y))

    
    def update_stench_after_wumpus_death_advanced(self, cell_x, cell_y):
        """
        Update stench perception for a cell after wumpus death.
        Based on ai-project-02's stench update logic.
        """
        neighbors = self.get_neighbor((cell_x, cell_y))
        has_wumpus_neighbor = False
        
        for neighbor in neighbors:
            wumpus_literal = Literal(LiteralType.W, neighbor)
            if self.IE.infer(self.knowledge_base, wumpus_literal):
                has_wumpus_neighbor = True
                break

        if not has_wumpus_neighbor:
            for neighbor in neighbors:
                if neighbor not in self.visited:
                    no_wumpus_literal = Literal(LiteralType.W, neighbor, is_negative=True)
                    if not self.IE.infer(self.knowledge_base, no_wumpus_literal):
                        self.add_knowledge(Clause([no_wumpus_literal]))
                        if hasattr(self.knowledge_base, 'not_has_wumpus'):
                            self.knowledge_base.not_has_wumpus.add(neighbor)
        """
        Xử lý percept scream khi bắn trúng wumpus.
        Dựa trên logic của AI project với phong cách code tương tự.
        """
        start_x, start_y = self.position
        dx, dy = self.direction.value

        current_x, current_y = start_x, start_y
        
        while True:
            current_x += dx
            current_y += dy

            if (current_x < 0 or current_x >= self.planner.world_size or 
                current_y < 0 or current_y >= self.planner.world_size):
                break
            
            wumpus_literal = Literal(LiteralType.W, (current_x, current_y))
            no_wumpus_literal = -wumpus_literal
            
            if self.IE.infer(self.knowledge_base, no_wumpus_literal):
                continue
                
            elif self.IE.infer(self.knowledge_base, wumpus_literal):
                self.remove_wumpus_and_update_knowledge(current_x, current_y)
                break
                
            else:
                self.remove_wumpus_and_update_knowledge(current_x, current_y)
                break
    
    def remove_wumpus_and_update_knowledge(self, wumpus_x, wumpus_y):
        """
        Remove wumpus at this cell and update knowledge base.
        """

        no_wumpus_literal = Literal(LiteralType.W, (wumpus_x, wumpus_y), is_negative=True)
        no_wumpus_clause = Clause([no_wumpus_literal])
        self.knowledge_base.add_fact(no_wumpus_clause)
        
        neighbors = self.get_neighbor((wumpus_x, wumpus_y))
        
        for neighbor_x, neighbor_y in neighbors:
            if (0 <= neighbor_x < self.planner.world_size and 
                0 <= neighbor_y < self.planner.world_size):
                
                self.update_stench_after_wumpus_death(neighbor_x, neighbor_y)
        
        self.update_safe_cells_after_wumpus_death(wumpus_x, wumpus_y)
        
    
    def update_stench_after_wumpus_death(self, cell_x, cell_y):
        """
        Update STENCH percept in a cells after wumpus died.
        Check if this cell has any wumpus nearby
        """
     
        cell_neighbors = self.get_neighbor((cell_x, cell_y))

        has_adjacent_wumpus = False
        for nx, ny in cell_neighbors:
            if (0 <= nx < self.planner.world_size and 0 <= ny < self.planner.world_size):
                wumpus_literal = Literal(LiteralType.W, (nx, ny))
                if self.IE.infer(self.knowledge_base, wumpus_literal):
                    has_adjacent_wumpus = True
                    break

        if not has_adjacent_wumpus:
            no_stench_fact = Clause([Literal(LiteralType.S, (cell_x, cell_y), is_negative=True)])
            self.knowledge_base.add_fact(no_stench_fact)

    def update_safe_cells_after_wumpus_death(self, wumpus_x, wumpus_y):
        """
        Update information about safe cells after wumpus died
        """

        neighbors = self.get_neighbor((wumpus_x, wumpus_y))
        
        for nx, ny in neighbors:
            if (0 <= nx < self.planner.world_size and 0 <= ny < self.planner.world_size):

                pit_literal = Literal(LiteralType.P, (nx, ny))
                if not self.IE.infer(self.knowledge_base, pit_literal):

                    no_wumpus_here = Literal(LiteralType.W, (nx, ny), is_negative=True)
                    no_wumpus_fact = Clause([no_wumpus_here])
                    self.knowledge_base.add_fact(no_wumpus_fact)

    def is_position_in_bounds(self, pos):
        """Check if position is within known world boundaries"""
        if self.size == -1:
            return 0 <= pos[0] and 0 <= pos[1]
        return 0 <= pos[0] < self.size and 0 <= pos[1] < self.size
    
    
    def get_neighbor(self, position):
        """
        Get neighboring cells of the current position.
        Returns a set of tuples representing neighboring positions.
        """
        x, y = position
        neighbors = []
        
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_x, new_y = x + dx, y + dy
            if self.is_position_in_bounds((new_x, new_y)):
                neighbors.append((new_x, new_y))

        return neighbors

    def is_cell_safe(self, cell):
        return not self.IE.infer(self.knowledge_base, Literal(LiteralType.P, cell)) and not self.IE.infer(self.knowledge_base, Literal(LiteralType.W, cell))

    def find_safe_unexplored_cells(self):
        """Find a safe unexplored cell."""
        if self.is_advanced:
            return [cell for cell in self.knowledge_base.not_has_pit if cell not in self.visited]

        return [cell for cell in self.knowledge_base.not_has_wumpus if cell in self.knowledge_base.not_has_pit and cell not in self.visited]

    def decide_actions(self, percept):
        
        actions = []
        goal = (0, 0)
        if percept.glitter:
            actions.append(Action(ActionType.GRAB, self.position))
            self.has_gold = True
            return actions
        
        if self.has_gold and self.position == self.start_position:
            actions.append(Action(ActionType.CLIMB, self.position))
            self.is_winning = True
            return actions
        
        
        if self.has_gold and self.position != self.start_position:
            goal = self.start_position
            planned_actions = self.planner.plan(
                self.knowledge_base,
                self.position,
                goal,
                self.direction,
                self.visited,
                self.size
            )
            if planned_actions:
                return planned_actions
            
        
        safe_unexplored = self.find_safe_unexplored_cells()
        
        if safe_unexplored:
            goal = self.planner.find_closest_safe_cell(
                self.position, 
                safe_unexplored
            )
            
        else:
            if not self.is_shoot and self.last_stench_position is not None:
                goal = self.can_shoot_wumpus()
                if goal == self.position:
                    neighbors = self.get_neighbor(self.position)
                    for neighbor in neighbors:
                        wumpus_literal = Literal(LiteralType.W, neighbor)
                        if self.IE.infer(self.knowledge_base, wumpus_literal):
                            dx = neighbor[0] - self.position[0]
                            dy = neighbor[1] - self.position[1]
                            
                            if dx == 0 and dy == 1:
                                target_dir = Direction.EAST
                            elif dx == 0 and dy == -1:
                                target_dir = Direction.WEST
                            elif dx == -1 and dy == 0:
                                target_dir = Direction.NORTH
                            elif dx == 1 and dy == 0:
                                target_dir = Direction.SOUTH
                            else:
                                continue
                            
                            actions = []
                            current_dir = self.direction
                            if current_dir.turn_left() == target_dir:
                                actions.append(Action(ActionType.TURN_LEFT, self.position))
                            elif current_dir.turn_right() == target_dir:
                                actions.append(Action(ActionType.TURN_RIGHT, self.position))
                            elif current_dir == target_dir:
                                pass
                            else:
                                actions.append(Action(ActionType.TURN_LEFT, self.position))
                                actions.append(Action(ActionType.TURN_LEFT, self.position))

                            actions.append(Action(ActionType.SHOOT, self.position))
                            return actions
                    
                    
                    if percept.stench:
                        
                        priority_directions = [Direction.SOUTH, Direction.EAST, Direction.NORTH, Direction.WEST]
                        
                        for target_dir in priority_directions:
                            actions = []
                            current_dir = self.direction
                            
                            if current_dir == target_dir:
                                pass
                            elif current_dir.turn_left() == target_dir:
                                actions.append(Action(ActionType.TURN_LEFT, self.position))
                            elif current_dir.turn_right() == target_dir:
                                actions.append(Action(ActionType.TURN_RIGHT, self.position))
                            else:
                                actions.append(Action(ActionType.TURN_LEFT, self.position))
                                actions.append(Action(ActionType.TURN_LEFT, self.position))

                            actions.append(Action(ActionType.SHOOT, self.position))
                            
                            return actions
            else:    
                
                
                if self.position == self.start_position and percept.breeze and percept.stench:
                    planned_actions = [Action(ActionType.CLIMB, self.position)]
                    return planned_actions
                risk_cell = [cell for cell in self.knowledge_base.consider if cell not in self.visited]
                if risk_cell:
                    goal = min(risk_cell, key=lambda cell: (self.planner.risk_estimate(cell, self.knowledge_base, self.visited), abs(cell[0] - self.position[0]) + abs(cell[1] - self.position[1])))
                else:
                    goal = self.start_position
                    actions = self.planner.plan(
                        self.knowledge_base,
                        self.position,
                        goal,
                        self.direction,
                        self.visited,
                        self.size
                    )
                    actions.append(Action(ActionType.CLIMB, self.start_position))
                    return actions

        if self.is_shoot:
            pass
        actions = self.planner.plan(
            self.knowledge_base,
            self.position,
            goal,
            self.direction,
            self.visited,
            self.size
        )
        
        if not actions:
            goal = self.start_position
            actions = self.planner.plan(
                self.knowledge_base,
                self.position,
                goal,
                self.direction,
                self.visited,
                self.size
            )
            actions.append(Action(ActionType.CLIMB, self.start_position))

        return actions



    def consider_shooting(self):
        """Consider shooting arrow if wumpus is likely in a specific direction."""
        ie = InferenceEngine()
        
        for direction in [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]:
            dx, dy = direction.value
            target_pos = (self.position[0] + dx, self.position[1] + dy)

            if (0 <= target_pos[0] < self.planner.world_size and 
                0 <= target_pos[1] < self.planner.world_size):
                
                wumpus_literal = Literal(LiteralType.W, target_pos)
                if ie.infer(self.knowledge_base, wumpus_literal):

                    direction_str = direction.name
                    current_direction_str = self.direction.name if hasattr(self.direction, 'name') else self.direction
                    turn_actions = self.planner.get_turn_actions(current_direction_str, direction_str)
                    if turn_actions:
                        return turn_actions[0]
                    else:
                        self.is_shoot = True
                        return Action(ActionType.SHOOT, self.position)
        
        return None
    
    def can_shoot_wumpus(self):
        """
        Check if we can shoot a wumpus. Based on ai-project-02 shooting logic.
        Returns True if we have arrow and either:
        1. We know where a wumpus is located
        2. We have a good shooting position based on stench
        """
            
        if len(self.knowledge_base.has_wumpus) > 0:
            wumpus_pos = random.choice([cell for cell in self.knowledge_base.has_wumpus])
            if wumpus_pos:
                try:
                    pos = min([cell for cell in self.get_neighbor(wumpus_pos) if cell in self.visited], key=lambda cell: abs(cell[0] - self.position[0]) + abs(cell[1] - self.position[1]))
                    self.last_stench_position = pos
                except:
                    return self.last_stench_position

        return self.last_stench_position
        
        
    def has_stench_shooting_opportunity(self):
        
        wumpus_pos = random.choice(self.knowledge_base.has_wumpus) if self.knowledge_base.has_wumpus else None
        if wumpus_pos:
            goal = random.choice([cell for cell in self.get_neighbor(wumpus_pos) if cell in self.visited])
            if goal:
                return True

        return False
        
    def plan_wumpus_shooting(self):
        """
        Plan shooting sequence similar to ai-project-02 logic.
        Returns list of actions to execute shooting.
        """
        if self.is_shoot:
            return []
            
        target_wumpus = self.find_target_wumpus()
        if target_wumpus:
            return self.create_shooting_sequence(target_wumpus)
            
        stench_target = self.find_stench_based_target()
        if stench_target:
            return self.create_shooting_sequence(stench_target)
            
        return []
        
    def find_target_wumpus(self):
        """
        Find the nearest known wumpus position.
        Based on ai-project-02's nearest wumpus selection.
        """
        if not hasattr(self.knowledge_base, 'has_wumpus') or not self.knowledge_base.has_wumpus:
            return None

        nearest_wumpus = min(
            self.knowledge_base.has_wumpus,
            key=lambda wumpus: abs(wumpus[0] - self.position[0]) + abs(wumpus[1] - self.position[1])
        )
        
        return nearest_wumpus
        
    def find_stench_based_target(self):
        """
        Find potential wumpus target based on stench and inference.
        Similar to ai-project-02's stench-based targeting.
        """
        neighbors = self.get_neighbor(self.position)
        
        for neighbor in neighbors:
            wumpus_literal = Literal(LiteralType.W, neighbor)
            if self.IE.infer(self.knowledge_base, wumpus_literal):
                return neighbor
                
        return None
        
    def create_shooting_sequence(self, target_pos):
        """
        Create sequence of actions to shoot at target position.
        Based on ai-project-02's shooting sequence creation.
        """
        actions = []
        
        dx = target_pos[0] - self.position[0]
        dy = target_pos[1] - self.position[1]
        
        target_direction = None
        if dx == 1 and dy == 0:
            target_direction = Direction.EAST
        elif dx == -1 and dy == 0:
            target_direction = Direction.WEST
        elif dx == 0 and dy == 1:
            target_direction = Direction.NORTH
        elif dx == 0 and dy == -1:
            target_direction = Direction.SOUTH
            
        if target_direction is None:
            return self.plan_shooting_position(target_pos)

        turn_actions = self.get_turn_actions_to_direction(target_direction)
        actions.extend(turn_actions)
        
        actions.append(Action(ActionType.SHOOT, self.position))
        
        return actions
        
    def plan_shooting_position(self, wumpus_pos):
        """
        Plan movement to a position where we can shoot the wumpus.
        Based on ai-project-02's shooting position planning.
        """
        wumpus_neighbors = self.get_neighbor(wumpus_pos)
        shooting_positions = [pos for pos in wumpus_neighbors if pos in self.visited]
        
        if not shooting_positions:
            return []
            
        shooting_pos = min(
            shooting_positions,
            key=lambda pos: abs(pos[0] - self.position[0]) + abs(pos[1] - self.position[1])
        )
        
        path_actions = self.planner.plan(
            self.knowledge_base,
            self.position,
            shooting_pos,
            self.direction,
            self.visited,
            self.size
        )
        
  
        dx = wumpus_pos[0] - shooting_pos[0]
        dy = wumpus_pos[1] - shooting_pos[1]
        
        target_direction = None
        if dx == 1 and dy == 0:
            target_direction = Direction.EAST
        elif dx == -1 and dy == 0:
            target_direction = Direction.WEST
        elif dx == 0 and dy == 1:
            target_direction = Direction.NORTH
        elif dx == 0 and dy == -1:
            target_direction = Direction.SOUTH
            
        if target_direction:
          
            turn_actions = self.get_turn_actions_to_direction(target_direction)
            path_actions.extend(turn_actions)
            path_actions.append(Action(ActionType.SHOOT, shooting_pos))
            
        return path_actions
        
    def get_turn_actions_to_direction(self, target_direction):
        """
        Get sequence of turn actions to face target direction.
        Based on ai-project-02's turn logic.
        """
        actions = []
        current_dir = self.direction
        
        while current_dir != target_direction:
    
            left_dir = current_dir.turn_left()
            right_dir = current_dir.turn_right()
            
            if left_dir == target_direction:
                actions.append(Action(ActionType.TURN_LEFT, self.position))
                current_dir = left_dir
            elif right_dir == target_direction:
                actions.append(Action(ActionType.TURN_RIGHT, self.position))
                current_dir = right_dir
            else:
              
                actions.append(Action(ActionType.TURN_RIGHT, self.position))
                current_dir = right_dir
                
        return actions
    
    def turn_to_wumpus(self, path_to_shooting_position, wumpus_pos):
        """
        Generate action sequence to reach shooting position and turn toward wumpus.
        Based on AI project shooting mechanics but with different code style.
        
        Args:
            path_to_shooting_position: List of (row, col) positions to reach shooting spot
            wumpus_pos: Tuple (row, col) of wumpus position
            
        Returns:
            List of actions to execute for complete shooting sequence
        """
        if self.is_shoot:
            return []
            
        actions = []
        
        current_pos = self.position
        current_dir = self.direction
        
        if path_to_shooting_position and len(path_to_shooting_position) > 1:
            for i in range(len(path_to_shooting_position) - 1):
                from_pos = path_to_shooting_position[i]
                to_pos = path_to_shooting_position[i + 1]
                
                dr = to_pos[0] - from_pos[0]
                dc = to_pos[1] - from_pos[1]
                
                required_direction = None
                for direction in Direction:
                    if direction.value == (dr, dc):
                        required_direction = direction
                        break
                
                if required_direction:
                    turns = self._calculate_turns_needed(current_dir, required_direction)
                    for turn in turns:
                        actions.append(Action(turn, current_pos))
                    current_dir = required_direction
                    
                    actions.append(Action(ActionType.FORWARD, current_pos))
                    current_pos = to_pos
        
        shooting_pos = path_to_shooting_position[-1] if path_to_shooting_position else self.position
        final_direction = current_dir
    
        wumpus_direction = self._get_direction_to_target(shooting_pos, wumpus_pos)
        
        if wumpus_direction:
            turns_to_wumpus = self._calculate_turns_needed(final_direction, wumpus_direction)
            for turn in turns_to_wumpus:
                actions.append(Action(turn, shooting_pos))
            
            actions.append(Action(ActionType.SHOOT, shooting_pos))
        
        return actions
    
    def _calculate_turns_needed(self, current_direction, target_direction):
        """
        Calculate the sequence of turns needed to face target direction.
        Based on AI project logic with optimized turn calculation.
        """
        if current_direction == target_direction:
            return []
        
        right_turns = 0
        test_direction = current_direction
        while test_direction != target_direction and right_turns < 4:
            test_direction = test_direction.turn_right()
            right_turns += 1

        left_turns = 0
        test_direction = current_direction
        while test_direction != target_direction and left_turns < 4:
            test_direction = test_direction.turn_left()
            left_turns += 1

        if right_turns <= left_turns:
            return [ActionType.TURN_RIGHT] * right_turns
        else:
            return [ActionType.TURN_LEFT] * left_turns
    
    def _get_direction_to_target(self, from_pos, to_pos):
        """
        Get the direction from one position to another.
        Returns Direction enum if positions are adjacent, None otherwise.
        """
        dr = to_pos[0] - from_pos[0]
        dc = to_pos[1] - from_pos[1]
        
        for direction in Direction:
            if direction.value == (dr, dc):
                return direction
        
        return None
    
    def find_optimal_shooting_position(self, wumpus_pos):
        """
        Find the best position to shoot at wumpus from.
        Prioritizes safe positions adjacent to wumpus.
        """
        shooting_candidates = []
        
        for direction in Direction:
            dr, dc = direction.value
            candidate_pos = (wumpus_pos[0] + dr, wumpus_pos[1] + dc)
            
            if (0 <= candidate_pos[0] < self.planner.world_size and 
                0 <= candidate_pos[1] < self.planner.world_size):
                
                pit_literal = Literal(LiteralType.P, candidate_pos)
                ie = InferenceEngine()
                if not ie.infer(self.knowledge_base, pit_literal):
                    current_direction_str = self.direction.name if hasattr(self.direction, 'name') else self.direction
                    
                    try:
                        actions = self.planner.plan(
                            self.knowledge_base,
                            self.position,
                            candidate_pos,
                            current_direction_str,
                            self.visited,
                            self.size
                        )
                        
                        if actions:
                            shooting_candidates.append({
                                'position': candidate_pos,
                                'path': self._actions_to_path(actions, self.position),
                                'distance': len(actions)
                            })
                    except Exception as e:
                        continue
        
        if shooting_candidates:
            return min(shooting_candidates, key=lambda x: x['distance'])
        
        return None
    
    def _actions_to_path(self, actions, start_pos):
        """
        Convert a list of actions to a path of positions.
        """
        path = [start_pos]
        current_pos = start_pos
        current_dir = self.direction
        
        for action in actions:
            if action.action_type == ActionType.FORWARD:
                dr, dc = current_dir.value
                new_pos = (current_pos[0] + dr, current_pos[1] + dc)
                path.append(new_pos)
                current_pos = new_pos
            elif action.action_type == ActionType.TURN_LEFT:
                current_dir = current_dir.turn_left()
            elif action.action_type == ActionType.TURN_RIGHT:
                current_dir = current_dir.turn_right()
        
        return path
    
    
    
    def fallback_action(self):
        """Last resort actions when no good options available."""
        if len(self.visited) > 1:
            safe_visited = list(self.visited - {self.position})
            if safe_visited:
                current_direction_str = self.direction.name if hasattr(self.direction, 'name') else self.direction
                target = self.planner.find_closest_safe_cell(self.position, safe_visited, current_direction_str)
                if target:
                    planned_actions = self.planner.plan(
                        self.knowledge_base,
                        self.position,
                        target,
                        current_direction_str,
                        self.visited,
                        self.size
                    )
                    if planned_actions:
                        return planned_actions[:1]
        
        if self.position == (0, 0):
            return [Action(ActionType.CLIMB, self.position)]
        else:
            current_direction_str = self.direction.name if hasattr(self.direction, 'name') else self.direction
            planned_actions = self.planner.plan(
                self.knowledge_base,
                self.position,
                (0, 0),
                current_direction_str, 
                self.visited,
                self.size
            )
            if planned_actions:
                return planned_actions[:1]
        
        return []
    

    def handle_wumpus_movement(self, env):
        """
        Handle Wumpus movement in advanced setting.
        Called after every 5 agent actions.
        """

        current_percept = env.get_current_percept(self.position)
        
        cell = env.get_cell(self.position)
        if cell and cell.has_wumpus:
            self.is_died = True
            return
        
        self.perceive(current_percept, self.position, env)
    
    def get_performance_metrics(self):
        """Return performance metrics for evaluation."""
        return {
            'score': self.score,
            'actions_taken': self.action_count,
            'won': self.is_winning,
            'died': self.is_died,
            'has_gold': self.has_gold,
            'cells_visited': len(self.visited),
            'action_log': self.action_log
        }
    
    def enable_moving_wumpus(self):
        """Enable advanced moving wumpus mode."""
        self.moving_wumpus_mode = True

    def is_terminated_status(self):
        return self.is_terminated or self.is_winning or self.is_died

    def add_knowledge(self, fact: Clause):
        self.knowledge_base.add_fact(fact)

    def perceive(self, percept, position, env):
        """
        Add logical axioms to knowledge base based on percepts.
        
        Propositional Logic Encoding for Wumpus World:
        
        1. Breeze Rules:
           - Breeze(x,y) ↔ (Pit(x-1,y) ∨ Pit(x+1,y) ∨ Pit(x,y-1) ∨ Pit(x,y+1))
           - If Breeze(x,y), then at least one adjacent cell has a pit
           - If ¬Breeze(x,y), then no adjacent cells have pits
        
        2. Stench Rules:
           - Stench(x,y) ↔ (Wumpus(x-1,y) ∨ Wumpus(x+1,y) ∨ Wumpus(x,y-1) ∨ Wumpus(x,y+1))
           - If Stench(x,y), then at least one adjacent cell has a wumpus
           - If ¬Stench(x,y), then no adjacent cells have wumpuses
        
        3. Safety Rules:
           - Current position is safe: ¬Pit(x,y) ∧ ¬Wumpus(x,y)
        
        4. Gold Rules:
           - If Glitter(x,y), then Gold(x,y)
        """
        
        adjacent_positions = self.get_neighbor(position)
    
        if percept.breeze:
            pit_literals = [Literal(LiteralType.P, pos) for pos in adjacent_positions]
            if pit_literals:
                self.add_knowledge(Clause(pit_literals))
        else:
            for pos in adjacent_positions:

                self.knowledge_base.not_has_pit.add(pos)
                self.knowledge_base.has_pit.discard(pos)
        if percept.stench:

            self.last_stench_position = position
            wumpus_literals = [Literal(LiteralType.W, pos) for pos in adjacent_positions]
            if wumpus_literals:
                self.add_knowledge(Clause(wumpus_literals))
        else:

            for pos in adjacent_positions:

                self.knowledge_base.has_wumpus.discard(pos)
            




