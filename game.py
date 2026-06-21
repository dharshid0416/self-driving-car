import sys
import pygame
from car     import Car
from sensors import Sensors
from track   import Track
from agent   import Agent
from helper  import Logger

MAX_EPISODES  = 500
MAX_STEPS     = 1000
FAST_MODE     = "--fast" in sys.argv
LOAD_MODEL    = "--load" in sys.argv
WINDOW_SIZE   = 600
FPS           = 60

pygame.init()
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Self-Driving Car — DQN")
clock  = pygame.time.Clock()
font   = pygame.font.SysFont("monospace", 13)
small  = pygame.font.SysFont("monospace", 11)

track  = Track("assets/track.png")
car    = Car()
agent  = Agent()
sensor = Sensors(track.image)
logger = Logger()
mode = "AI"

if LOAD_MODEL:
    agent.load()

def get_state(car, sensor):
    distances, endpoints = sensor.get_state(car)
    state = distances + [car.speed / 5.0, (car.angle % 360) / 360.0]
    return state, endpoints

def draw_hud(episode, step, reward, epsilon, action):
    # Background box
    pygame.draw.rect(screen, (0, 0, 0), (5, 5, 210, 135))
    pygame.draw.rect(screen, (255, 255, 255), (5, 5, 210, 135), 1)
    

    lines = [
         f"Mode    : {mode}",
         f"Episode : {episode}/{MAX_EPISODES}",
         f"Step    : {step}",
         f"Reward  : {reward:.1f}",
         f"Epsilon : {epsilon:.3f}",
         f"Memory  : {len(agent.memory)}",
         f"Speed   : {car.speed:.1f}",
        
    ]
    for i, txt in enumerate(lines):
        surf = font.render(txt, True, (255, 255, 255))
        screen.blit(surf, (10, 10 + i * 17))

    # Action legend bottom left
    actions = ["0=ACCEL", "1=BRAKE", "2=RIGHT", "3=LEFT", "4=COAST"]
    colors  = [(0,255,0),(255,0,0),(0,100,255),(255,165,0),(255,255,0)]
    pygame.draw.rect(screen, (0, 0, 0), (5, 530, 590, 65))
    pygame.draw.rect(screen, (255, 255, 255), (5, 530, 590, 65), 1)
    for i, (a, c) in enumerate(zip(actions, colors)):
        x = 15 + i * 115
        pygame.draw.circle(screen, c, (x, 548), 7)
        surf = small.render(a, True, c)
        screen.blit(surf, (x + 12, 542))
        # Highlight current action
        if i == action:
            pygame.draw.rect(screen, c, (x - 10, 535, 105, 25), 2)

    # Current action big label
    action_names = ["ACCELERATING", "BRAKING", "TURNING RIGHT", "TURNING LEFT", "COASTING"]
    action_colors = [(0,255,0),(255,0,0),(0,100,255),(255,165,0),(255,255,0)]
    big = pygame.font.SysFont("monospace", 14, bold=True)
    surf = big.render(f"ACTION: {action_names[action]}", True, action_colors[action])
    screen.blit(surf, (15, 565))

for episode in range(1, MAX_EPISODES + 1):
    car.reset()
    state, endpoints    = get_state(car, sensor)
    episode_reward      = 0

    for step in range(MAX_STEPS):

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.plot()
                agent.save()
                pygame.quit()
                sys.exit()

        action = agent.act(state)
        car.move(action)

        next_state, endpoints = get_state(car, sensor)
        sensor_vals = next_state[:5]
        min_sensor  = min(sensor_vals)
        warning = min_sensor < 0.1
        avg_sensor  = sum(sensor_vals) / 5

        crashed = track.is_wall(car.x, car.y)

        if crashed:
            reward = -150
            done   = True
        else:
            speed_reward  = car.speed * 1.0
            safety_reward = avg_sensor * 3.0
            slow_penalty  = -2.0 if car.speed < 0.5 else 0.0
            wall_penalty  = -5.0 if min_sensor < 0.1 else 0.0
            center_bonus  = 2.0  if min_sensor > 0.3 else 0.0
            reward = speed_reward + safety_reward + slow_penalty + wall_penalty + center_bonus
            done   = False

        agent.remember(state, action, reward, next_state, float(done))
        agent.train()

        state           = next_state
        episode_reward += reward

        if not FAST_MODE:
            screen.fill((20, 20, 20))
            track.draw(screen)
            sensor.draw(screen, car, endpoints)
            car.draw(screen, small)
            draw_hud(episode, step, episode_reward, agent.epsilon, action)
        if warning:
            warn_font = pygame.font.SysFont("arial", 24, bold=True)
            txt = warn_font.render(
        "COLLISION WARNING!",
            True,
              (255, 0, 0)
               )
            screen.blit(txt, (250, 20))
            help_text = small.render(
    "M=MANUAL  P=AI  A/B/R/L=DRIVE",
    True,
    (255,255,255)
)
            screen.blit(help_text, (320,565))
            pygame.display.flip()
            clock.tick(FPS)

        if done:
            break

    logger.add(episode, episode_reward)

    if episode % 50 == 0:
        agent.save()
        logger.plot()

logger.plot()
agent.save()
print("Training complete!")
pygame.quit()