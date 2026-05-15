"""
Graphical User Interface for the Rush Hour puzzle game.
Built using Pygame library for interactive gameplay and solution visualization.
"""

import pygame
from typing import List, Tuple, Optional
from models import Board, Vehicle, Orientation
from solvers import Solver, BFSSolver, DFSSolver, UCSSolver, AStarSolver, SearchStats
import os
from map_loader import MapLoader
from functools import partial
import time
import asyncio
import math
import tracemalloc


class Button:
    """
    Represents a clickable button in the GUI.
    
    Attributes:
        name: Unique identifier for the button
        text: Display text on the button
        rect: Pygame Rect defining button position and size
        color: Background color of the button
        hover_color: Color when mouse hovers over the button
        active_color: Color when button is active/selected
        callback: Function to call when button is clicked
        is_active: Whether the button is in active state
        enabled: Whether the button can be clicked
    """
    
    
    def __init__(self, name: str, text: str, rect: pygame.Rect, 
                 color: Tuple[int, int, int], hover_color: Tuple[int, int, int],
                 callback: Optional[callable] = None, active_color: Optional[Tuple[int, int, int]] = None):
        self.name = name
        self.text = text
        self.rect = rect
        self.color = color
        self.hover_color = hover_color
        self.active_color = active_color or (150, 200, 255)
        self.callback = callback
        self.is_active = False
        self.enabled = True
        self.is_hovered = False
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Handle pygame events for this button.
        
        Args:
            event: Pygame event to process
            
        Returns:
            True if button was clicked, False otherwise
        """
        if not self.enabled:
            return False
        if self.enabled == False:
            self.is_hovered = False
            return False
            
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        return False
    
    def get_current_color(self) -> Tuple[int, int, int]:
        """
        Get the current color based on button state.
        
        Returns:
            RGB color tuple
        """
        if not self.enabled:
            return (150, 150, 150)
        elif self.is_active:
            return self.active_color
        elif self.is_hovered:
            return self.hover_color
        else:
            return self.color
    
    def set_active(self, active: bool) -> None:
        """Set button active state."""
        self.is_active = active
    
    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the button."""
        self.enabled = enabled
        if not enabled:
            self.is_hovered = False

