import json
import random
from utils.percept import Percept
from utils.action import ActionType, Action
from utils.direction import Direction

class Cell:

    def __init__(self, has_pit = False, has_wumpus = False, has_gold = False):
        self.has_pit = has_pit
        self.has_wumpus = has_wumpus
        self.has_gold = has_gold
    
    def is_safe(self):
        return not self.has_pit and not self.has_wumpus

class WumpusWorld:
    """Simulates the Wumpus World environment."""
    def __init__(self, map_size = 8, wumpus_number = 2, pit_probability = 0.1, map_file=None, seed=None, is_advanced = False):
        self.map_size = map_size
        self.wumpus_number = wumpus_number
        self.pit_probability = pit_probability
        self.seed = seed
        self.wumpus_positions = []
        self.agent_position = (0, 0)
        self.board = [[Cell() for _ in range(map_size)] for _ in range(map_size)]
        if seed is not None:
            random.seed(seed)
        else:
            pass
            
        self.initial_random_map()

        self.agent_direction = Direction.EAST
        self.agent_alive = True
        self.agent_has_gold = False
        self.agent_score = 0
        self.game_over = False
        self.wumpus_scream = False
        self.last_bump = False
        self.is_advanced = is_advanced

    def get_valid_neighbors(self, position):
        x, y = position
        neighbors = []
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.map_size and 0 <= ny < self.map_size:
                if not self.board[nx][ny].has_wumpus and not self.board[nx][ny].has_pit and not self.board[nx][ny].has_gold:
            
                    neighbors.append((nx, ny))
        return neighbors

    def moving_wumpus(self):
        """
        Move each Wumpus to a random adjacent cell according to Advanced mode rules:
        - Move to valid adjacent cells (N, S, E, W) chosen uniformly at random
        - Cannot move into walls, other wumpuses, or pits
        - If no valid moves, stays in place
        - If moves into agent cell, agent dies
        Returns: (moved_count, killed_agent)
        """
        moved_count = 0
        killed_agent = False
        
        cells = [cell for cell in self.wumpus_positions]
        for x, y in cells:
     
            neighbors = self.get_valid_neighbors((x, y))
            if neighbors:
                new_position = random.choice(neighbors)
      
                self.board[x][y].has_wumpus = False
                self.board[new_position[0]][new_position[1]].has_wumpus = True
                self.wumpus_positions.remove((x, y))
                self.wumpus_positions.append(new_position)
                
                moved_count += 1
                
                if new_position == self.agent_position:
                    self.agent_alive = False
                    self.game_over = True
                    killed_agent = True
        
        if killed_agent:
            pass
            
        return moved_count, killed_agent

    def load_map(self, map_file):
        if map_file is None:
            return
            
        try:
            with open(map_file, 'r') as f:
                map_data = json.load(f)

            self.size = map_data["size"]
            self.board = [[Cell(False, False, False) for _ in range(self.size)] for _ in range(self.size)]

            if "wumpus" in map_data:
                self.wumpus_positions = map_data["wumpus"]
                for pos in self.wumpus_positions:
                    x, y = pos
                    self.board[x][y].has_wumpus = True

            if "pits" in map_data:
                for pos in map_data["pits"]:
                    x, y = pos
                    self.board[x][y].has_pit = True

            if "gold" in map_data:
                x, y = map_data["gold"]
                self.board[x][y].has_gold = True

            if "agent" in map_data:
                self.agent_position = tuple(map_data["agent"])

        except FileNotFoundError:
            pass
            
    def initial_random_map(self):
        """
        Tạo một map ngẫu nhiên cho Wumpus World dựa trên các thuộc tính:
        - map_size: kích thước map
        - wumpus_number: số lượng wumpus
        - pit_probability: xác suất có pit trong mỗi ô
        """
        self.size = self.map_size
        self.board = [[Cell(False, False, False) for _ in range(self.size)] for _ in range(self.size)]
        self.wumpus_positions = []
        
        
        all_positions = []
        for x in range(self.size):
            for y in range(self.size):
                if (x, y) != (0, 0):
                    all_positions.append((x, y))
        
        if self.wumpus_number > 0 and len(all_positions) >= self.wumpus_number:
            wumpus_positions = random.sample(all_positions, self.wumpus_number)
            self.wumpus_positions = wumpus_positions
            
            for pos in wumpus_positions:
                x, y = pos
                self.board[x][y].has_wumpus = True
                if pos in all_positions:
                    all_positions.remove(pos)
        
        pit_positions = []
        for pos in all_positions[:]: 
            if random.random() < self.pit_probability:
                x, y = pos
                self.board[x][y].has_pit = True
                pit_positions.append(pos)
                all_positions.remove(pos)
        gold_position = None
        if all_positions:
            gold_position = random.choice(all_positions)
            x, y = gold_position
            self.board[x][y].has_gold = True
        else:
            corner_pos = (self.size - 1, self.size - 1)
            if not self.board[corner_pos[0]][corner_pos[1]].has_wumpus and not self.board[corner_pos[0]][corner_pos[1]].has_pit:
                self.board[corner_pos[0]][corner_pos[1]].has_gold = True
                gold_position = corner_pos
        
        
        return self.board
    
    def debug(self, visited_cells=None):
        """
        Hiển thị map hiện tại với các ký hiệu:
        A = Agent, W = Wumpus, P = Pit, G = Gold, S = Stench, B = Breeze, X = Visited, . = Empty
        Map được hiển thị với (0,0) ở góc trái dưới
        """
        pass

    def get_cell(self, position):
        return self.board[position[0]][position[1]] if self.is_cell_valid(position) else None

    def is_cell_valid(self, position):
        x, y = position
        return 0 <= x < self.size and 0 <= y < self.size

    def get_neighbor_positions(self, position):
        x, y = position
        neighbors = []
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_x, new_y = x + dx, y + dy
            if self.is_cell_valid((new_x, new_y)):
                neighbors.append((new_x, new_y))
        return neighbors

    def get_current_percept(self, position):
        x, y = position
        
        if not self.is_cell_valid(position):
            return Percept(bump=True)

        cell = self.get_cell(position)
        return Percept(
            bump=False,
            breeze=any(self.get_cell(neighbor).has_pit for neighbor in self.get_neighbor_positions(position)),
            stench=any(self.get_cell(neighbor).has_wumpus for neighbor in self.get_neighbor_positions(position)),
            glitter=cell.has_gold
        )
        
    def receive_action(self, action):
        """
        Môi trường bị Agent tác động phải thay đổi theo và cập nhật các thông số của môi trường.
        Returns: Percept object với thông tin cảm nhận mới
        """
        if self.game_over:
            return self.get_percept()
        
        self.wumpus_scream = False
        self.last_bump = False

        if action.action_type == ActionType.FORWARD:
            new_x, new_y = self.agent_position
            dx, dy = self.agent_direction.value
            new_x += dx
            new_y += dy
                
            if 0 <= new_x < self.size and 0 <= new_y < self.size:
                self.agent_position = (new_x, new_y)
                
                current_cell = self.get_cell(self.agent_position)
                if current_cell.has_wumpus or current_cell.has_pit:
                    self.agent_alive = False
                    self.game_over = True
            else:
                self.last_bump = True
                
        elif action.action_type == ActionType.TURN_LEFT:
            self.agent_direction = self.agent_direction.turn_left()
            
        elif action.action_type == ActionType.TURN_RIGHT:
            self.agent_direction = self.agent_direction.turn_right()
            
        elif action.action_type == ActionType.GRAB:
            current_cell = self.get_cell(self.agent_position)
            if current_cell.has_gold:
                current_cell.has_gold = False
                self.agent_has_gold = True
                
        elif action.action_type == ActionType.CLIMB:
            if self.agent_position == (0, 0):
                self.game_over = True
                if self.agent_has_gold:
                    pass
        elif action.action_type == ActionType.SHOOT:
                self.agent_score -= 10  
                
       
                arrow_x, arrow_y = self.agent_position
                
         
                dx, dy = self.agent_direction.value

                for i in range(1, self.map_size):
                    arrow_x += dx
                    arrow_y += dy
                    
                    if (arrow_x, arrow_y) in self.wumpus_positions and self.board[arrow_x][arrow_y].has_wumpus:
                        self.wumpus_positions.remove((arrow_x, arrow_y))
                        self.board[arrow_x][arrow_y].has_wumpus = False
                        self.wumpus_scream = True
                        break
        else:
            raise ValueError(f"Unknown action: {action.action_type}")
       
        if action.action_type != ActionType.CLIMB:
            self.agent_score -= 1
    
        return self.get_percept()

    

    def get_percept(self):
        """Tạo percept dựa trên vị trí hiện tại của agent"""
        from utils.percept import Percept
        
        current_cell = self.get_cell(self.agent_position)
        neighbors = self.get_neighbor_positions(self.agent_position)
        
  
        stench = any(self.get_cell(pos).has_wumpus for pos in neighbors)
        

        breeze = any(self.get_cell(pos).has_pit for pos in neighbors)
        
     
        glitter = current_cell.has_gold
        
     
        scream = self.wumpus_scream
        self.wumpus_scream = False  

        bump = self.last_bump
        self.last_bump = False 

        return Percept(stench=stench, breeze=breeze, glitter=glitter, bump=bump, scream=scream)