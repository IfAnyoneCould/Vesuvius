from game.context import GameContext
import time


class SelectError:
    def __init__(self, error, ctx: GameContext) -> None:
        self.ctx = ctx
        self.error = error

    # really basic rn but I'm just trying to get it working
    def run(self):
        self.ctx.lcd.use_lcd()
        self.ctx.lcd.clear_screen()
        self.ctx.lcd.write_text(
            self.error,
            self.ctx.lcd.resx // 2,
            self.ctx.lcd.resy // 2,
            self.ctx.lcd.resx,
            self.ctx.lcd.resy,
            "title",
            True,
        )
        self.ctx.lcd.write_screen(0, 0, self.ctx.lcd.resx, self.ctx.lcd.resy)
        while True:
            self.ctx.buttons.update(time.ticks_ms())
            if self.ctx.buttons.is_pressed("a"):
                break
            time.sleep_ms(1)
