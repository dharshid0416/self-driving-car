import math
import pygame

MAX_DIST = 200

class Sensors:
    def __init__(self, track_surface):
        self.track = track_surface

    def get_state(self, car):
        """
        Cast 5 rays at angles relative to car heading.
        Returns normalised distances [0..1] for each ray.
        Also returns raw endpoints for visualisation.
        """
        angles = [-60, -30, 0, 30, 60]
        data = []
        endpoints = []

        for a in angles:
            dist = 0
            angle = math.radians(car.angle + a)
            x, y = car.x, car.y
            ex, ey = x, y

            while dist < MAX_DIST:
                x += math.cos(angle)
                y += math.sin(angle)

                if x < 0 or y < 0 or x >= 600 or y >= 600:
                    break

                color = self.track.get_at((int(x), int(y)))[:3]

                if color[0] > 200 and color[1] > 200 and color[2] > 200:
                    # Hit white wall
                    break

                dist += 1
                ex, ey = x, y

            data.append(dist / MAX_DIST)
            endpoints.append((int(ex), int(ey)))

        return data, endpoints

    def draw(self, screen, car, endpoints):
        cx, cy = int(car.x), int(car.y)
        for ex, ey in endpoints:
            pygame.draw.line(screen, (0, 200, 255), (cx, cy), (ex, ey), 1)
            pygame.draw.circle(screen, (255, 255, 0), (ex, ey), 3)