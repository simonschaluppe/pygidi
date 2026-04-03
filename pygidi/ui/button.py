import pygame as pg
import logging
logger = logging.getLogger(__name__)

from pygidi.render.render_object import RenderObject

class Button:

    def __init__(self, rect, text, callback, font=None):
        self.rect = rect
        self.text = text
        self.callback = callback
        self.hovered = False
        self.font = font or pg.font.SysFont("Courier", 20)
        self.visible = True
        self.layer = 1000

    def contains_point(self, pos):
        return self.rect.collidepoint(pos)

    def on_hover(self, hovered):
        self.hovered = hovered
        logger.debug("hovered: %s", self.hovered)

    def on_click(self, event):
        logger.info("%s on_click", self) # 1 = left, 2 = middle, 3 = right
        self.callback()

    def update(self, dt):
        pass


    def draw(self, surface, camera):
        color = (255, 255, 255) if self.hovered else (200, 200, 200)
        pg.draw.rect(surface, color, self.rect)
        pg.draw.rect(surface, (40, 40, 40), self.rect, 2)

        text_surf = self.font.render(self.text, True, (20, 20, 20))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)