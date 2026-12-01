from memory import Memory

CACHE_LINES = 16
WORDS_PER_LINE = 4


class Cache:
    def __init__(self, memory: Memory, lines: int = CACHE_LINES):
        self.memory = memory
        self.lines = lines
        self.valid = [False] * lines
        self.tags = [0] * lines
        self.blocks = [[0] * WORDS_PER_LINE for _ in range(lines)]
        self.hits = 0
        self.misses = 0

    def _split(self, address: int) -> tuple[int, int, int]:
        if address % 4 != 0:
            raise ValueError("O endereço deve ser múltiplo de 4.")
        block = address // (WORDS_PER_LINE * 4)
        offset = (address // 4) % WORDS_PER_LINE
        return block % self.lines, block // self.lines, offset

    def _is_hit(self, index: int, tag: int) -> bool:
        return self.valid[index] and self.tags[index] == tag

    def read(self, address: int) -> int:
        index, tag, offset = self._split(address)
        if self._is_hit(index, tag):
            self.hits += 1
        else:
            self.misses += 1
            start = address - offset * 4
            self.blocks[index] = [self.memory.read_word(start + i * 4) for i in range(WORDS_PER_LINE)]
            self.tags[index] = tag
            self.valid[index] = True
        return self.blocks[index][offset]

    def write(self, address: int, value: int) -> None:
        index, tag, offset = self._split(address)
        self.memory.write_word(address, value)
        if self._is_hit(index, tag):
            self.blocks[index][offset] = value & 0xFFFFFFFF
