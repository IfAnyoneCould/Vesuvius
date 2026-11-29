from game.context import GameContext
from graphics.sprite import Sprite


class TurnScreen:
    def __init__(self, player_id, round, ctx: GameContext) -> None:
        self.player_id = player_id
        self.ctx = ctx
        self.round = round

    def run(self):
        castle_id = self.ctx.handlers.player_handler.get_castle(self.player_id)
        region_id = self.ctx.handlers.player_handler.get_region(self.player_id)
        region = self.ctx.handlers.region_handler.get_name(region_id)
        gold = self.ctx.handlers.gold_handler.get_gold(castle_id)

        # should never happen, this is so pyright is happy
        if region is None:
            return

        bg = Sprite("turn_" + region, self.ctx.sd, self.ctx.graphics_config)
        try:
            bg.load()
            bg.write_buffer(self.ctx.lcd)
            width, height = self.ctx.lcd.resx, self.ctx.lcd.resy
            self.ctx.lcd.write_text(
                f"Round: {self.round + 1}", 10, 10, width, height, "body"
            )
            self.ctx.lcd.write_text(f"Player: {region}", 10, 50, width, height, "body")
            self.ctx.lcd.write_text(
                f"Castle Gold: {gold}", 10, 90, width, height, "body"
            )
            bg.write_screen(self.ctx.lcd)
        finally:
            bg.unload()
