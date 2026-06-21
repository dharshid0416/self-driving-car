import pygame

class Track:
    def __init__(self, path):
        self.image = pygame.image.load(path).convert()
        self.image = pygame.transform.scale(self.image, (600, 600))

    def draw(self, screen):
        screen.blit(self.image, (0, 0))

    def is_wall(self, x, y):
        """Return True if pixel at (x,y) is white (wall)."""
        x, y = int(x), int(y)
        if x < 0 or y < 0 or x >= 600 or y >= 600:
            return True
        color = self.image.get_at((x, y))[:3]
        return color[0] > 200 and color[1] > 200 and color[2] > 200