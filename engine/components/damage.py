from engine.core.config import Config
from engine.core.handler import HandlerTemplate


class DamageHandler(HandlerTemplate):
    def __init__(self, config: Config) -> None:
        super().__init__(config)
        self.handlers = {"unit": UnitDamageHandler(config)}

    def add(self, id, kind, base=None):
        self.ids[id] = self.handlers[kind]
        self.ids[id].add(id, base)

    def get_damage(self, id):
        return self.ids[id].get_damage(id)

    def set_damage_mod(self, id, val):
        self.ids[id].set_damage_mod(id, val)

    def get_base_damage(self, id):
        return self.ids[id].get_base_damage(id)


class UnitDamageHandler:
    def __init__(self, config: Config) -> None:
        self._damage = {}
        self._base_damage = {}

    def add(self, id, base):
        self._base_damage[id] = base
        self._damage[id] = 0

    def remove(self, id):
        self._base_damage.pop(id, None)
        self._damage.pop(id, None)

    def get_damage(self, id):
        return self._damage[id] + self._base_damage[id]

    def set_damage_mod(self, id, val):
        self._damage[id] = val

    def get_base_damage(self, id):
        return self._base_damage.get(id)
