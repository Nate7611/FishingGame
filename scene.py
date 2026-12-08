class Scene:
    def __init__(self, manager):
        self.manager = manager

    def on_enter(self):
        pass

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass


class SceneManager:
    def __init__(self):
        self.scenes = {}
        self.current = None
        self.running = True

    def add(self, name, scene):
        self.scenes[name] = scene

    def switch(self, name):
        self.current = self.scenes[name]
        self.current.on_enter()

    def quit(self):
        self.running = False
