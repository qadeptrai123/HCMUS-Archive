import pygame
import sys
import threading
import time
import os
import random
import math
from environment.world import WumpusWorld
from agent.intelligent_agent import IntelligentAgent
from utils.direction import Direction
from utils.action import ActionType, Action
from inference import Literal, LiteralType

# GUI constants
DEFAULT_CELL_SIZE = 64
PADDING_LEFT = 20
INFO_PANEL_WIDTH = 300
TOP_BAR_HEIGHT = 60
FONT_NAME = 'consolas'
BACKGROUND_COLOR = (20, 20, 28)
LINE_COLOR = (50, 130, 150)
TEXT_COLOR = (250, 250, 250)
GOLD_COLOR = (212, 175, 55)
HIGHLIGHT_COLOR = (255, 255, 0)
BUTTON_COLOR = (70, 70, 90)
BUTTON_HOVER = (120, 120, 150)
BUTTON_TEXT = (240, 240, 255)
ASSET_PATH = 'assets'

class GameGUI:
    def __init__(self, map_size: int = 8, pit_probability: float = 0.2, wumpus_number: int = 2):
        pygame.init()
        self.map_size = map_size
        self.pit_probability = pit_probability
        self.wumpus_number = wumpus_number

        self.cell_size = DEFAULT_CELL_SIZE
        self.width = PADDING_LEFT*2 + self.map_size * self.cell_size + INFO_PANEL_WIDTH
        self.height = TOP_BAR_HEIGHT + self.map_size * self.cell_size + 40
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption('Wumpus World')
        self.clock = pygame.time.Clock()

    
        self.font_small = pygame.font.SysFont(FONT_NAME, 18)
        self.font_medium = pygame.font.SysFont(FONT_NAME, 22, bold=True)
        self.font_big = pygame.font.SysFont(FONT_NAME, 28, bold=True)


        self.original_images = {}
        self.images = {}
        self.load_images()

   
        self.current_seed = self._load_seed_from_file()
        self.env = WumpusWorld(map_size=self.map_size, seed=self.current_seed)
      

        self.running = False
        self.stop_requested = False
        self.action_delay = 0.5
        self.last_percept = None
        self.thread = None
        self.started = False
        self.current_action = None  
        self.percept_history = {}
        self.show_all_elements = False  
        self.notifications = []  
       
        self.result_overlay_shown = False  
        
        
        self.game_mode = "Normal"  
        self.mode_dropdown_open = False
        
        
        self.mode_options = ["Normal", "Advanced"]

       
        self.mode_dropdown_rects = []
        
       
        self.agent = self._create_agent(self.env)
        
       
        self.seed_input = str(self.current_seed) if self.current_seed is not None else ""
        self.seed_input_active = False
        self.seed_input_rect = None

       
        self.board_offset_x = PADDING_LEFT
        self.board_offset_y = TOP_BAR_HEIGHT + 10
        self._calculate_board_properties(initial=True)
        self._rescale_images()


        by = (TOP_BAR_HEIGHT - 40)//2
        
        self.buttons = {
            'play': pygame.Rect(0, by, 80, 40),
            'stop': pygame.Rect(0, by, 80, 40), 
            'reset': pygame.Rect(0, by, 80, 40),
            'random': pygame.Rect(0, by, 80, 40),
            'mode': pygame.Rect(0, by, 100, 40),
        }
        
        self._calculate_control_positions()

        self.seed_input_rect = None

    def _kb_certain_flags(self, pos):
        kb = self.agent.knowledge_base
        IE = getattr(self.agent, "IE", None)

        def provable(lit):
            return IE.infer(kb, lit) if IE is not None else False


        has_pit = provable(Literal(LiteralType.P, pos, is_negative=False)) \
                or (pos in getattr(kb, "has_pit", set()))
        not_pit = provable(Literal(LiteralType.P, pos, is_negative=True)) \
                or (pos in getattr(kb, "not_has_pit", set()))

        has_wumpus = provable(Literal(LiteralType.W, pos, is_negative=False)) \
                    or (pos in getattr(kb, "has_wumpus", set()))
        not_wumpus = provable(Literal(LiteralType.W, pos, is_negative=True)) \
                    or (pos in getattr(kb, "not_has_wumpus", set()))

        safe = not_pit and not_wumpus

        return has_pit, has_wumpus, safe


    def _create_agent(self, env):
        """Create agent based on selected type and sync with game mode."""
        
        agent = IntelligentAgent(env)
        

        if hasattr(env, 'is_advanced'):
            agent.is_advanced = env.is_advanced
            if env.is_advanced:
                pass
            else:
                pass
        
        return agent
    def _create_environment(self, map_size, seed, pit_probability, wumpus_number):
        """Create environment based on current game mode."""
        env = WumpusWorld(map_size=map_size, seed=seed, pit_probability=pit_probability, wumpus_number=wumpus_number)

        if self.game_mode == "Advanced":
            env.is_advanced = True
            
        else:
            env.is_advanced = False
      
        
        return env
    def _load_seed_from_file(self):
        """Load seed from seed.txt file if it exists."""
        try:
            with open('seed.txt', 'r') as f:
                seed_str = f.read().strip()
                if seed_str:
                    return int(seed_str)
        except (FileNotFoundError, ValueError):
            pass
        return None

    def _save_seed_to_file(self, seed):
        """Save seed to seed.txt file."""
        try:
            with open('seed.txt', 'w') as f:
                f.write(str(seed))
        except Exception as e:
            pass

    def _generate_random_seed(self):
        """Generate a random seed and automatically create new map."""
  
        if self.running:
            self.stop_agent()
            time.sleep(0.1)  
        

        new_seed = random.randint(1000000000, 9999999999)
        self.seed_input = str(new_seed)
        self.current_seed = new_seed
        self._save_seed_to_file(new_seed)
        

        self.env = self._create_environment(self.map_size, new_seed, self.pit_probability, self.wumpus_number)
        self.agent = self._create_agent(self.env)
        

        self.last_percept = None
        self.started = False
        self.current_action = None
        self.percept_history = {}
        self.show_all_elements = False
        
        return new_seed

    def _reset_world(self):
        """Reset world sau khi game over/win/terminate để có thể chơi lại."""
        if self.running:
            self.stop_agent()
            time.sleep(0.1)


        self.env = self._create_environment(
            map_size=self.map_size,
            seed=self.current_seed,
            pit_probability=self.pit_probability,
            wumpus_number=self.wumpus_number
        )
        self.agent = self._create_agent(self.env)


        self.last_percept = None
        self.started = False
        self.current_action = None
        self.percept_history = {}
        self.show_all_elements = False


    def _calculate_board_properties(self, initial=False):
        """Responsive board sizing & centering within remaining space (excluding info panel)."""

        map_pixel_width = self.cell_size * self.map_size
        required_width = PADDING_LEFT + map_pixel_width + 20 + INFO_PANEL_WIDTH + PADDING_LEFT
        

        if required_width > self.width:
            self.width = required_width
            self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        
        available_width = self.width - INFO_PANEL_WIDTH - PADDING_LEFT*2 - 20  
        available_height = self.height - TOP_BAR_HEIGHT - 30 
        if available_width < 100 or available_height < 100:
            return
        
      
        cell_w = available_width // self.map_size
        cell_h = available_height // self.map_size
        new_cell = min(cell_w, cell_h, 150)
        new_cell = max(32, new_cell)
        
        changed = new_cell != self.cell_size
        self.cell_size = new_cell
        
       
        board_pixel_width = self.cell_size * self.map_size
        board_pixel_height = self.cell_size * self.map_size
        
        
        self.board_offset_x = PADDING_LEFT
        self.board_offset_y = TOP_BAR_HEIGHT + (available_height - board_pixel_height) // 2
        
        if changed and not initial:
            self._rescale_images()
            self._calculate_control_positions()  

    def _calculate_control_positions(self):
        """Calculate responsive positions for all 6 buttons based on map width."""
        by = (TOP_BAR_HEIGHT - 40)//2
        
       
        map_pixel_width = self.map_size * self.cell_size
        
        
        button_widths = {
            'play': 80, 'stop': 80, 'reset': 80, 'random': 80,
            'mode': 100
        }
        
        total_button_width = sum(button_widths.values())
        button_count = 6
        
        if map_pixel_width > total_button_width:
            spacing = (map_pixel_width - total_button_width) // (button_count + 1)
        else:
            spacing = 5  
        
        start_x = self.board_offset_x
        current_x = start_x + spacing

       
        for button_name in ['play', 'stop', 'reset', 'random', 'mode']:
            self.buttons[button_name].topleft = (current_x, by)
            current_x += button_widths[button_name] + spacing


    def load_images(self):
        def load(name, *, required=True):
            path = os.path.join(ASSET_PATH, name)
            if not os.path.exists(path):
                if required:
                    surf = pygame.Surface((DEFAULT_CELL_SIZE, DEFAULT_CELL_SIZE))
                    surf.fill((100, 0, 0))
                    return surf
                return None
            try:
                return pygame.image.load(path).convert_alpha()
            except Exception:
                if required:
                    surf = pygame.Surface((DEFAULT_CELL_SIZE, DEFAULT_CELL_SIZE))
                    surf.fill((100, 0, 0))
                    return surf
                return None

        for name in ['agent_up', 'agent_down', 'agent_left', 'agent_right', 'wumpus', 'pit', 'gold', 'floor', 'floor_gold', 'terrain', 'breeze', 'stench']:
            self.original_images[name] = load(f'{name}.png')

        breeze_img = load('breeze.png', required=False)
        if breeze_img:
            self.breeze_icon_original = breeze_img
        stench_img = load('stench.png', required=False)
        if stench_img:
            self.stench_icon_original = stench_img
        self._rescale_images()

    def _rescale_images(self):
        """Rescale all images to exact cell size for consistent display."""
        for k, surf in self.original_images.items():
            if surf:
               
                self.images[k] = pygame.transform.smoothscale(surf, (self.cell_size, self.cell_size))
        
        if hasattr(self, 'breeze_icon_original'):
            self.breeze_icon = pygame.transform.smoothscale(self.breeze_icon_original, (self.cell_size, self.cell_size))
        else:
            self.breeze_icon = self._create_breeze_icon()
        if hasattr(self, 'stench_icon_original'):
            self.stench_icon = pygame.transform.smoothscale(self.stench_icon_original, (self.cell_size, self.cell_size))
        else:
            self.stench_icon = self._create_stench_icon()

    def _create_breeze_icon(self):
        surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
    def _create_breeze_icon(self):
        surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
        cx, cy = self.cell_size // 2, self.cell_size // 2
        color = (180, 220, 255, 140)
        def arc(radius, a0, a1, y_off, thickness=2):
            pts = []
            steps = 16
            for i in range(steps + 1):
                t = a0 + (a1 - a0) * (i / steps)
                x = cx + radius * math.cos(t)
                y = cy + y_off + radius * math.sin(t)
                pts.append((x, y))
            if len(pts) > 1:
                pygame.draw.lines(surf, color, False, pts, thickness)
        arc(self.cell_size * 0.30, math.pi * 0.15, math.pi * 0.85, -8, 3)
        arc(self.cell_size * 0.22, math.pi * 0.10, math.pi * 0.90, 0, 2)
        arc(self.cell_size * 0.18, math.pi * 0.25, math.pi * 0.95, 8, 2)
        return surf

    def _create_stench_icon(self):
        surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
        import math
        color = (200, 170, 60, 170)
        for i, phase in enumerate([0, math.pi/3, 2*math.pi/3]):
            pts = []
            for y in range(self.cell_size):
                x = int((self.cell_size * 0.15) * math.sin((y / self.cell_size) * 3 * math.pi + phase)) + int(self.cell_size * 0.20) + i * 8
                pts.append((x, self.cell_size - 1 - y))
            if len(pts) > 1:
                pygame.draw.lines(surf, color, False, pts, 2)
        return surf


    def start_agent(self):
        if self.running:
            return

        self.show_all_elements = True
        self.stop_requested = False
        self.running = True

        def run():
            if not self.started:
                percept = self.agent.initialize_thinking(self.env)
                self.percept_history[self.agent.position] = percept
                self.started = True
            else:
                percept = self.last_percept or self.env.get_current_percept(self.agent.position)
            self.last_percept = percept

            while not self.agent.is_terminated_status() and not self.stop_requested:
                actions = self.agent.decide_actions(self.last_percept)
                if not actions:
                    if (self.agent.position == self.agent.start_position and 
                        (self.last_percept.stench and self.last_percept.breeze)):
                    
                        act = Action(ActionType.CLIMB, self.agent.start_position)
                        self.current_action = "CLIMB"
                        percept = self.agent.apply_action(act, self.env)
                        self.last_percept = percept
                        self.percept_history[self.agent.position] = percept

                        self.agent.is_died = True
                        self.agent.is_terminated = True
                    else:
                        self.agent.is_terminated = True
                    break

                act = actions[:1]
                act = actions[0]
                self.current_action = f"{act.action_type.name}"

            
                percept = self.agent.apply_action(act, self.env)

           
                self.last_percept = percept
                self.percept_history[self.agent.position] = percept

                
                if getattr(percept, "scream", False):
                    try:
                        updated = self.env.get_current_percept(self.agent.position)
                        self.last_percept = updated
                        self.percept_history[self.agent.position] = updated
                      
                        try:
                            self.agent.perceive(updated, self.agent.position, self.env)
                        except Exception:
                            pass
                    except Exception:
                        pass

                if hasattr(self.env, 'is_advanced') and self.env.is_advanced and self.agent.action_count % 5 == 0:
                    moved, killed = self.env.moving_wumpus()
                    if killed:
                        self.agent.is_died = True
                        break
                    try:
                        updated_percept = self.env.get_current_percept(self.agent.position)
                        self.last_percept = updated_percept
                        self.percept_history[self.agent.position] = updated_percept
                        try:
                            self.agent.perceive(updated_percept, self.agent.position, self.env)
                        except Exception:
                            pass
                    except Exception:
                        pass

                time.sleep(self.action_delay)

            if self.agent.is_winning:
                self.agent.score += 1000
            elif self.agent.is_died:
                self.agent.score -= 1000

            self.current_action = None
            self.running = False

        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()


    def stop_agent(self):
        self.stop_requested = True
        self.running = False

    def add_notification(self, message, color=(255, 255, 255)):
        """Add a notification to be displayed on screen."""
        timestamp = time.time()
        self.notifications.append((message, color, timestamp))
        if len(self.notifications) > 5:
            self.notifications.pop(0)

    def update_notifications(self):
        """Remove old notifications (older than 3 seconds)."""
        current_time = time.time()
        self.notifications = [(msg, color, ts) for msg, color, ts in self.notifications 
                             if current_time - ts < 3.0]

    def reset_game(self):
        """Reset the current game without changing the seed."""
        if self.running:
            self.stop_agent()
            time.sleep(0.1) 
        self.env = self._create_environment(self.map_size, self.current_seed, self.pit_probability, self.wumpus_number)
        self.agent = self._create_agent(self.env)
        
        self.last_percept = None
        self.started = False
        self.current_action = None
        self.percept_history = {}
        self.show_all_elements = False

    def draw(self):
        self.screen.fill(BACKGROUND_COLOR)
        self.draw_buttons()
        self.draw_grid()
        self.draw_info_panel()       
        self.draw_dropdown_menus()
        self.draw_notifications()
        self.draw_game_result_overlay()
        pygame.display.flip()

    def draw_buttons(self):
        for name, rect in self.buttons.items():
            mouse = pygame.mouse.get_pos()
            hover = rect.collidepoint(mouse)
            color = BUTTON_HOVER if hover else BUTTON_COLOR
            pygame.draw.rect(self.screen, color, rect, border_radius=6)
            
            if name == 'mode':
                label = self.game_mode  
            elif name == 'agent':
                label = self.agent_type  
            else:
                label_map = {
                    'play': 'PLAY',
                    'stop': 'STOP', 
                    'reset': 'RESET',
                    'random': 'RANDOM'
                }
                label = label_map.get(name, name.upper())
            
           
            font = self.font_medium  
            txt = font.render(label, True, BUTTON_TEXT)
            shadow = font.render(label, True, (0, 0, 0))
            tx = rect.x + (rect.width - txt.get_width()) // 2
            ty = rect.y + (rect.height - txt.get_height()) // 2
            self.screen.blit(shadow, (tx + 2, ty + 2))
            self.screen.blit(txt, (tx, ty))

    
    def draw_seed_input(self):
        """Draw the seed input field."""
      
        input_color = (80, 80, 100) if self.seed_input_active else (60, 60, 80)
        border_color = (150, 150, 200) if self.seed_input_active else (100, 100, 120)
        
        pygame.draw.rect(self.screen, input_color, self.seed_input_rect, border_radius=4)
        pygame.draw.rect(self.screen, border_color, self.seed_input_rect, 2, border_radius=4)
        
      
        display_text = self.seed_input if self.seed_input else "Enter seed..."
        text_color = TEXT_COLOR if self.seed_input else (150, 150, 150)
        txt = self.font_small.render(display_text, True, text_color)
        
       
        max_width = self.seed_input_rect.width - 10
        if txt.get_width() > max_width:
            while txt.get_width() > max_width and len(display_text) > 0:
                display_text = display_text[1:]
                txt = self.font_small.render(display_text, True, text_color)
        
        text_x = self.seed_input_rect.x + 5
        text_y = self.seed_input_rect.y + (self.seed_input_rect.height - txt.get_height()) // 2
        self.screen.blit(txt, (text_x, text_y))
        
      
        if self.seed_input_active and int(time.time() * 2) % 2: 
            cursor_x = text_x + txt.get_width() + 2
            cursor_y = self.seed_input_rect.y + 8
            pygame.draw.line(self.screen, TEXT_COLOR, 
                           (cursor_x, cursor_y), 
                           (cursor_x, cursor_y + 24), 2)
        
     
        label = self.font_small.render("Seed:", True, TEXT_COLOR)
        label_x = self.seed_input_rect.x
        label_y = self.seed_input_rect.y - 20
        self.screen.blit(label, (label_x, label_y))


    def grid_to_screen(self, x, y):

        draw_x = self.board_offset_x + y * self.cell_size
        draw_y = self.board_offset_y + (self.map_size - 1 - x) * self.cell_size
        return int(draw_x), int(draw_y)
    
    def draw_grid(self):

        for x in range(self.map_size):
            for y in range(self.map_size):
                sx, sy = self.grid_to_screen(x, y)
                

                cell_rect = pygame.Rect(sx, sy, self.cell_size, self.cell_size)
                

                self.screen.blit(self.images['terrain'], cell_rect)
                

                pygame.draw.rect(self.screen, LINE_COLOR, cell_rect, 2)
                
                cell = self.env.board[x][y]
                kb = self.agent.knowledge_base
                pos = (x, y)
                
         
                has_pit, has_wumpus, is_safe = self._kb_certain_flags(pos)
                is_visited = pos in self.agent.visited

                safe_unexplored = is_safe and not is_visited
                
                reveal = (x, y) in self.agent.visited or not self.running or self.agent.is_terminated_status() or self.show_all_elements
                if reveal:
                    if cell.has_pit:
                    
                        self.screen.blit(self.images['pit'], (sx, sy))
                    if cell.has_wumpus:
                      
                        self.screen.blit(self.images['wumpus'], (sx, sy))
                    if cell.has_gold:
                    
                        self.screen.blit(self.images['gold'], (sx, sy))
              
                if is_visited:
                    ov = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                    ov.fill((40, 150, 40, 120))  
                    self.screen.blit(ov, (sx, sy))

                elif safe_unexplored:
                    ov = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                    ov.fill((255, 255, 0, 100)) 
                    self.screen.blit(ov, (sx, sy))
                    
                if (x, y) in self.agent.visited:
                    percept = self.env.get_current_percept((x, y))
                    if percept.breeze and self.breeze_icon:
                        self.screen.blit(self.breeze_icon, (sx, sy))
                    if percept.stench and self.stench_icon:
                        self.screen.blit(self.stench_icon, (sx, sy))

        ax, ay = self.agent.position
        aimg = self.images['agent_right']
        if self.agent.direction == Direction.NORTH:
            aimg = self.images['agent_down']
        elif self.agent.direction == Direction.SOUTH:
            aimg = self.images['agent_up']
        elif self.agent.direction == Direction.WEST:
            aimg = self.images['agent_left']
        elif self.agent.direction == Direction.EAST:
            aimg = self.images['agent_right']

        sx, sy = self.grid_to_screen(ax, ay)
        self.screen.blit(aimg, (sx, sy))
        pygame.draw.rect(self.screen, HIGHLIGHT_COLOR, (sx, sy, self.cell_size, self.cell_size), 3)

    def draw_info_panel(self):
    
        map_right_edge = self.board_offset_x + (self.map_size * self.cell_size)
        panel_x = map_right_edge + 20  
        panel_rect = pygame.Rect(panel_x - 10, 0, INFO_PANEL_WIDTH, self.height)
        pygame.draw.rect(self.screen, (40, 40, 55), panel_rect)
        title = self.font_big.render('INFORMATION', True, TEXT_COLOR)
        self.screen.blit(title, (panel_x + 20, 10))
        y = 50
        def line(txt, color=TEXT_COLOR):
            nonlocal y
            surf = self.font_small.render(txt, True, color)
            shadow = self.font_small.render(txt, True, (0, 0, 0))
            self.screen.blit(shadow, (panel_x + 12, y + 2))
            self.screen.blit(surf, (panel_x + 10, y))
            y += 18

        line(f'Score: {self.agent.score}', GOLD_COLOR)
        line(f'Agent pos: {self.agent.position}')

        display_direction = self.agent.direction.name
        if display_direction == 'NORTH':
            display_direction = 'SOUTH'
        elif display_direction == 'SOUTH':
            display_direction = 'NORTH'
        line(f'Orientation: {display_direction}')
        

        if hasattr(self.agent, 'is_shoot') and self.agent.is_shoot:
            line('Has Shot: YES', (255, 150, 150))

            if hasattr(self.agent, 'shoot_direction'):
                line(f'Shot direction: {self.agent.shoot_direction}', (255, 200, 150))
        else:
            line('Has Shot: NO', (150, 255, 150))
        
        if self.last_percept:
            line('Current Percepts:', (200, 200, 255))
            line(f'  Stench: {self.last_percept.stench}')
            line(f'  Breeze: {self.last_percept.breeze}')
            line(f'  Glitter: {self.last_percept.glitter}')
            line(f'  Bump: {self.last_percept.bump}')
            line(f'  Scream: {self.last_percept.scream}')
        y += 5
        

        if self.current_action:
            action_color = (255, 100, 100) if 'SHOOT' in str(self.current_action).upper() else (255, 200, 100)
            
            line(f'Current action: {self.current_action}', action_color)
        

        if hasattr(self.agent, 'action_count'):
            line(f'Actions taken: {self.agent.action_count}', (200, 200, 255))
        
        y += 5

        line('Game Status:', (255, 255, 150))
        if self.agent.is_winning:
            line('  WIN', (0, 255, 0))
        elif self.agent.is_died:
            line('  DEAD', (255, 0, 0))
        elif self.agent.is_terminated:
            line('  TERMINATED', (255, 255, 0))
        elif self.running:
            line('  RUNNING', (0, 200, 255))
        else:
            line('  READY', (200, 200, 200))
        
        y += 5

        line('Game Mode:', (200, 255, 200))
        if self.game_mode == "Advanced":
            line('  ADVANCED', (255, 150, 0))
        else:
            line('  NORMAL', (100, 150, 255))
        y += 10
        legend_title = self.font_medium.render('Details', True, TEXT_COLOR)
        legend_shadow = self.font_medium.render('Details', True, (0, 0, 0))
        self.screen.blit(legend_shadow, (panel_x + 12, y + 2))
        self.screen.blit(legend_title, (panel_x + 10, y))
        y += 26


        def legend_row(label, draw_fn):
            nonlocal y
            icon_size = 22
            icon_rect = pygame.Rect(panel_x + 10, y, icon_size, icon_size)
            pygame.draw.rect(self.screen, (60, 60, 80), icon_rect, border_radius=4)
            draw_fn(icon_rect)
            txt = self.font_small.render(label, True, TEXT_COLOR)
            shadow = self.font_small.render(label, True, (0, 0, 0))
            ty = y + (icon_size - txt.get_height()) // 2
            self.screen.blit(shadow, (icon_rect.right + 8, ty + 2))
            self.screen.blit(txt, (icon_rect.right + 6, ty))
            y += icon_size + 6
        def draw_agent(r):
            aimg = pygame.transform.smoothscale(self.images['agent_right'], (r.width, r.height))
            self.screen.blit(aimg, r.topleft)
        def draw_visited_safe(r):
            pygame.draw.rect(self.screen, (40, 150, 40), r, border_radius=3)
        def draw_safe_unexplored(r):
            pygame.draw.rect(self.screen, (255, 255, 0), r, border_radius=3)
        def draw_pit(r):
            aimg = pygame.transform.smoothscale(self.images['pit'], (r.width, r.height))
            self.screen.blit(aimg, r.topleft)
        def draw_wumpus(r):
            aimg = pygame.transform.smoothscale(self.images['wumpus'], (r.width, r.height))
            self.screen.blit(aimg, r.topleft)
        def draw_breeze(r):
            if hasattr(self, 'breeze_icon') and self.breeze_icon:
                icon = pygame.transform.smoothscale(self.breeze_icon, (r.width, r.height))
                self.screen.blit(icon, r.topleft)
        def draw_stench(r):
            if hasattr(self, 'stench_icon') and self.stench_icon:
                icon = pygame.transform.smoothscale(self.stench_icon, (r.width, r.height))
                self.screen.blit(icon, r.topleft)
        legend_row('Agent', draw_agent)
        legend_row('Visited safe', draw_visited_safe)
        legend_row('Safe unexplored', draw_safe_unexplored)
        legend_row('Pit', draw_pit)
        legend_row('Wumpus', draw_wumpus)
        legend_row('Breeze', draw_breeze)
        legend_row('Stench', draw_stench)

    def draw_dropdown_menus(self):
        """Draw dropdown menus when they are open."""

        if self.mode_dropdown_open:
            mode_button = self.buttons['mode']
            self.mode_dropdown_rects = []
            
            for i, option in enumerate(self.mode_options):
                dropdown_rect = pygame.Rect(
                    mode_button.x, 
                    mode_button.bottom + i * 30, 
                    mode_button.width, 
                    30
                )
                self.mode_dropdown_rects.append(dropdown_rect)
                

                mouse = pygame.mouse.get_pos()
                hover = dropdown_rect.collidepoint(mouse)
                color = BUTTON_HOVER if hover else (60, 60, 80)
                
                pygame.draw.rect(self.screen, color, dropdown_rect, border_radius=4)
                pygame.draw.rect(self.screen, (100, 100, 120), dropdown_rect, 2, border_radius=4)
                

                txt = self.font_small.render(option, True, TEXT_COLOR)
                tx = dropdown_rect.x + 10
                ty = dropdown_rect.y + (dropdown_rect.height - txt.get_height()) // 2
                self.screen.blit(txt, (tx, ty))
                

                if option == self.game_mode:
                    check_x = dropdown_rect.right - 15
                    check_y = dropdown_rect.centery
                    pygame.draw.circle(self.screen, (100, 255, 100), (check_x, check_y), 4)

    def handle_click(self, pos):

        if self.mode_dropdown_open:
            mode_button = self.buttons['mode']
            for i, option in enumerate(self.mode_options):
                dropdown_rect = pygame.Rect(
                    mode_button.x, 
                    mode_button.bottom + i * 30, 
                    mode_button.width, 
                    30
                )
                if dropdown_rect.collidepoint(pos):
                    old_mode = self.game_mode
                    self.game_mode = option
                    self.mode_dropdown_open = False
                    
                    if old_mode != self.game_mode:

                        if self.running:
                            self.stop_agent()
                            time.sleep(0.1)
                        
               
                        self.env = self._create_environment(map_size=self.map_size, seed=self.current_seed, pit_probability=self.pit_probability, wumpus_number=self.wumpus_number)
                        self.agent = self._create_agent(self.env)

                        self.last_percept = None
                        self.started = False
                        self.current_action = None
                        self.percept_history = {}
                        self.show_all_elements = False
                        

                        self.add_notification(f"Switched to {self.game_mode} mode", (100, 255, 100))
                        
                    return
  
            self.mode_dropdown_open = False

        

        if self.buttons['mode'].collidepoint(pos):

            self.mode_dropdown_open = not self.mode_dropdown_open
            self.agent_dropdown_open = False  

        elif self.buttons['play'].collidepoint(pos):
            self.start_agent()
        elif self.buttons['stop'].collidepoint(pos):
            self.stop_agent()
        elif self.buttons['reset'].collidepoint(pos):
            self.reset_game()
        elif self.buttons['random'].collidepoint(pos):
            self._generate_random_seed()
        else:
     
            self.mode_dropdown_open = False

    def handle_key_input(self, event):
        """Handle keyboard input for seed field and overlay dismissal."""
 
        if self.result_overlay_shown:
            self.result_overlay_shown = False
        
            self._reset_world()
            return
            
      
        if not self.seed_input_active:
            return
        
        if event.key == pygame.K_RETURN:
            self._reset_world_with_seed()
            self.seed_input_active = False
        elif event.key == pygame.K_ESCAPE:
            self.seed_input_active = False
        elif event.key == pygame.K_BACKSPACE:
            self.seed_input = self.seed_input[:-1]
        elif event.unicode.isdigit() and len(self.seed_input) < 15:  
            self.seed_input += event.unicode

    def draw_notifications(self):
        """Draw notifications on top of the screen."""
        if not self.notifications:
            return
            
        current_time = time.time()
        
        y_offset = 10
        for i, (message, color, timestamp) in enumerate(self.notifications):
       
            age = current_time - timestamp
            alpha = max(0, 255 * (1 - age / 3.0))  
            
            if alpha > 0:
             
                text_surface = self.font_medium.render(message, True, color)
                text_rect = text_surface.get_rect()
                text_rect.x = 10
                text_rect.y = y_offset
                
              
                bg_rect = pygame.Rect(text_rect.x - 5, text_rect.y - 2, 
                                    text_rect.width + 10, text_rect.height + 4)
                pygame.draw.rect(self.screen, (0, 0, 0, 128), bg_rect)
                
   
                self.screen.blit(text_surface, text_rect)

                y_offset += text_rect.height + 5
    
    def draw_game_result_overlay(self):
        if not self.agent:
            return

        if self.agent.is_winning:
            self.result_overlay_shown = True
            self._draw_result_overlay("VICTORY!", "Congratulations! You won!", 
                                    (0, 255, 0), (50, 200, 50))
        elif self.agent.is_died or self.agent.is_terminated:
 
            self.result_overlay_shown = True
            self._draw_result_overlay("GAME OVER!", "You have been defeated!", 
                                    (255, 50, 50), (200, 50, 50))
        else:
            self.result_overlay_shown = False
    
    def _draw_result_overlay(self, title, subtitle, title_color, subtitle_color):
        """Draw a semi-transparent overlay with game result message."""
     
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
       
        center_x = self.width // 2
        center_y = self.height // 2
        

        title_font = pygame.font.SysFont(FONT_NAME, 48, bold=True)
        title_surface = title_font.render(title, True, title_color)
        title_rect = title_surface.get_rect(center=(center_x, center_y - 50))
        
  
        title_shadow = title_font.render(title, True, (0, 0, 0))
        shadow_rect = title_shadow.get_rect(center=(center_x + 3, center_y - 47))
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title_surface, title_rect)
        

        subtitle_font = pygame.font.SysFont(FONT_NAME, 24, bold=True)
        subtitle_surface = subtitle_font.render(subtitle, True, subtitle_color)
        subtitle_rect = subtitle_surface.get_rect(center=(center_x, center_y + 10))
        

        subtitle_shadow = subtitle_font.render(subtitle, True, (0, 0, 0))
        subtitle_shadow_rect = subtitle_shadow.get_rect(center=(center_x + 2, center_y + 12))
        self.screen.blit(subtitle_shadow, subtitle_shadow_rect)
        self.screen.blit(subtitle_surface, subtitle_rect)
        

        if hasattr(self.agent, 'score'):
            score_text = f"Final Score: {self.agent.score}"
            score_font = pygame.font.SysFont(FONT_NAME, 20, bold=True)
            score_surface = score_font.render(score_text, True, (255, 255, 255))
            score_rect = score_surface.get_rect(center=(center_x, center_y + 50))
            

            score_shadow = score_font.render(score_text, True, (0, 0, 0))
            score_shadow_rect = score_shadow.get_rect(center=(center_x + 2, center_y + 52))
            self.screen.blit(score_shadow, score_shadow_rect)
            self.screen.blit(score_surface, score_rect)

        if hasattr(self.agent, 'action_count'):
            actions_text = f"Actions Taken: {self.agent.action_count}"
            actions_surface = score_font.render(actions_text, True, (200, 200, 255))
            actions_rect = actions_surface.get_rect(center=(center_x, center_y + 80))

            actions_shadow = score_font.render(actions_text, True, (0, 0, 0))
            actions_shadow_rect = actions_shadow.get_rect(center=(center_x + 2, center_y + 82))
            self.screen.blit(actions_shadow, actions_shadow_rect)
            self.screen.blit(actions_surface, actions_rect)
        
        restart_text = "Press any key to continue"
        restart_font = pygame.font.SysFont(FONT_NAME, 18)
        restart_surface = restart_font.render(restart_text, True, (180, 180, 180))
        restart_rect = restart_surface.get_rect(center=(center_x, center_y + 120))
        

        restart_shadow = restart_font.render(restart_text, True, (0, 0, 0))
        restart_shadow_rect = restart_shadow.get_rect(center=(center_x + 1, center_y + 121))
        self.screen.blit(restart_shadow, restart_shadow_rect)
        self.screen.blit(restart_surface, restart_rect)

    def main_loop(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = max(event.w, 600), max(event.h, 400)
                    self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    self._calculate_board_properties()
                    self._calculate_control_positions()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    self.handle_key_input(event)
            self.draw()
            self.clock.tick(30)

if __name__ == '__main__':
    gui = GameGUI(map_size=8)
    gui.main_loop()
