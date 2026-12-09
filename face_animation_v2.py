# Author: Matthew Cruise
# Date: 12/5/2026
# Description: Manages the running of the static and moving face animations.

import pygame

# Initializes pygame, canvas, and animation clock and fps
pygame.init()
canvas = pygame.display.set_mode((800, 600))
frame_clock = pygame.time.Clock()
fps = 60

# Initializes mouth state, boundaries, speed, and direction
min_mouth_state = 25
moving_mouth_state = min_mouth_state
mouth_open_min = 25
mouth_open_max = 50
speed = 200
direction = 1

class Face:
    # Initializes variables to values above
    def __init__(self, canvas, frame_clock, fps, min_mouth_state, moving_mouth_state, mouth_open_min, mouth_open_max, speed, direction):
        pygame.init()
        self.canvas = canvas
        self.frame_clock = frame_clock
        self.fps = fps
        self.min_mouth_state = min_mouth_state
        self.moving_mouth_state = moving_mouth_state
        self.mouth_open_min = mouth_open_min
        self.mouth_open_max = mouth_open_max
        self.speed = speed
        self.direction = direction


    # Draws the robot eyes and mouth and returns "quit" or "continue" which control whether the program closes or continues to run respectively
    def draw_eyes_and_mouth(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

        # Draws static components of the animation
        self.canvas.fill("white")
        pygame.draw.circle(self.canvas, "black", (250, 200), 30)
        pygame.draw.circle(self.canvas, "black", (550, 200), 30)
        rect = pygame.Rect(0, 0, 250, self.moving_mouth_state)
        rect.center = (400, 400)
        pygame.draw.ellipse(self.canvas, "black", rect, 0)
        pygame.display.flip()

        return "continue"


    # Runs static face animation loop
    def static_face_animation(self):
        self.moving_mouth_state = self.mouth_open_min
        self.direction = 1
        return self.draw_eyes_and_mouth()


    # Updates moving face animation
    def moving_face_step(self):
        dt = self.frame_clock.tick(self.fps) / 1000
        self.moving_mouth_state += self.speed * self.direction * dt

        if self.moving_mouth_state >= self.mouth_open_max:
            self.moving_mouth_state = self.mouth_open_max
            self.direction = -1
            self.moving_mouth_state += self.speed * self.direction * dt

        elif self.moving_mouth_state <= self.mouth_open_min:
            self.moving_mouth_state = self.mouth_open_min
            self.direction = 1
            self.moving_mouth_state += self.speed * self.direction * dt

        return self.draw_eyes_and_mouth()

    # Runs moving face animation loop
    def moving_face_animation(self):
        return self.moving_face_step()