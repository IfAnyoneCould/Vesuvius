from game.context import GameContext
from graphics.animation import Animation
from graphics.sprite import Sprite
from game.threadhelper import ThreadHelper
from engine.systems.deposit import deposit
import time


class Deposit:
    def __init__(self, ids, ctx: GameContext) -> None:
        self.ctx = ctx
        self.units = [id for p, id in ids.items() if p != "center"]
        self.thread = ThreadHelper()

    def render(self, anim: Animation):
        anim.gen_buffer()
        while self.thread.running:
            if not anim.is_finished():
                anim.play(time.ticks_ms())
                anim.draw(self.ctx.lcd)
            else:
                self.thread.stop()
            time.sleep_ms(1)

    def render_cleanup(self, anim: Animation):
        anim.unload()

    def run(self):
        gold, total = deposit(self.units, self.ctx.handlers)

        anim = Animation("deposit", self.ctx.sd, self.ctx.graphics_config)
        self.thread.start((self.render, (anim,), self.render_cleanup, (anim,)))

        while self.thread.running:
            self.ctx.buttons.update(time.ticks_ms())
            if self.ctx.buttons.is_pressed("a"):
                self.thread.stop()
            time.sleep_ms(1)
        self.thread.wait()

        bg = Sprite("deposit_result", self.ctx.sd, self.ctx.graphics_config)
        try:
            bg.load()
            bg.write_buffer(self.ctx.lcd)
            width, height = self.ctx.lcd.resx, self.ctx.lcd.resy
            self.ctx.lcd.write_text(
                f"{len(self.units)} units\ndeposited {gold} gold\nTotal gold: {total}",
                width // 2,
                height // 2,
                width,
                height,
                "body",
                True,
            )
            bg.write_screen(self.ctx.lcd)

            while True:
                self.ctx.buttons.update(time.ticks_ms())
                if self.ctx.buttons.is_pressed("a"):
                    break
                time.sleep_ms(1)
        finally:
            bg.unload()
