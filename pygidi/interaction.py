import pygame as pg
import logging
logger = logging.getLogger(__name__)

class InteractionManager:
    def __init__(self):
        self.items = []
        self._hovered = None

    def register(self, obj):
        self.items.append(obj)

    def update(self, input_state):
        mouse = input_state.mouse_pos

        # --- hover ---
        new_hovered = None
        for obj in reversed(self.items):  # top-most first
            if obj.contains_point(mouse):
                new_hovered = obj
                break

        if new_hovered != self._hovered:
            if self._hovered:
                self._hovered.on_hover(False)
            if new_hovered:
                new_hovered.on_hover(True)
                logger.info("new_hovered = %s", new_hovered) 
                
            self._hovered = new_hovered

        for event in input_state.events:
        # --- clicks ---
            if event.type == pg.MOUSEBUTTONDOWN:
                if self._hovered:
                    self._hovered.on_click(event.button)
