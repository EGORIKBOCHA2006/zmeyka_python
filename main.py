import pygame
import random
import sys

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (0, 255 , 0)
SNAKE_COLOR = (255, 255, 0)
DEFAULT_COLOR = (255, 255, 255)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

TURNS = {
    (pygame.K_UP, LEFT): UP, (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN, (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT, (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT, (pygame.K_RIGHT, DOWN): RIGHT,
}

ALL_CELLS = {(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)}

RECORD_FILE = "highscore.txt"

class GameObject:
    def __init__(self, body_color=DEFAULT_COLOR):
        self.position = (0, 0)
        self.body_color = body_color

    def draw_cell(self, surface, position, color=None):
        color = color or self.body_color
        rect = pygame.Rect(
            position[0] * GRID_SIZE, 
            position[1] * GRID_SIZE, 
            GRID_SIZE, GRID_SIZE
        )
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, BOARD_BACKGROUND_COLOR, rect, 1)

    def draw(self, surface):
        pass


class Apple(GameObject):
    def __init__(self, occupied_cells=None):
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied_cells or set())

    def randomize_position(self, occupied_cells):
        available_cells = list(ALL_CELLS - set(occupied_cells))
        if available_cells:
            self.position = random.choice(available_cells)

    def draw(self, surface):
        self.draw_cell(surface, self.position)


class Snake(GameObject):
    def __init__(self):
        super().__init__(SNAKE_COLOR)
        self.reset()

    def reset(self):
        self.length = 1
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.next_direction = None

    def update_direction(self, key):
        new_dir = TURNS.get((key, self.direction))
        if new_dir:
            self.next_direction = new_dir

    def move(self):
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

        cur_x, cur_y = self.positions[0]
        dx, dy = self.direction
        
        new_head = (
            (cur_x + dx) % GRID_WIDTH,
            (cur_y + dy) % GRID_HEIGHT
        )

        if len(self.positions) > 3 and new_head in self.positions:
            self.reset()
        else:
            self.positions.insert(0, new_head)
            if len(self.positions) > self.length:
                self.positions.pop()

    def draw(self, surface):
        for pos in self.positions:
            self.draw_cell(surface, pos)


def load_highscore():
    try:
        with open(RECORD_FILE, "r") as f:
            return int(f.read())
    except (FileNotFoundError, ValueError):
        return 0

def save_highscore(score):
    with open(RECORD_FILE, "w") as f:
        f.write(str(score))

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    
    snake = Snake()
    apple = Apple(set(snake.positions))
    
    highscore = load_highscore()
    speed = 10

    while True:
        current_score = snake.length - 1
        if current_score > highscore:
            highscore = current_score
            save_highscore(highscore)
            
        pygame.display.set_caption(
            f"Змейка | Рекорд: {highscore} | Текущий: {current_score} | Скорость: {speed} (Q/W)"
        )


        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_w:
                    speed += 1
                elif event.key == pygame.K_q:
                    speed = max(1, speed - 1)
                else:
                    snake.update_direction(event.key)

        snake.move()

        if snake.positions[0] == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        snake.draw(screen)
        
        pygame.display.update()
        clock.tick(speed)

if __name__ == "__main__":
    main()
