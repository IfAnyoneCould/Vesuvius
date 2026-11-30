import json
from graphics.pool import Pool


class GraphicsConfig:
    def __init__(self, data, pool) -> None:
        self.textures = data["textures"]
        self.texturemaps = data["texturemaps"]
        self.animations = data["animations"]
        self.sprites = data["sprites"]
        self.pool = Pool(pool)


def load_config(pool):
    with open("configs/graphics.json") as f:
        data = json.load(f)
    return GraphicsConfig(data, pool)
