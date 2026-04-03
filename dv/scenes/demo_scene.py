
import pygame as pg
import logging
log = logging.getLogger(__name__)

from pygidi.scene import Scene
from pygidi.ui.button import Button

class DemoScene(Scene):
    def __init__(self, app):
        super().__init__(app)

        self.add_ui(Button(
            rect=pg.Rect(20, 20, 120, 40),
            text="Wall",
            callback=self.select_wall, 
            font=app.fonts["default"]
        ), interactive=True)

        self.add_ui(Button(
            rect=pg.Rect(20, 70, 120, 40),
            text="Roof",
            callback=self.select_roof, 
            font=app.fonts["default"]
        ), interactive=True)

    def select_wall(self):
        log.info("wall selected")

    def select_roof(self):
        log.info("roof selected")
