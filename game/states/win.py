from game.context import GameContext
from graphics.animation import Animation
from game.threadhelper import ThreadHelper
import time


class Win:
    def __init__(self, winner, ctx: GameContext) -> None:
        self.winner = winner
        self.ctx = ctx
        self.thread = ThreadHelper()

    def render(self, anim: Animation):
        anim.gen_buffer()
        while self.thread.running:
            if not anim.is_finished():
                anim.play(time.ticks_ms())
                anim.draw(self.ctx.lcd)
            else:
                self.thread.stop()

    def render_cleanup(self, anim: Animation):
        anim.unload()

    def run(self):
        # should probably put this name in the config somewhere and do a check when it loads
        anim = None
        if self.winner == "volcano":
            anim = Animation("volcano", self.ctx.sd, self.ctx.graphics_config)
        else:
            anim = Animation(
                "win_" + self.winner, self.ctx.sd, self.ctx.graphics_config
            )

        self.thread.start((self.render, (anim,), self.render_cleanup, (anim,)))

        while True:
            self.ctx.buttons.update(time.ticks_ms())
            if self.ctx.buttons.is_pressed("a"):
                self.thread.stop()
                break
            time.sleep_ms(1)
        self.thread.wait()
