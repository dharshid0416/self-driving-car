import sys
import pygame

from car import Car
from sensors import Sensors
from track import Track
from agent import Agent

WINDOW_SIZE = 600
FPS = 60

pygame.init()

screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Self Driving Car Demo")

clock = pygame.time.Clock()

font = pygame.font.SysFont("monospace", 14)
small = pygame.font.SysFont("monospace", 11)

track = Track("assets/track.png")
car = Car()

agent = Agent()
agent.load("model/dqn.pth")

# Disable exploration
agent.epsilon = 0

sensor = Sensors(track.image)

mode = "AI"


def get_state(car, sensor):
    distances, endpoints = sensor.get_state(car)

    state = distances + [
        car.speed / 5.0,
        (car.angle % 360) / 360.0
    ]

    return state, endpoints


def draw_hud(action):

    pygame.draw.rect(
        screen,
        (0, 0, 0),
        (5, 5, 220, 150)
    )

    pygame.draw.rect(
        screen,
        (255, 255, 255),
        (5, 5, 220, 150),
        1
    )

    lines = [
        f"MODE    : {mode}",
        f"SPEED   : {car.speed:.2f}",
        f"ANGLE   : {car.angle:.1f}",
        f"X       : {int(car.x)}",
        f"Y       : {int(car.y)}",
    ]

    for i, txt in enumerate(lines):
        surf = font.render(
            txt,
            True,
            (255, 255, 255)
        )

        screen.blit(
            surf,
            (10, 10 + i * 18)
        )

    actions = [
        "ACCEL",
        "BRAKE",
        "RIGHT",
        "LEFT",
        "COAST"
    ]

    colors = [
        (0,255,0),
        (255,0,0),
        (0,100,255),
        (255,165,0),
        (255,255,0)
    ]

    pygame.draw.rect(
        screen,
        (0,0,0),
        (5,530,590,65)
    )

    pygame.draw.rect(
        screen,
        (255,255,255),
        (5,530,590,65),
        1
    )

    for i, (name, color) in enumerate(zip(actions, colors)):

        x = 15 + i * 115

        pygame.draw.circle(
            screen,
            color,
            (x,548),
            7
        )

        surf = small.render(
            name,
            True,
            color
        )

        screen.blit(
            surf,
            (x + 12,542)
        )

        if i == action:
            pygame.draw.rect(
                screen,
                color,
                (x - 10,535,105,25),
                2
            )

    controls = small.render(
        "M=MANUAL  P=AI  A/B/R/L=DRIVE",
        True,
        (255,255,255)
    )

    screen.blit(
        controls,
        (300,565)
    )


running = True

while running:

    state, endpoints = get_state(car, sensor)

    action = 4

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_m:
                mode = "MANUAL"

            elif event.key == pygame.K_p:
                mode = "AI"

            elif event.key == pygame.K_e:
     
                car.reset()
                
    if mode == "AI":

      action = agent.act(state)
      car.move(action)

    else:

      keys = pygame.key.get_pressed()

      car.manual_control(keys)

      action = car.current_action
 
    

    car.move(action)

    distances, endpoints = sensor.get_state(car)

    min_sensor = min(distances)

    crashed = track.is_wall(car.x, car.y)

    if crashed:
        car.reset()

    screen.fill((20,20,20))

    track.draw(screen)

    sensor.draw(
        screen,
        car,
        endpoints
    )

    car.draw(
        screen,
        small
    )

    draw_hud(action)

    if min_sensor < 0.10:

        warning_font = pygame.font.SysFont(
            "arial",
            24,
            bold=True
        )

        warning = warning_font.render(
            "COLLISION WARNING!",
            True,
            (255,0,0)
        )

        screen.blit(
            warning,
            (250,20)
        )

    pygame.display.flip()

    clock.tick(FPS)

pygame.quit()