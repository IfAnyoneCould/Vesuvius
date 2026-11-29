from engine.core.container import HandlerContainer
from engine.systems.leveling import calc_stats


def respawn(unit_id, handlers: HandlerContainer):
    gold = handlers.gold_handler.get_transported_gold(unit_id)
    if gold is not None:
        handlers.gold_handler.add_transported_gold(unit_id, -gold)
    handlers.gold_handler.set_gold(unit_id, 0)

    calc_stats(unit_id, handlers)

    handlers.health_handler.full_heal(unit_id)
