import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import database
import generator
import preferences
import seed_weapart
import thumbnails
import vocabulary

with patch.dict(os.environ, DISCORD_TOKEN="offline", DISCORD_GUILD_ID="1"):
    import main


class WeabotTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db_path = patch.object(database, "DB_PATH", Path(tmp.name) / "test.db")
        db_path.start()
        self.addCleanup(db_path.stop)
        self.assertTrue(seed_weapart.seed())
        generator.reload_cache()

    def test_seed(self):
        self.assertFalse(vocabulary.add_word("classic", "prefix", " wea "))
        self.assertTrue(vocabulary.update_weight("classic", "prefix", "Wea", 77))
        self.assertTrue(vocabulary.remove_word("classic", "prefix", "Water"))
        preferences.toggle(42, "lewd")
        self.assertFalse(seed_weapart.seed())
        words = vocabulary.get_words("classic", "prefix")
        self.assertEqual(words["Wea"], 77)
        self.assertNotIn("Water", words)
        self.assertEqual(preferences.get_mask(42), 15)

    def test_pools(self):
        for mask in range(1, 32):
            selected = preferences.selection(mask)
            expected = {p for p, bit in preferences.BITS.items() if mask & bit}
            for choices, words in selected.values():
                self.assertEqual(set(choices[0]), expected)
                self.assertEqual(choices[1][-1], sum(generator.SHARES[p] for p in expected))
            generator.generate_parts(selected)
        self.assertEqual(thumbnails.weights("Drone", "mart")[-3:], [50, 50, 1])
        self.assertEqual(thumbnails.weights("Wea", "sel")[-1], 100)

    async def test_commands(self):
        commands = main.tree.get_commands(guild=main.GUILD)
        self.assertEqual({c.name for c in commands}, {"ping", "weapart", "pools"})
        user = Mock()
        user.user.id = 42
        send = user.response.send_message = AsyncMock()
        for pool in ("community", "limbus", "lewd", "meme", "classic"):
            await main.pools.callback(user, pool)
        self.assertTrue(send.call_args.kwargs["ephemeral"])
        self.assertEqual(preferences.get_mask(42), 1)
        self.assertEqual(preferences.get_mask(43), 31)
        await main.weapart.callback(user, 50)
        embed = send.call_args.kwargs["embed"]
        self.assertEqual(len(embed.description.splitlines()), 50)
        self.assertTrue(embed.thumbnail.url)
        self.assertEqual(embed.footer.text, "SFW")
        self.assertEqual(preferences.toggle(42, "reset"), 31)


if __name__ == "__main__":
    unittest.main()
