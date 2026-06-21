import math
import pygame

ACTION_NAMES = ["ACCEL", "BRAKE", "RIGHT", "LEFT", "COAST"]
ACTION_COLORS = [
    (0, 255, 0),      # Green  - Accelerate
    (255, 0, 0),      # Red    - Brake
    (0, 100, 255),    # Blue   - Turn Right
    (255, 165, 0),    # Orange - Turn Left
    (255, 255, 0),    # Yellow - Coast
]

class Car:
    def __init__(self):
        self.start_x = 300
        self.start_y = 90
        self.start_angle = 0
        self.reset()

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.angle = self.start_angle
        self.speed = 0
        self.alive = True
        self.current_action = 4   # start as coast

    def move(self, action):
        self.current_action = action

        if action == 0:
            self.speed += 0.3      # ACCELERATE
        elif action == 1:
            self.speed -= 0.3      # BRAKE
        elif action == 2:
            self.angle += 4        # TURN RIGHT
        elif action == 3:
            self.angle -= 4        # TURN LEFT
        # action 4 = COAST — do nothing

        # Speed limits
        self.speed = max(0, min(self.speed, 1.5))

        # Move car
        rad = math.radians(self.angle)
        self.x += self.speed * math.cos(rad)
        self.y += self.speed * math.sin(rad)

        # Clamp inside window
        self.x = max(0, min(self.x, 599))
        self.y = max(0, min(self.y, 599))
        
    def manual_control(self, keys):

     self.current_action = 4

     if keys[pygame.K_a]:
        self.speed += 0.03      # slower acceleration
        self.current_action = 0

     if keys[pygame.K_b]:
        self.speed -= 0.05      # brake
        self.current_action = 1

     if keys[pygame.K_l]:
        self.angle -= 2         # smoother left turn
        self.current_action = 3

     if keys[pygame.K_r]:
        self.angle += 2         # smoother right turn
        self.current_action = 2

    # Friction (car slows down naturally)
     if not keys[pygame.K_a] and not keys[pygame.K_b]:
        self.speed *= 0.97

    # Lower max speed
     self.speed = max(0, min(self.speed, 1.8))

     rad = math.radians(self.angle)

     self.x += self.speed * math.cos(rad)
     self.y += self.speed * math.sin(rad)

     self.x = max(0, min(self.x, 599))
     self.y = max(0, min(self.y, 599))
        
   

    
    

    def draw(self, screen, font):
        rad = math.radians(self.angle)
        cx, cy = int(self.x), int(self.y)

        # Get current action color
        color = ACTION_COLORS[self.current_action]

        # Car body circle
        pygame.draw.circle(screen, color, (cx, cy), 9)
        pygame.draw.circle(screen, (255, 255, 255), (cx, cy), 9, 2)

        # Direction arrow
        tip_x = cx + int(14 * math.cos(rad))
        tip_y = cy + int(14 * math.sin(rad))
        pygame.draw.line(screen, (255, 255, 255), (cx, cy), (tip_x, tip_y), 3)

        # Action label above car
        action_name = ACTION_NAMES[self.current_action]
        label = font.render(action_name, True, color)
        screen.blit(label, (cx - label.get_width() // 2, cy - 28))

        # Speed bar below car
        bar_width = int(self.speed / 5 * 40)
        pygame.draw.rect(screen, (50, 50, 50), (cx - 20, cy + 14, 40, 6))
        pygame.draw.rect(screen, color, (cx - 20, cy + 14, bar_width, 6))