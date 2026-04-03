
import pygame as pg

class InputState: 
    """collect pygame state once per frame"""
    def __init__(self):
        self.events = pg.event.get()
        self.keys = pg.key.get_pressed()
        self.mouse_pos = pg.mouse.get_pos()
        self.mouse_buttons = pg.mouse.get_pressed()

class InputMap:
    def bind_keydown(self, key, callback): ...
    def bind_keyup(self, key, callback): ...
    def bind_mouse_down(self, button, callback): ...
    def bind_key_hold(self, key, callback): ...
    def update(self, input_state): ...