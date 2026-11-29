from engine.core.container import HandlerContainer
from engine.systems.respawn import respawn
import random as rand


def battle(unit1, unit2, handlers: HandlerContainer):
    units = [unit1, unit2]
    damage = [0, 0]
    health = [0, 0]

    for i in range(len(units)):
        damage[i] = handlers.damage_handler.get_damage(units[i])
        health[i] = handlers.health_handler.get_health(units[i])

    dealt = [0.0, 0.0]
    share = [0.0, 0.0]
    for i in range(len(dealt)):
        for r in range(handlers.config.battle.dice_rolls):
            dealt[i] += rand.randint(0, damage[i])
        dealt[i] /= handlers.config.battle.dice_rolls
        share[i] = dealt[i]
        share[i] /= health[1 - i]

    if share[0] == share[1]:
        return battle(unit1, unit2, handlers)

    winner = 1 if share[1] > share[0] else 0
    loser = 1 - winner

    gold = handlers.gold_handler.get_gold(units[loser])

    handlers.gold_handler.add_gold(units[winner], gold)
    handlers.gold_handler.set_gold(units[loser], 0)

    respawn(units[loser], handlers)
    handlers.health_handler.add_health(
        units[winner], -min(dealt[loser], health[winner] - 1)
    )

    return winner, dealt, damage, health, gold
