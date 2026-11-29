from game.context import GameContext
from engine.systems.raid import raid
from graphics.animation import Animation
from graphics.sprite import Sprite
from game.threadhelper import ThreadHelper
import time


class Raid:
    def __init__(self, castle_id, player_id, ctx: GameContext) -> None:
        self.castle_id = castle_id
        self.player_id = player_id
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
        stolen = raid(self.castle_id, self.player_id, self.ctx.handlers)
        anim = Animation("raid", self.ctx.sd, self.ctx.graphics_config)

        self.thread.start((self.render, (anim,), self.render_cleanup, (anim,)))
        while self.thread.running:
            self.ctx.buttons.update(time.ticks_ms())
            if self.ctx.buttons.is_pressed("a"):
                self.thread.stop()
                break
            time.sleep_ms(1)
        self.thread.wait()

        bg = Sprite("raid_results", self.ctx.sd, self.ctx.graphics_config)
        try:
            bg.load()
            bg.write_buffer(self.ctx.lcd)
            width, height = self.ctx.lcd.resx, self.ctx.lcd.resy
            self.ctx.lcd.write_text(
                f"Attacker stole {int(stolen)} gold!",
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

        while True:
            self.ctx.buttons.update(time.ticks_ms())
            if self.ctx.buttons.is_pressed("a"):
                break
            time.sleep_ms(1)
