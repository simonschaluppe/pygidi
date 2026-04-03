import pygame as pg
import logging
logger = logging.getLogger(__name__)

from pygidi.input import InputState

class App:
    def __init__(self, SceneClass, screen_size=(800, 600)):
        logger.info("Starting App")
        pg.init()
        self.screen = pg.display.set_mode(screen_size)
        self.clock = pg.time.Clock()
        self.fonts = {"default":pg.font.SysFont("Courier", 20)}

        self.scene = SceneClass(self)
        self.running = True


    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000 # seconds passed in real time since last frame
            input_state = InputState()
            for event in input_state.events:
                if event.type == pg.QUIT:
                    self.running = False
            self.scene.handle_input(input_state)
            self.scene.update(dt)
            self.scene.draw(self.screen)

            pg.display.flip()

        pg.quit()