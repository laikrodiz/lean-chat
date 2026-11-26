import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HELPER = Path(__file__).resolve().parents[1] / "scripts" / "room.py"


class CouncilTest(unittest.TestCase):
    def test_repeated_seats_vote_on_exact_proposal(self):
        with tempfile.TemporaryDirectory() as tmp:
            def call(*args, ok=True):
                result = subprocess.run([sys.executable, str(HELPER), *args], text=True,
                                        capture_output=True, env=dict(os.environ, TMPDIR=tmp))
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stdout.strip()

            # Unknown reasoning stays absent. Interleaved seats count per model.
            sol, opus = "Sol 6.2", "Opus 5.5 High"
            room = call("new", "Keep <tags>?", sol, opus, sol, opus)
            seats = [sol + " Alpha", opus + " Alpha", sol + " Beta", opus + " Beta"]
            self.assertIn("Seats: " + ", ".join(seats), call("read", room))
            call("say", room, opus, "unassigned", ok=False)
            for seat in seats:
                call("say", room, seat, "Use <labels>.")
            call("propose", room, seats[0], "0", "Use two spots.")
            for seat in seats[:-1]:
                self.assertIn("OPEN", call("agree", room, seat, "1"))
            call("agree", room, seats[0], "1", ok=False)
            self.assertIn("UNANIMOUS", call("agree", room, seats[-1], "1"))
            page = call("html", room)
            for seat in seats:
                self.assertIn(f"<b>{seat}</b>", page)
                self.assertIn(f"{seat} approved v1", page)
            self.assertIn("Keep &lt;tags&gt;?", page)
            self.assertIn("<details><summary>Conversation", page)
            before, transcript = page.split("<details>")
            self.assertNotIn("Use two spots.", before)
            self.assertNotIn("<h3>", before)
            self.assertIn("Use two spots.", transcript)
            self.assertIn("UNANIMOUS v1", call("read", room))

            stopped = call("new", "Keep <tags>?", sol, opus)
            call("stop", stopped, "Opus could not join.")
            self.assertIn("UNRESOLVED", call("read", stopped))
            before, transcript = call("html", stopped).split("<details>")
            self.assertNotIn("No unanimous decision.", before)
            self.assertIn("Opus could not join.", transcript)