class RushHourGUI:
    """
    Main GUI class for the Rush Hour puzzle game.
    
    Features:
    - Interactive board display with drag-and-drop vehicle movement
    - Algorithm selection buttons
    - Solution playback with controls
    - Performance statistics display
    - Map cycling functionality
    """
    
    def __init__(self, width: int = 1200, height: int = 950):
        """
        Initialize the GUI window and game components.
        
        Args:
            width: Window width in pixels
            height: Window height in pixels
        """
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Rush Hour Puzzle Solver")
        self.clock = pygame.time.Clock()
        self.play_timer = 0
        self.width = width
        self.height = height
        
        self.control_tab_margin = 20
        self.control_tab_width = 450
        self.control_tab_height = height - 2 * self.control_tab_margin
        self.control_tab_x = width - self.control_tab_width - self.control_tab_margin
        self.control_tab_y = self.control_tab_margin
        self.control_tab_border_radius = 10
        self.control_tab_padding = 20
        
        self._calculate_board_properties()
        
        self.cell_padding = 1
        self.vehicle_border_radius = 5
        self.cell_border_thickness = 2
        
        self.colors = {
            'background': (240, 240, 240),
            'grid': (0, 0, 0),
            'goal_vehicle': (255, 100, 100),
            'vehicle': (100, 150, 255),
            'text': (0, 0, 0),
            'button': (200, 200, 200),
            'button_hover': (170, 170, 170),
            'exit': (100, 255, 100),
            'control_tab': (220, 220, 220),
            'control_tab_border': (150, 150, 150)
        }
        
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 48)
        
        self.board = None
        self.solution = None
        self.current_step = 0
        self.playing = False
        self.solver = None
        self.selected_algorithm = None
        self.map_files = []
        self.current_map_index = 0
        self.delay = 500
        self.solving = False
        self.loading_angle = 0
        self.spinner_ticks = 0
        self.warning_message = None
        self.warning_timer = 0
        self.solve_task = None
        
        self.CONTROL_CALLBACKS = {
            'reset': self.reset_board,
            'next_map': self.load_next_map,
            'previous_map': self.load_previous_map,
            'bfs': lambda: self.select_algorithm('bfs'),
            'dfs': lambda: self.select_algorithm('dfs'),
            'ucs': lambda: self.select_algorithm('ucs'),
            'astar': lambda: self.select_algorithm('astar'),
            'solve': self.handle_solve_click,
            'play_pause': self.toggle_play_pause,
            'step_backward': lambda: self.step_solution(-1),
            'step_forward': lambda: self.step_solution(1)
        }
        
        self._update_button_positions()
        
        self.load_maps()
        if self.map_files:
            self.load_map(self.current_map_index)
        
        self.vehicle_images = self.load_vehicle_images()
    
    def _calculate_board_properties(self) -> None:
        """
        Calculate responsive board size and position to center it on screen.
        Board is positioned to align with control tab and centered in available space.
        """
        available_width = self.control_tab_x - self.control_tab_margin
        available_height = self.height
        
        board_size = 6
        max_board_width = available_width - 100
        max_board_height = available_height - 300
        
        cell_size_from_width = max_board_width // board_size
        cell_size_from_height = max_board_height // board_size
        self.cell_size = min(cell_size_from_width, cell_size_from_height, 150)
        
        board_pixel_size = self.cell_size * board_size
        
        self.board_offset_x = (available_width - board_pixel_size) // 2
        self.board_offset_y = (self.height - board_pixel_size - 75) // 2
    
    def _update_button_positions(self) -> None:
        """
        Update button positions relative to the control tab.
        This ensures buttons move with the control tab.
        """
        button_x = self.control_tab_x + self.control_tab_padding
        button_width = self.control_tab_width - 2 * self.control_tab_padding
        button_height = 75
        button_spacing = 20
        
        y_offset = self.control_tab_y + 70
        
        self.algorithm_buttons = {
            'bfs': Button('bfs', 'BFS', pygame.Rect(button_x, y_offset + 2 * (button_height + button_spacing) + 50, button_width // 2 - 5, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['bfs']),
            'dfs': Button('dfs', 'DFS', pygame.Rect(button_x + button_width // 2 + 5, y_offset + 2 * (button_height + button_spacing) + 50, button_width // 2 - 5, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['dfs']),
            'ucs': Button('ucs', 'UCS', pygame.Rect(button_x, y_offset + 3 * (button_height + button_spacing) + 50, button_width // 2 - 5, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['ucs']),
            'astar': Button('astar', 'A*', pygame.Rect(button_x + button_width // 2 + 5, y_offset + 3 * (button_height + button_spacing) + 50, button_width // 2 - 5, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['astar']),
        }
        
       
        self.buttons = [
            # Control buttons
            Button('reset', 'Reset', pygame.Rect(button_x, y_offset, button_width, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['reset']),
            
            # Map navigation
            Button('previous_map', 'Previous Map', pygame.Rect(button_x, y_offset + button_height + button_spacing, button_width // 2 - 5, button_height),
                    self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['previous_map']),
            Button('next_map', 'Next Map', pygame.Rect(button_x + button_width // 2 + 5, y_offset + button_height + button_spacing, button_width // 2 - 5, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['next_map']),
            
            self.algorithm_buttons['bfs'],
            self.algorithm_buttons['dfs'],
            self.algorithm_buttons['ucs'],
            self.algorithm_buttons['astar'],
            
            Button('solve', 'Solve', pygame.Rect(button_x, y_offset + 4 * (button_height + button_spacing) + 50, button_width, button_height), 
                   self.colors['button'], self.colors['button_hover'], self.CONTROL_CALLBACKS['solve']),
        ]
    
    def load_maps(self) -> None:
        """
        Load available map files from the 'maps' directory.
        Populates self.map_files with paths to JSON map files.
        """
        map_dir = os.path.join(os.path.dirname(__file__), 'Map')
        if os.path.exists(map_dir):
            self.map_files = self.map_files = sorted(
            [f for f in os.listdir(map_dir) if f.endswith('.json')], 
            key=lambda name: int(''.join(filter(str.isdigit, name)))
        )
        
    def load_map(self, index: int) -> None:
        """
        Load a board configuration from a JSON file.`
        
        Args:
            filename: Name of the map file to load
        """
        map_path = os.path.join(os.path.dirname(__file__), 'Map', self.map_files[index])
        self.board = MapLoader.load_from_file(map_path)
        self.current_map_index = index
        self.solution = None
        self.current_step = 0
        self.playing = False
        
    async def run_async(self) -> None:
        """
        Async main game loop handling events, updates, and rendering.
        """
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.render()
            pygame.display.flip()
            self.clock.tick(60)
            await asyncio.sleep(0)  # Yield control to allow other async tasks
        
        pygame.quit()
    
    def run(self) -> None:
        """
        Main entry point that runs the async game loop.
        """
        asyncio.run(self.run_async())
    
    def handle_events(self) -> bool:
        """
        Process user input events (mouse clicks, keyboard presses).
        
        Returns:
            False if user wants to quit, True otherwise
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse_click(event.pos)
            if event.type == pygame.KEYDOWN:
                self.handle_keyboard(event)
            
        
        return True
    
    def handle_mouse_click(self, pos: Tuple[int, int]) -> None:
        """
        Handle mouse click events on buttons and board.
        
        Args:
            pos: (x, y) position of mouse click
        """
        
        for button in self.buttons:
            if button.rect.collidepoint(pos):
                button.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'pos': pos}))
                
        if self.solution and hasattr(self, 'playback_buttons'):
            if self.playback_buttons['step_back'].collidepoint(pos):
                self.step_solution(-1)
            elif self.playback_buttons['play_pause'].collidepoint(pos):
                self.toggle_play_pause()
            elif self.playback_buttons['step_forward'].collidepoint(pos):
                self.step_solution(1)
    
    def handle_keyboard(self, event: pygame.event.Event) -> None:
        """
        Handle keyboard events for solution playback control.
        
        Args:
            event: Pygame keyboard event
        """
        if self.solution and not self.solving:
            if event.key == pygame.K_SPACE:
                self.toggle_play_pause()
            elif event.key == pygame.K_LEFT:
                self.step_solution(-1)
            elif event.key == pygame.K_RIGHT:
                self.step_solution(1)
            elif event.key == pygame.K_r:
                self.current_step = 0
                self.board = self.solution[0].board
                self.playing = False
        
        

            
    
    def update(self) -> None:
        """
        Update game state including animation and solution playback.
        Called once per frame.
        """
        if self.solving:
            self.loading_angle = (self.loading_angle + 1) % 12
        if self.playing and self.solution and self.current_step < len(self.solution) - 1:
            self.play_timer += self.clock.get_time()
            if self.play_timer >= 500:
                self.play_timer = 0
                self.current_step += 1
                self.board = self.solution[self.current_step].board
                if self.current_step >= len(self.solution) - 1:
                    self.playing = False
        
        if self.warning_message and self.warning_timer > 0:
            self.warning_timer -= self.clock.get_time()
            if self.warning_timer <= 0:
                self.warning_message = None
    
    def load_vehicle_images(self):
        """
        Load all vehicle images from the assets folder into a dictionary.
        """
        image_dir = os.path.join(os.path.dirname(__file__), "assets")
        images = {}

        for i in range(11):
            path = os.path.join(image_dir, f"car{i}.png")
            if os.path.exists(path):
                images[f"car{i}"] = pygame.image.load(path).convert_alpha()

        for i in range(2):
            path = os.path.join(image_dir, f"bus{i}.png")
            if os.path.exists(path):
                images[f"bus{i}"] = pygame.image.load(path).convert_alpha()

        for i in range(3):
            path = os.path.join(image_dir, f"truck{i}.png")
            if os.path.exists(path):
                images[f"truck{i}"] = pygame.image.load(path).convert_alpha()

        return images


    def render(self) -> None:
        """
        Draw all game elements to the screen.
        Includes board, vehicles, buttons, and statistics.
        """
        self.screen.fill(self.colors['background'])
        self.draw_title()
        self.draw_board()
        self.draw_current_map()
        self.draw_vehicles()
        self.draw_control_tab()
        self.draw_buttons()
        self.draw_stats()
        self.draw_solution_controls()
        if self.solving:
            self.draw_loading_screen()
        self.draw_warning_message()
        
        pygame.display.flip()
    
    def draw_loading_screen(self):
        """
        Draws a loading screen with spinner.
        """
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        center_x = self.width // 2
        center_y = self.height // 2
        
        bg_width = 300
        bg_height = 200
        bg_rect = pygame.Rect(center_x - bg_width // 2, center_y - bg_height // 2, bg_width, bg_height)
        pygame.draw.rect(self.screen, (245, 245, 245), bg_rect, border_radius=15)
        pygame.draw.rect(self.screen, (200, 200, 200), bg_rect, 2, border_radius=15)
        
        radius = 40
        dot_radius = 6
        num_dots = 12
        spinner_y = center_y - 20

        for i in range(num_dots):
            angle = (2 * math.pi / num_dots) * i
            dot_x = int(center_x + radius * math.cos(angle))
            dot_y = int(spinner_y + radius * math.sin(angle))

            color = (100, 150, 255) if i == self.loading_angle % num_dots else (200, 200, 200)
            pygame.draw.circle(self.screen, color, (dot_x, dot_y), dot_radius)
        
        title_font = pygame.font.Font(None, 36)
        title_text = title_font.render("Solving...", True, (50, 50, 50))
        title_rect = title_text.get_rect(center=(center_x, center_y + 40))
        self.screen.blit(title_text, title_rect)

        
    def draw_title(self) -> None:
        """
        Draw the game title at the top of the window.
        """
        title_text = self.title_font.render("Rush Hour Solver", True, self.colors['text'])
        text_width = title_text.get_width()
        available_width = self.control_tab_x - self.control_tab_margin
        x = (available_width - text_width) // 2
        y = 10
        self.screen.blit(title_text, (x, y))
    
    def draw_board(self) -> None:
        """
        Draw the game board with background image, grid lines, and exit position.
        """
        bg_img = pygame.image.load(os.path.join("assets", "bg.jpg")).convert()
        bg_img = pygame.transform.scale(bg_img, (self.cell_size * self.board.size, self.cell_size * self.board.size))
        self.screen.blit(bg_img, (self.board_offset_x, self.board_offset_y))

        for i in range(self.board.size + 1):
            pygame.draw.line(self.screen, self.colors['grid'],
                           (self.board_offset_x + i * self.cell_size, self.board_offset_y),
                           (self.board_offset_x + i * self.cell_size, 
                            self.board_offset_y + self.board.size * self.cell_size), self.cell_border_thickness)
            pygame.draw.line(self.screen, self.colors['grid'],
                           (self.board_offset_x, self.board_offset_y + i * self.cell_size),
                           (self.board_offset_x + self.board.size * self.cell_size, 
                            self.board_offset_y + i * self.cell_size), self.cell_border_thickness)
        
        exit_rect = pygame.Rect(
            self.board_offset_x + self.board.exit_position[0] * self.cell_size,
            self.board_offset_y + self.board.exit_position[1] * self.cell_size,
            self.cell_size, self.cell_size
        )
        pygame.draw.rect(self.screen, self.colors['exit'], exit_rect, 3)
    
    def draw_vehicles(self) -> None:
        """
        Draw all vehicles on the board using their sprite images.
        """
        for id, vehicle in self.board.vehicles.items():
            color = self.colors['goal_vehicle'] if vehicle.is_goal else self.colors['vehicle']
            self.draw_vehicle(vehicle, color)
    
    def draw_vehicle(self, vehicle: Vehicle, color: Tuple[int, int, int]) -> None:
        """
        Draw a single vehicle on the board using its sprite image.
        
        Args:
            vehicle: The vehicle to draw
            color: RGB color tuple (unused - kept for interface compatibility)
        """
        x = self.board_offset_x + vehicle.x * self.cell_size + self.cell_border_thickness + self.cell_padding
        y = self.board_offset_y + vehicle.y * self.cell_size + self.cell_border_thickness + self.cell_padding

        image_path = os.path.join(os.path.dirname(__file__), "assets")

        if vehicle.id == 'A':
            image_file = "car0.png"
            highlight_img = pygame.image.load(os.path.join(image_path, "highlight.png")).convert_alpha()
            highlight_img = pygame.transform.smoothscale(highlight_img, (vehicle.length * self.cell_size - self.cell_padding * 2, self.cell_size - self.cell_padding * 2))
            self.screen.blit(highlight_img, (x, y))
        else:
            if vehicle.length == 2:
                image_file = f"car{ord(vehicle.id) % 10 + 1}.png"
            else:
                image_file = f"truck{ord(vehicle.id) % 3}.png"

        image = pygame.image.load(os.path.join(image_path, image_file)).convert_alpha()

        if vehicle.orientation == Orientation.HORIZONTAL:
            image = pygame.transform.rotate(image, -90)
            image = pygame.transform.smoothscale(image, (
                vehicle.length * self.cell_size - self.cell_padding * 2,
                self.cell_size - self.cell_padding * 2
            ))
        else:
            image = pygame.transform.smoothscale(image, (
                self.cell_size - self.cell_padding * 2,
                vehicle.length * self.cell_size - self.cell_padding * 2
            ))

        self.screen.blit(image, (x, y))

        label_text = self.font.render(vehicle.id, True, self.colors['text'])
        if vehicle.orientation == Orientation.HORIZONTAL:
            center_x = x + (vehicle.length * self.cell_size) // 2
            center_y = y + self.cell_size // 2
        else:
            center_x = x + self.cell_size // 2
            center_y = y + (vehicle.length * self.cell_size) // 2
        text_rect = label_text.get_rect(center=(center_x, center_y))
        self.screen.blit(label_text, text_rect)

    def draw_control_tab(self) -> None:
        """
        Draw the control tab panel on the right side of the screen.
        This contains all the control buttons.
        """
        shadow_offset = 4
        shadow_surface = pygame.Surface((self.control_tab_width, self.control_tab_height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 30), shadow_surface.get_rect(), border_radius=12)
        self.screen.blit(shadow_surface, (self.control_tab_x + shadow_offset, self.control_tab_y + shadow_offset))
        
        control_rect = pygame.Rect(self.control_tab_x, self.control_tab_y, 
                                  self.control_tab_width, self.control_tab_height)
        pygame.draw.rect(self.screen, (245, 245, 245), control_rect, border_radius=12)
        pygame.draw.rect(self.screen, (200, 200, 200), control_rect, 2, border_radius=12)
        
        header_height = 40
        header_margin = 15
        
        control_header_y = self.control_tab_y + header_margin
        control_header_rect = pygame.Rect(self.control_tab_x + header_margin, control_header_y, 
                                         self.control_tab_width - 2 * header_margin, header_height)
        pygame.draw.rect(self.screen, (100, 150, 255), control_header_rect, border_radius=8)
        
        control_label = self.font.render("Controls", True, (255, 255, 255))
        control_label_rect = control_label.get_rect(center=control_header_rect.center)
        self.screen.blit(control_label, control_label_rect)
        
        algo_header_y = control_header_y + 240
        algo_header_rect = pygame.Rect(self.control_tab_x + header_margin, algo_header_y,
                                       self.control_tab_width - 2 * header_margin, header_height)
        pygame.draw.rect(self.screen, (100, 150, 255), algo_header_rect, border_radius=8)
        
        algo_label = self.font.render("Algorithms", True, (255, 255, 255))
        algo_label_rect = algo_label.get_rect(center=algo_header_rect.center)
        self.screen.blit(algo_label, algo_label_rect)
    
    def draw_buttons(self) -> None:
        """
        Draw all UI buttons for algorithm selection and controls.
        Highlights the currently selected algorithm.
        """
        for button in self.buttons:
            if self.solving == True:
                if button.name != 'reset':
                    button.set_enabled(False)
                else:
                    button.set_enabled(True)
            else:
                button.set_enabled(True)
            self.draw_button(button)
    
    def draw_button(self, button: Button) -> None:
        """
        Draw a single button with text.
        
        Args:
            button: Button instance containing properties
        """
        button.is_hovered = button.rect.collidepoint(pygame.mouse.get_pos())
        
        shadow_offset = 3
        shadow_surface = pygame.Surface((button.rect.width, button.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 30), shadow_surface.get_rect(), border_radius=8)
        self.screen.blit(shadow_surface, (button.rect.x + shadow_offset, button.rect.y + shadow_offset))
        
        if not button.enabled:
            bg_color = (220, 220, 220)
            border_color = (200, 200, 200)
        elif button.is_active:
            bg_color = (100, 150, 255)
            border_color = (80, 130, 235)
        elif button.is_hovered:
            bg_color = (245, 245, 245)
            border_color = (180, 180, 180)
        else:
            bg_color = (255, 255, 255)
            border_color = (200, 200, 200)
        
        pygame.draw.rect(self.screen, bg_color, button.rect, border_radius=8)
        pygame.draw.rect(self.screen, border_color, button.rect, 2, border_radius=8)
        
        text_color = (255, 255, 255) if button.is_active else ((100, 100, 100) if not button.enabled else self.colors['text'])
        text = self.font.render(button.text, True, text_color)
        text_rect = text.get_rect(center=button.rect.center)
        self.screen.blit(text, text_rect)
    
    def draw_stats(self) -> None:
        """
        Display search algorithm performance statistics.
        Shows nodes expanded, time taken, solution length, and algorithm name.
        """
        if not self.solver or not self.solver.stats:
            return

        stats = self.solver.stats

        stats_padding = 15
        stats_margin = 20
        stats_x = self.control_tab_x + stats_margin
        stats_width = self.control_tab_width - 2 * stats_margin
        stats_height = 290
        max_y = self.height - stats_height - stats_margin - 10
        desired_y = self.control_tab_y + self.control_tab_height - stats_height - stats_margin
        stats_y = min(desired_y, max_y)

        shadow_offset = 4
        shadow_rect = pygame.Rect(stats_x + shadow_offset, stats_y + shadow_offset, stats_width, stats_height)
        shadow_surface = pygame.Surface((stats_width, stats_height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 50), shadow_surface.get_rect(), border_radius=8)
        self.screen.blit(shadow_surface, (stats_x + shadow_offset, stats_y + shadow_offset))
        
        stats_rect = pygame.Rect(stats_x, stats_y, stats_width, stats_height)
        pygame.draw.rect(self.screen, (245, 245, 245), stats_rect, border_radius=8)
        pygame.draw.rect(self.screen, (200, 200, 200), stats_rect, 2, border_radius=8)

        title_bg_height = 40
        title_rect = pygame.Rect(stats_x, stats_y, stats_width, title_bg_height)
        pygame.draw.rect(self.screen, (100, 150, 255), title_rect, border_top_left_radius=8, border_top_right_radius=8)
        
        title_font = pygame.font.Font(None, 36)
        title_surface = title_font.render("Statistics", True, (255, 255, 255))
        title_text_rect = title_surface.get_rect(center=(stats_x + stats_width // 2, stats_y + title_bg_height // 2))
        self.screen.blit(title_surface, title_text_rect)

        content_y = stats_y + title_bg_height + stats_padding
        
        memory_mb = stats.memory_usage / (1024 * 1024) if stats.memory_usage > 0 else 0
        stat_items = [
            ("Algorithm", self.selected_algorithm, (100, 150, 255)),
            ("Nodes", f"{stats.expanded_nodes:,}", (255, 140, 0)),
            ("Time", f"{stats.search_time:.3f}s", (50, 200, 50)),
            ("Memory", f"{memory_mb:.1f} MB" if memory_mb > 0 else "N/A", (150, 100, 200)),
            ("Solution Found", "Yes" if self.solution else "No", (255, 100, 100)),
        ]

        item_height = 35
        item_spacing = 10
        
        for i, (label, value, color) in enumerate(stat_items):
            item_y = content_y + i * (item_height + item_spacing)
            
            item_rect = pygame.Rect(stats_x + stats_padding, item_y, stats_width - 2 * stats_padding, item_height)
            pygame.draw.rect(self.screen, (255, 255, 255), item_rect, border_radius=5)
            
            accent_rect = pygame.Rect(item_rect.x, item_rect.y, 4, item_height)
            pygame.draw.rect(self.screen, color, accent_rect, border_top_left_radius=5, border_bottom_left_radius=5)
            
            icon_radius = 12
            icon_center = (item_rect.x + 25, item_rect.centery)
            pygame.draw.circle(self.screen, color, icon_center, icon_radius)
            pygame.draw.circle(self.screen, (255, 255, 255), icon_center, icon_radius - 3)
            
            label_font = pygame.font.Font(None, 28)
            label_surface = label_font.render(label, True, (80, 80, 80))
            self.screen.blit(label_surface, (item_rect.x + 45, item_rect.centery - label_surface.get_height() // 2))
            
            value_font = pygame.font.Font(None, 32)
            value_surface = value_font.render(value, True, color)
            value_rect = value_surface.get_rect(right=item_rect.right - 10, centery=item_rect.centery)
            self.screen.blit(value_surface, value_rect)
            
    
    def draw_solution_controls(self) -> None:
        """
        Draw playback controls for solution animation.
        Includes play/pause button and progress indicator.
        """
        if not self.solution:
            return

        board_bottom = self.board_offset_y + self.board.size * self.cell_size
        controls_y = board_bottom + 40
        
        button_size = 40
        button_spacing = 10
        buttons_y = controls_y
        
        bar_width = self.board.size * self.cell_size
        total_buttons_width = 3 * button_size + 2 * button_spacing
        buttons_start_x = self.board_offset_x + (bar_width - total_buttons_width) // 2
        
        bar_height = 20
        bar_x = self.board_offset_x
        bar_y = buttons_y + button_size + 20
        
        def draw_control_button(rect, is_hovered=False):
            shadow_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surface, (0, 0, 0, 30), shadow_surface.get_rect(), border_radius=8)
            self.screen.blit(shadow_surface, (rect.x + 2, rect.y + 2))
            
            bg_color = (245, 245, 245) if is_hovered else (255, 255, 255)
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=8)
            pygame.draw.rect(self.screen, (200, 200, 200), rect, 2, border_radius=8)
        
        step_back_rect = pygame.Rect(buttons_start_x, buttons_y, button_size, button_size)
        is_back_hovered = step_back_rect.collidepoint(pygame.mouse.get_pos())
        draw_control_button(step_back_rect, is_back_hovered)
        arrow_points = [
            (step_back_rect.centerx + 8, step_back_rect.centery - 8),
            (step_back_rect.centerx - 8, step_back_rect.centery),
            (step_back_rect.centerx + 8, step_back_rect.centery + 8)
        ]
        pygame.draw.polygon(self.screen, (100, 150, 255), arrow_points)
        
        play_pause_rect = pygame.Rect(buttons_start_x + button_size + button_spacing, buttons_y, button_size, button_size)
        is_play_hovered = play_pause_rect.collidepoint(pygame.mouse.get_pos())
        draw_control_button(play_pause_rect, is_play_hovered)
        
        if self.playing:
            bar_width_pp = 4
            bar_height_pp = 16
            bar_spacing_pp = 6
            pygame.draw.rect(self.screen, (100, 150, 255), 
                           (play_pause_rect.centerx - bar_spacing_pp//2 - bar_width_pp, 
                            play_pause_rect.centery - bar_height_pp//2, 
                            bar_width_pp, bar_height_pp))
            pygame.draw.rect(self.screen, (100, 150, 255), 
                           (play_pause_rect.centerx + bar_spacing_pp//2, 
                            play_pause_rect.centery - bar_height_pp//2, 
                            bar_width_pp, bar_height_pp))
        else:
            triangle_points = [
                (play_pause_rect.centerx - 6, play_pause_rect.centery - 10),
                (play_pause_rect.centerx - 6, play_pause_rect.centery + 10),
                (play_pause_rect.centerx + 10, play_pause_rect.centery)
            ]
            pygame.draw.polygon(self.screen, (100, 150, 255), triangle_points)
        
        step_forward_rect = pygame.Rect(buttons_start_x + 2 * (button_size + button_spacing), buttons_y, button_size, button_size)
        is_forward_hovered = step_forward_rect.collidepoint(pygame.mouse.get_pos())
        draw_control_button(step_forward_rect, is_forward_hovered)
        arrow_points = [
            (step_forward_rect.centerx - 8, step_forward_rect.centery - 8),
            (step_forward_rect.centerx + 8, step_forward_rect.centery),
            (step_forward_rect.centerx - 8, step_forward_rect.centery + 8)
        ]
        pygame.draw.polygon(self.screen, (100, 150, 255), arrow_points)
        
        self.playback_buttons = {
            'step_back': step_back_rect,
            'play_pause': play_pause_rect,
            'step_forward': step_forward_rect
        }

        progress_container = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
        shadow_surface = pygame.Surface((bar_width, bar_height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 20), shadow_surface.get_rect(), border_radius=10)
        self.screen.blit(shadow_surface, (bar_x + 2, bar_y + 2))
        
        pygame.draw.rect(self.screen, (255, 255, 255), progress_container, border_radius=10)
        pygame.draw.rect(self.screen, (200, 200, 200), progress_container, 2, border_radius=10)

        progress_ratio = self.current_step / (len(self.solution) - 1) if len(self.solution) > 1 else 0
        if progress_ratio > 0:
            filled_width = max(20, int(progress_ratio * (bar_width - 4)))
            filled_rect = pygame.Rect(bar_x + 2, bar_y + 2, filled_width, bar_height - 4)
            pygame.draw.rect(self.screen, (100, 150, 255), filled_rect, border_radius=8)

        step_text = self.font.render(f"Step {self.current_step}/{len(self.solution) - 1}", True, self.colors['text'])
        text_rect = step_text.get_rect(centerx=self.board_offset_x + bar_width // 2, y=bar_y + bar_height + 10)
        self.screen.blit(step_text, text_rect)
        
        if self.current_step > 0 and self.solution[self.current_step].action:
            vehicle_id, direction = self.solution[self.current_step].action
            vehicle = self.board.vehicles[vehicle_id]
            
            if self.selected_algorithm in ['BFS', 'DFS']:
                step_cost = 1
                total_cost = self.current_step
                cost_info = "Cost: 1 per move"
            elif self.selected_algorithm in ['UCS', 'A*']:
                step_cost = vehicle.length
                total_cost = self.solution[self.current_step].cost if hasattr(self.solution[self.current_step], 'cost') else 0
                cost_info = f"Move cost: {step_cost} (vehicle length)"
            else:
                step_cost = 1
                total_cost = self.current_step
                cost_info = ""
            
            cost_font = pygame.font.Font(None, 28)
            total_cost_text = cost_font.render(f"Total path cost: {total_cost}", True, (100, 150, 255))
            total_cost_rect = total_cost_text.get_rect(centerx=self.board_offset_x + bar_width // 2, y=bar_y + bar_height + 65)
            self.screen.blit(total_cost_text, total_cost_rect)
            
            if cost_info:
                info_text = cost_font.render(cost_info, True, (120, 120, 120))
                info_rect = info_text.get_rect(centerx=self.board_offset_x + bar_width // 2, y=bar_y + bar_height + 90)
                self.screen.blit(info_text, info_rect)
        
        hint_font = pygame.font.Font(None, 24)
        hint_text = hint_font.render("Use ← → Space R keys", True, (100, 100, 100))
        hint_rect = hint_text.get_rect(centerx=self.board_offset_x + bar_width // 2, y=bar_y + bar_height + 40)
        self.screen.blit(hint_text, hint_rect)

        
    def draw_current_map(self):
        if self.map_files and self.board:
            map_name = self.map_files[self.current_map_index]
            difficulty = getattr(self.board, "difficulty", "Unknown")

            map_text = self.font.render(f"Map: {map_name}", True, self.colors['text'])
            diff_text = self.font.render(f"Difficulty: {difficulty}", True, self.colors['text'])

            y = self.board_offset_y - 40
            self.screen.blit(map_text, (self.board_offset_x, y))

            right_x = self.board_offset_x + self.cell_size * self.board.size - diff_text.get_width()
            self.screen.blit(diff_text, (right_x, y))
    
    def draw_warning_message(self) -> None:
        """
        Draw warning message at the bottom left of the screen.
        """
        if self.warning_message:
            warning_font = pygame.font.Font(None, 36)
            warning_text = warning_font.render(self.warning_message, True, (255, 0, 0))
            x = 20
            y = self.height - 50
            self.screen.blit(warning_text, (x, y))
    
    def handle_solve_click(self) -> None:
        """
        Handle the solve button click event.
        Shows warning if no algorithm is selected.
        """
        if not self.solver or not self.selected_algorithm:
            self.warning_message = "Please select an algorithm first!"
            self.warning_timer = 3000
        else:
            self.reset_board()
            self.solve_with_algorithm()


    async def solve_with_algorithm_async(self) -> None:
        if not self.board or not self.solver:
            return
        
        self.solving = True
        self.solution = None
        self.current_step = 0
        self.playing = False

        self.solution = await asyncio.to_thread(self.solver.solve, self.board)
        self.solving = False
        if self.solution:
            self.playing = True
            self.current_step = 0
            print("Solution found!")
        else:
            print("No solution found")
            self.warning_message = "No solution found!"
            self.warning_timer = 3000
    
    def solve_with_algorithm(self) -> None:
        if not self.board or not self.solver:
            return
        
        if self.solve_task and not self.solve_task.done():
            return
        
        self.solve_task = asyncio.create_task(self.solve_with_algorithm_async())

        
    def select_algorithm(self, algorithm: str) -> None:
        """
        Set the selected algorithm for solving the puzzle.
        Args:
            algorithm: Name of the algorithm to select (e.g., "BFS", "DFS", "UCS", "A*")
        """
        
        algorithm_name = {
            "bfs": BFSSolver,
            "dfs": DFSSolver,
            "ucs": UCSSolver,
            "astar": AStarSolver
        }
        self.solver = algorithm_name.get(algorithm.lower())()
        for key, button in self.algorithm_buttons.items():
            if key == algorithm.lower() and button.enabled:
                button.set_active(True)
                self.selected_algorithm = button.text
            else:
                button.set_active(False)
        
        self.warning_message = None
        self.warning_timer = 0
            
            
    
    
        
    
    def toggle_play_pause(self) -> None:
        """
        Toggle between playing and paused states for solution playback.
        """
        if self.solution and not self.solving:
            self.playing = not self.playing
            self.play_timer = 0
    
    def step_solution(self, direction: int) -> None:
        """
        Move one step forward or backward in the solution.
        
        Args:
            direction: 1 for forward, -1 for backward
        """
        if not self.solution or self.solving:
            return
            
        new_step = self.current_step + direction
        
        if 0 <= new_step < len(self.solution):
            self.current_step = new_step
            self.board = self.solution[self.current_step].board
            self.playing = False
            self.play_timer = 0
    
    def reset_board(self) -> None:
        """
        Reset the board to its initial state.
        Clears solution and statistics.
        """
        if self.solving:
            return None
        
        if self.board:
            self.board.reset()
            self.load_map(self.current_map_index)
            
        self.solution = None
        self.current_step = 0
        self.playing = False
        self.solving = False
        
        for button in self.buttons:
            button.set_enabled(True)
        
        if self.solver:
            self.solver.stats.reset()
        
        
    def load_next_map(self) -> None:
        """
        Load the next map in the sequence.
        Cycles back to first map after the last one.
        """
        if not self.map_files:
            return
        
        self.current_map_index = (self.current_map_index + 1) % len(self.map_files)
        self.load_map(self.current_map_index)
        self.reset_board()
    
    def load_previous_map(self) -> None:
        """
        Load the previous map in the sequence.
        Cycles to last map when at the first one.
        """
        if not self.map_files:
            return
        
        self.current_map_index = (self.current_map_index - 1) % len(self.map_files)
        self.load_map(self.current_map_index)
        self.reset_board()
    
    def get_board_position(self, screen_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """
        Convert screen coordinates to board grid position.
        Currently not implemented - placeholder for future drag-and-drop functionality.
        
        Args:
            screen_pos: (x, y) position on screen
            
        Returns:
            (row, col) board position or None if outside board
        """
        pass
    
    def get_vehicle_at_position(self, board_pos: Tuple[int, int]) -> Optional[Vehicle]:
        """
        Find which vehicle occupies the given board position.
        Currently not implemented - placeholder for future drag-and-drop functionality.
        
        Args:
            board_pos: (row, col) position on board
            
        Returns:
            Vehicle at that position or None if empty
        """
        pass
