from engine.core.container import HandlerContainer
from engine.systems import leveling


def deposit(units, handlers: HandlerContainer):
    player_id = handlers.player_handler.get_player_from_unit(units[0])
    # make pyright happy
    if player_id is None:
        return 0, 0
    castle = handlers.player_handler.get_castle(player_id)

    gold = 0
    for u in units:
        gold += handlers.gold_handler.get_gold(u)
        leveling.deposit_gold(u, castle, handlers)

    total = handlers.gold_handler.get_gold(castle)
    total = 0 if total is None else total

    return gold, total
