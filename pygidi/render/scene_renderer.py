class SceneRenderer:
    def __init__(self):
        self.objects = []

    def add(self, obj):
        self.objects.append(obj)

    def update(self, dt):
        for obj in self.objects:
            obj.update(dt)

    def draw(self, surface, camera):
        # sort by layer + y
        objs = [o for o in self.objects if getattr(o, "visible", True)]
        for obj in objs:
            obj.draw(surface, camera)