from engine.core.config import Config
from engine.core.handler import HandlerTemplate


class RegionHandler(HandlerTemplate):
    def __init__(self, config: Config) -> None:
        super().__init__(config)
        self._regions_left = [i for i in range(config.regions.count)]
        self.names = {}
        self.handlers = {"standard": StandardRegionHandler(config)}

    def add_from_name(self, id, name, kind="standard"):
        if not self._regions_left:
            raise ValueError(
                "cannot add new region, no unused regions left. check config"
            )
        if self.names.get(name) is not None:
            raise ValueError("cannot add same region twice")
        handler = self.handlers[kind]
        index = self.config.regions.names.index(name)
        self._regions_left.remove(index)
        handler.add(id, index, name)
        self.ids[id] = handler
        self.names[name] = id

    def add(self, id, kind="standard"):
        if not self._regions_left:
            raise ValueError(
                "cannot add new region, no unused region left. check config"
            )
        handler = self.handlers[kind]
        index = self._regions_left.pop()
        name = self.config.regions.names[index]
        handler.add(id, index, name)
        self.ids[id] = handler
        self.names[name] = id

    def remove(self, id):
        name = self.get_name(id)
        self.names.pop(name, None)
        index = self.get_region_index(id)
        self.ids[id].remove(id)
        self.ids.pop(id, None)
        self._regions_left.append(index)

    def get_name(self, id):
        handler = self.ids.get(id)
        return None if handler is None else handler.get_name(id)

    def get_id(self, name):
        return self.names.get(name)

    def get_region_index(self, id):
        return self.ids[id].get_region_index(id)

    def get_adjacency(self, id1, id2):
        return self.ids[id1].get_adjacency(id1, id2)


class StandardRegionHandler:
    def __init__(self, config: Config) -> None:
        self._regions = {}
        self._region_num = {}
        self.config = config

    def add(self, id, index, name):
        self._regions[id] = name
        self._region_num[id] = index

    def remove(self, id):
        self._regions.pop(id, None)
        self._region_num.pop(id, None)

    def get_name(self, id):
        return self._regions.get(id)

    def get_region_index(self, id):
        return self._region_num.get(id)

    # this only works for 4 regions, but it's never going to handle more than that
    # if i really care later for some reason i can make it more expandable
    def get_adjacency(self, id1, id2):
        # 0 1 2 3 is 0  1
        #            2  3
        index1 = self._region_num[id1]
        index2 = self._region_num[id2]
        if index1 == index2:
            return "own"
        if index1 + index2 == 3:
            return "diagonal"
        return "adjacent"
