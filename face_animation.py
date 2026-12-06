# Author: Matthew Cruise
# Date: 12/5/2026
# Description: Manages the running of the static and moving face animations depending
# on whether the robot voice from robot_voice_with_animation is speaking.
import pygame

# Initializes pygame, canvas, and animation clock and variables
pygame.init()
canvas = pygame.display.set_mode((800, 600))
frame_clock = pygame.time.Clock()
fps = 60
min_mouth_state = 25
moving_mouth_state = min_mouth_state
direction = 1
status = ""

# Initializes mouth position, state, speed, and direction
mouth_open_min = 25
mouth_open_max = 50
speed = 165

# Draws the robot eyes and mouth
def draw_eyes_and_mouth(mouth_state):

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return None

    # Draws static components of the animation
    canvas.fill("white")
    pygame.draw.circle(canvas, "black", (250, 200), 30)
    pygame.draw.circle(canvas, "black", (550, 200), 30)
    rect = pygame.Rect(0, 0, 250, mouth_state)
    rect.center = (400, 400)
    pygame.draw.ellipse(canvas, "black", rect, 0)
    pygame.display.flip()

    return status == "continue"

# Runs static face animation loop
def static_face_animation():
    draw_eyes_and_mouth(mouth_open_min)
    return status

# Updates moving face animation
def moving_face_step():
    global moving_mouth_state
    global direction
    dt = frame_clock.tick(fps) / 1000
    moving_mouth_state += speed * direction * dt

    if moving_mouth_state >= mouth_open_max:
        moving_mouth_state = mouth_open_max
        direction = -1
        moving_mouth_state += speed * direction * dt
        draw_eyes_and_mouth(moving_mouth_state)

    elif moving_mouth_state <= mouth_open_min:
        moving_mouth_state = mouth_open_min
        direction = 1
        moving_mouth_state += speed * direction * dt
        draw_eyes_and_mouth(moving_mouth_state)

    return "continue"

# Runs moving face animation loop
def moving_face_animation():
    moving_face_step()
    return status