from game.context import GameContext
from engine.systems import inits
from graphics.sprite import Sprite


class PlayerInit:
    def __init__(self, rfids, ctx: GameContext) -> None:
        self.ctx = ctx
        self.rfids = rfids

    def run(self):
        player_id, to_write = inits.init_player(
            self.rfids, self.ctx.handlers, self.ctx.rfid_processor
        )
        # id like to keep handlers out of this, but the system in crazy complicated rn
        region_id = self.ctx.handlers.player_handler.get_region(player_id)
        region = self.ctx.handlers.region_handler.get_name(region_id)
        # this will never throw, its just so pyright wont show a type error
        if region is None:
            return None, None
        bg = Sprite("init_" + region, self.ctx.sd, self.ctx.graphics_config)
        bg.load()

        try:
            bg.draw(self.ctx.lcd)
        finally:
            bg.unload()

        return player_id, to_write
