from game.context import GameContext
from graphics.sprite import Sprite


class SetupScreen:
    def __init__(self, p_num, ctx: GameContext) -> None:
        self.p_num = p_num
        self.ctx = ctx

    def run(self):
        bg = Sprite("setup_screen", self.ctx.sd, self.ctx.graphics_config)
        try:
            bg.load()
            bg.write_buffer(self.ctx.lcd)
            width, height = self.ctx.lcd.resx, self.ctx.lcd.resy
            self.ctx.lcd.write_text(
                f"Init player {self.p_num}",
                width // 2,
                height // 2,
                width,
                height,
                "body",
                True,
            )
            bg.write_screen(self.ctx.lcd)
        finally:
            bg.unload()
