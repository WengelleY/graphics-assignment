import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

pygame.init()

window_size = (500, 600)
pygame.display.set_mode(window_size, DOUBLEBUF | OPENGL)

gluPerspective(45, (window_size[0]/window_size[1]), 0.1, 150.0)
glTranslatef(0.0, 0.0, -10)

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            quit()

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    # DRAW HERE

    pygame.display.flip()
    pygame.time.wait(10)