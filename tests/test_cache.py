import unittest

from bus import VRAM_START, Bus
from cache import Cache
from memory import Memory


class CacheTest(unittest.TestCase):
    def setUp(self):
        self.memory = Memory()
        self.cache = Cache(self.memory)

    def test_first_read_is_a_miss(self):
        self.memory.write_word(0x100, 42)
        self.assertEqual(self.cache.read(0x100), 42)
        self.assertEqual(self.cache.misses, 1)
        self.assertEqual(self.cache.hits, 0)

    def test_same_block_is_a_hit(self):
        self.memory.write_word(0x104, 7)
        self.cache.read(0x100)
        self.assertEqual(self.cache.read(0x104), 7)
        self.assertEqual(self.cache.hits, 1)

    def test_conflict_replaces_line(self):
        self.memory.write_word(0x000, 1)
        self.memory.write_word(0x100, 2)
        self.cache.read(0x000)
        self.assertEqual(self.cache.read(0x100), 2)
        self.assertEqual(self.cache.read(0x000), 1)
        self.assertEqual(self.cache.misses, 3)

    def test_write_through(self):
        self.cache.read(0x200)
        self.cache.write(0x200, 99)
        self.assertEqual(self.memory.read_word(0x200), 99)
        self.assertEqual(self.cache.read(0x200), 99)

    def test_unaligned_address(self):
        with self.assertRaises(ValueError):
            self.cache.read(0x101)

    def test_bus_only_caches_ram(self):
        bus = Bus(self.memory, self.cache)
        bus.read(0x100)
        bus.read(VRAM_START)
        self.assertEqual(self.cache.misses, 1)


if __name__ == "__main__":
    unittest.main()
