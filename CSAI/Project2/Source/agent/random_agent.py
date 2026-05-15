import random
from environment.world import WumpusWorld
from utils import *
from utils.direction import Direction
from collections import deque


class RandomAgent:
    def __init__(self, env):
        self.size = env.size if hasattr(env, 'size') else 8
        self.wumpus_number = env.wumpus_number
        self.position = env.agent_position
        self.direction = env.agent_direction
        self.has_gold = False
        self.is_winning = False
        self.is_terminated = False
        self.is_died = False
        self.start_position = env.agent_position
        
        self.score = 0
        self.action_count = 0
        self.visited = set()
        self.is_shoot = False
        
        self.explored_cells = set()
        self.stench_cells = set()
        self.breeze_cells = set()
        
        self.return_path = []
        self.returning_to_start = False
        
    def run(self, env: WumpusWorld):

        random.seed()
        
        percept = env.get_current_percept(self.position)
        self.perceive_simple(percept, self.position)
        self.visited.add(self.position)
        
        while not self.is_terminated_status() and not self.is_winning and not self.is_died:
            
            action = self.decide_action(percept, env)
            
            if action:
                percept = self.apply_action(action, env)
                self.action_count += 1
            else:

                break
                

        
    def decide_action(self, percept, env):
        if percept.glitter and not self.has_gold:

            return Action(ActionType.GRAB, self.position)
        
        if self.has_gold and self.position == self.start_position:
            self.is_winning = True
            return Action(ActionType.CLIMB, self.position)
        
        if self.has_gold and self.position != self.start_position:
            return self.get_return_action()
        
        return self.get_random_action(env)
    
    def get_return_action(self):
        if not self.returning_to_start or not self.return_path:
            self.return_path = self.find_path_to_start()
            self.returning_to_start = True
            
        if not self.return_path:
            return self.get_random_action_basic()
            
        next_position = self.return_path[0]
        action = self.get_action_to_position(next_position)
        
        if action and action.action_type == ActionType.FORWARD:
            if self.get_forward_position() == next_position:
                self.return_path.pop(0)
                
        return action
    
    def find_path_to_start(self):
        if self.position == self.start_position:
            return []
            
        queue = deque([(self.position, [])])
        visited_search = {self.position}
        
        while queue:
            current_pos, path = queue.popleft()
            
            x, y = current_pos
            adjacent_positions = [
                (x-1, y),
                (x+1, y),
                (x, y-1),
                (x, y+1)
            ]
            
            for next_pos in adjacent_positions:
                if (next_pos in self.visited and 
                    next_pos not in visited_search and
                    self.is_position_valid(next_pos)):
                    
                    new_path = path + [next_pos]
                    
                    if next_pos == self.start_position:
                        return new_path
                        
                    queue.append((next_pos, new_path))
                    visited_search.add(next_pos)
        
        return []
    
    def get_action_to_position(self, target_position):
        target_x, target_y = target_position
        curr_x, curr_y = self.position
        
        if target_x < curr_x:
            needed_direction = Direction.NORTH
        elif target_x > curr_x:
            needed_direction = Direction.SOUTH
        elif target_y < curr_y:
            needed_direction = Direction.WEST
        elif target_y > curr_y:
            needed_direction = Direction.EAST
        else:
            return Action(ActionType.FORWARD, self.position)
            
        if self.direction != needed_direction:
            if self.direction.turn_left() == needed_direction:
                return Action(ActionType.TURN_LEFT, self.position)
            elif self.direction.turn_right() == needed_direction:
                return Action(ActionType.TURN_RIGHT, self.position)
            else:
                return Action(ActionType.TURN_LEFT, self.position)
        else:
            return Action(ActionType.FORWARD, self.position)
    
    def get_random_action(self, env):
        possible_actions = []
        
        possible_actions.extend([
            Action(ActionType.TURN_LEFT, self.position),
            Action(ActionType.TURN_RIGHT, self.position)
        ])
        
        forward_pos = self.get_forward_position()
        if self.is_position_valid(forward_pos):
            possible_actions.append(Action(ActionType.FORWARD, self.position))
        
        if not self.is_shoot and random.random() < 0.05:
            possible_actions.append(Action(ActionType.SHOOT, self.position))
        
        if self.position == self.start_position and random.random() < 0.02:
            possible_actions.append(Action(ActionType.CLIMB, self.position))
        
        if possible_actions:
            return random.choice(possible_actions)
        else:
            return Action(ActionType.TURN_LEFT, self.position)
    
    def get_random_action_basic(self):
        actions = [
            Action(ActionType.TURN_LEFT, self.position),
            Action(ActionType.TURN_RIGHT, self.position)
        ]
        
        forward_pos = self.get_forward_position()
        if self.is_position_valid(forward_pos):
            actions.append(Action(ActionType.FORWARD, self.position))
            
        return random.choice(actions)
    
    def get_forward_position(self):
        x, y = self.position
        dx, dy = self.direction.value
        return (x + dx, y + dy)
    
    def is_position_valid(self, pos):
        x, y = pos
        return 0 <= x < self.size and 0 <= y < self.size
    
    def apply_action(self, action, env):
        percept = env.receive_action(action)
        
        if action.action_type == ActionType.FORWARD:
            if not percept.bump:
                self.position = env.agent_position
                self.visited.add(self.position)
            else:
                pass
            self.score -= 1
        
        elif action.action_type in [ActionType.TURN_LEFT, ActionType.TURN_RIGHT]:
            self.direction = env.agent_direction
            self.score -= 1
            
        
        elif action.action_type == ActionType.GRAB:
            if percept.glitter:
                self.has_gold = True
                self.score += 10
            else:

                pass
        
        elif action.action_type == ActionType.CLIMB:
            if self.position == self.start_position:
                if self.has_gold:
                    self.is_winning = True
                    self.score += 1000

                else:
                    self.is_winning = False

            else:
               
                pass
        
        elif action.action_type == ActionType.SHOOT:
            self.is_shoot = True
            self.score -= 10
            if percept.scream:
                self.wumpus_number -= 1


            else:

                pass
        
        self.perceive_simple(percept, self.position)
        
        if not env.agent_alive:
            self.is_died = True
            self.score -= 1000

        
        if env.game_over:
            self.is_terminated = True
        
        return percept
    
    def perceive_simple(self, percept, position):
        if percept.stench:
            self.stench_cells.add(position)

        
        if percept.breeze:
            self.breeze_cells.add(position)

        
        if percept.glitter:

            pass
        
        if percept.bump:

            pass
        
        self.explored_cells.add(position)
    
    def debug(self, env, visited_cells=None):
        if visited_cells is None:
            visited_cells = set()
            
        
        for x in range(env.size):
            row_str = ""
            for y in range(env.size):
                cell_content = ""
                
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
                    cell_content += "X"

                cell = env.board[x][y]
                if cell.has_wumpus:
                    cell_content += "W"
                if cell.has_pit:
                    cell_content += "P"
                if cell.has_gold:
                    cell_content += "G"
                
                if not cell_content:
                    cell_content = "."
                
                row_str += f"{cell_content:>4} "
            
    
    def is_terminated_status(self):
        return self.is_terminated or self.is_winning or self.is_died
    
    def get_performance_metrics(self):
        return {
            'score': self.score,
            'actions_taken': self.action_count,
            'won': self.is_winning,
            'died': self.is_died,
            'has_gold': self.has_gold,
            'cells_visited': len(self.visited),
            'visited_cells': sorted(list(self.visited)),
            'stench_detected': len(self.stench_cells),
            'breeze_detected': len(self.breeze_cells),
            'arrow_used': self.is_shoot,
            'final_position': self.position,
            'start_position': self.start_position
        }
