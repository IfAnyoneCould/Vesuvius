class Pool:
    def __init__(self, buffer) -> None:
        self.mv = memoryview(buffer)
        self.size = len(buffer)
        self.used = 0
        self.record = {}

    def take(self, size):
        if self.size - self.used >= size:
            mv = self.mv[self.used : self.used + size]
            key = (
                self.used,
                size,
            )
            record = hash(self.used)
            self.record[record] = key  # shouldnt have named this key but i don't care
            self.used += size
            return mv, record
        else:
            return None, None

    # this is crazy hacky but i don't want to rewrite it
    def give(self, record):
        r = self.record.get(record)
        if r is not None:
            self.record.pop(record)
            self.used = (
                max(v[0] + v[1] for v in self.record.values())
                if len(self.record) != 0
                else 0
            )
