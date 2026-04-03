
from .camera import Camera2D
from .interaction import InteractionManager
from .render.scene_renderer import SceneRenderer

class Scene:
    def __init__(self, app):
        self.app = app
        self.renderer = SceneRenderer()
        self.interaction = InteractionManager()
        self.camera = Camera2D(self.app.screen.get_size())
        self.ui = []

    def add(self, obj, interactive=False):
        self.renderer.add(obj)
        if interactive:
            self.interaction.register(obj)

    def add_ui(self, obj, interactive=False):
        self.ui.append(obj)
        self.renderer.add(obj)
        if interactive:
            self.interaction.register(obj)

    def handle_input(self, input_state):
        self.interaction.update(input_state)

    def update(self, dt):
        self.renderer.update(dt)

    def draw(self, surface):
        surface.fill((30, 30, 30))
        self.renderer.draw(surface, self.camera)