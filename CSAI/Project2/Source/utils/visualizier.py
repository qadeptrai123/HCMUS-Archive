import pygame
import sys
import os
sys.path.append(os.path.abspath(".."))
from environment.world import WumpusWorld

class GameGUI:
    """Graphical UI using Pygame for Wumpus World."""
    def __init__(self, world):
        pygame.init()
        self.world = world
        # self.agent = agent
        self.cell_size = 100
        self.size = world.size
        self.width = self.height = self.cell_size * self.size
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Wumpus World")
        self.clock = pygame.time.Clock()

    def draw_grid(self):
        for y in range(self.size):
            for x in range(self.size):
                rect = pygame.Rect(x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size)
                pygame.draw.rect(self.screen, (255, 255, 255), rect)
                pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)
    
    def draw_static(self):
        font = pygame.font.SysFont(None, 18)

        for x in range(self.size):
            for y in range(self.size):
                cell = self.world.grid[x][y]
                if not cell:
                    continue

                # Đảo y để vẽ từ dưới lên
                screen_x = x * self.cell_size
                screen_y = (self.size - y - 1) * self.cell_size
                center = (screen_x + self.cell_size // 2, screen_y + self.cell_size // 2)

                if isinstance(cell, str):
                    cell = [cell]
                elif isinstance(cell, set):
                    cell = list(cell)

                for element in cell:
                    if element == "W":
                        text = font.render("W", True, (255, 0, 0))  # Wumpus
                        self.screen.blit(text, (screen_x + 2, screen_y + 2))
                    elif element == "P":
                        pygame.draw.rect(self.screen, (0, 0, 0), (screen_x + self.cell_size // 4, screen_y + self.cell_size // 4, self.cell_size // 2, self.cell_size // 2))  # Pit
                    elif element == "G":
                        pygame.draw.circle(self.screen, (255, 215, 0), center, self.cell_size // 4)  # Gold
                    elif element == "S":
                        text = font.render("S", True, (0, 255, 0))  # Stench
                        self.screen.blit(text, (screen_x + 2, screen_y + 2))
                    elif element == "B":
                        text = font.render("B", True, (0, 0, 255))  # Breeze
                        self.screen.blit(text, (screen_x + 2, screen_y + 16))
                    elif element == "D":
                        text = font.render("D", True, (255, 0, 255))  # Dead Wumpus
                        self.screen.blit(text, (screen_x + 2, screen_y + 30))


    def draw_agent(self):
        x, y = (0, 0)
        x_pix = x * self.cell_size + self.cell_size // 2
        y_pix = (self.size - y - 1) * self.cell_size + self.cell_size // 2
        font = pygame.font.SysFont(None, 24)
        text = font.render("A", True, (0, 0, 0))  # Agent
        self.screen.blit(text, (x_pix - 5, y_pix - 5))

    def step(self):
        # percept = self.world.get_percept(self.agent.position)
        # self.agent.perceive(percept)
        # action = self.agent.decide_action()
        # self.world.apply_action(self.agent, action)
        pass

    def start(self):
        # while not self.agent.has_terminated():
        #     for event in pygame.event.get():
        #         if event.type == pygame.QUIT:
        #             pygame.quit()
        #             sys.exit()

        self.screen.fill((200, 200, 200))
        self.step()
        self.draw_grid()
        self.draw_static()
        self.draw_agent()
        pygame.display.flip()
        self.clock.tick(1)

        # pygame.quit()
        # sys.exit()
        
if __name__ == "__main__":
    # from wumpus_world.agents import WumpusAgent

    world = WumpusWorld()
    world.load_map('..\map\map1.json')
    # agent = WumpusAgent(world)

    gui = GameGUI(world)
    while True:
        gui.start()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        
