import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import content_kit as kit


def talk(*pairs):
    """Words from (text, start, end) rows, with the lines the kit would make of them."""
    words = [{"i": i, "w": w, "s": s, "e": e} for i, (w, s, e) in enumerate(pairs)]
    return {"duration": pairs[-1][2] + 1.0, "words": words, "lines": kit.build_lines(words)}


SAMPLE = talk(("I", 0.0, 0.2), ("bake", 0.25, 0.6), ("bread.", 0.65, 1.1),
              ("Um", 3.0, 3.3), ("again.", 3.35, 3.9),
              ("Come", 5.0, 5.3), ("and", 5.35, 5.5), ("try", 5.55, 5.8), ("one", 7.0, 7.3), ("today.", 7.35, 7.9))


class LinesAndKeepTests(unittest.TestCase):
    def test_a_sentence_end_or_a_long_pause_starts_a_new_line(self):
        self.assertEqual([line["text"] for line in SAMPLE["lines"]],
                         ["I bake bread.", "Um again.", "Come and try", "one today."])

    def test_keep_takes_line_numbers_runs_and_times(self):
        self.assertEqual(kit.keep_ranges(["1", "3-4"], SAMPLE), [(0, 2), (5, 9)])
        self.assertEqual(kit.keep_ranges([{"s": 2.9, "e": 4.0}], SAMPLE), [(3, 4)])

    def test_a_line_that_is_not_there_is_refused(self):
        with self.assertRaises(kit.KitError):
            kit.keep_ranges(["9"], SAMPLE)
        with self.assertRaises(kit.KitError):
            kit.keep_ranges(["first line"], SAMPLE)

    def test_words_said_twice_close_together_are_named_once(self):
        def spoken(text, start=0.0):
            return [(w, start + i * 0.4, start + i * 0.4 + 0.3) for i, w in enumerate(text.split())]
        restart = talk(*spoken("The door seal costs. The door seal costs forty dirhams."))
        self.assertEqual(kit.repeats(restart["words"]), [(0.0, 1.6, "The door seal")])
        far_apart = talk(*spoken("The door seal costs forty."), *spoken("The door seal is cheap.", 60.0))
        self.assertEqual(kit.repeats(far_apart["words"]), [])
        self.assertEqual(kit.repeats(SAMPLE["words"]), [])
        self.assertEqual(kit.repeats([]), [])


class PieceTests(unittest.TestCase):
    def test_a_piece_never_reaches_into_a_word_that_was_not_kept(self):
        data = talk(("no", 0.0, 0.5), ("yes", 0.52, 1.0), ("no", 1.02, 1.5))
        piece = kit.pieces_for([(1, 1)], data, True, kit.MAX_PAUSE)[0]
        self.assertGreaterEqual(piece["s"], 0.5)
        self.assertLessEqual(piece["e"], 1.02)

    def test_a_long_pause_inside_a_kept_run_is_cut(self):
        pieces = kit.pieces_for(kit.keep_ranges(["3-4"], SAMPLE), SAMPLE, True, kit.MAX_PAUSE)
        self.assertEqual([(p["first"], p["last"]) for p in pieces], [(5, 7), (8, 9)])
        whole = kit.pieces_for(kit.keep_ranges(["3-4"], SAMPLE), SAMPLE, False, kit.MAX_PAUSE)
        self.assertEqual([(p["first"], p["last"]) for p in whole], [(5, 9)])

    def test_with_no_transcript_a_plan_is_cut_on_the_seconds_given(self):
        pieces = kit.timed_pieces([{"s": 2.0, "e": 5.5}, {"s": 8.0, "e": 99.0}], 10.0)
        self.assertEqual([(p["s"], p["e"]) for p in pieces], [(2.0, 5.5), (8.0, 10.0)])
        self.assertEqual(kit.build_cards(pieces, {"words": []}, 22, 4, {}), [])
        with self.assertRaises(kit.KitError):
            kit.timed_pieces(["3"], 10.0)
        with self.assertRaises(kit.KitError):
            kit.timed_pieces([{"s": 40.0, "e": 50.0}], 10.0)

    def test_the_order_of_the_plan_is_the_order_of_the_clip(self):
        pieces = kit.pieces_for(kit.keep_ranges(["4", "1"], SAMPLE), SAMPLE, True, kit.MAX_PAUSE)
        self.assertEqual([p["first"] for p in pieces], [8, 0])


class CardTests(unittest.TestCase):
    def cards(self, keep, **kwargs):
        pieces = kit.pieces_for(kit.keep_ranges(keep, SAMPLE), SAMPLE, True, kit.MAX_PAUSE)
        return pieces, kit.build_cards(pieces, SAMPLE, kwargs.get("chars", 22), kwargs.get("words", 4),
                                       kwargs.get("fixes", {}))

    def test_every_kept_word_is_on_a_card_and_no_other(self):
        _, cards = self.cards(["1", "3-4"])
        self.assertEqual(" ".join(c["text"] for c in cards), "I bake bread. Come and try one today.")

    def test_a_card_never_crosses_a_cut_and_cards_never_overlap(self):
        pieces, cards = self.cards(["1", "3-4"])
        joins, clock = [], 0.0
        for piece in pieces:
            clock += piece["e"] - piece["s"]
            joins.append(round(clock, 3))
        for card in cards:
            self.assertFalse(any(card["s"] < j - 0.001 and card["e"] > j + 0.001 for j in joins), card)
        for a, b in zip(cards, cards[1:]):
            self.assertLessEqual(a["e"], b["s"] + 0.001)

    def test_a_last_word_is_not_left_alone(self):
        data = talk(("could", 0.0, 0.2), ("not", 0.25, 0.4), ("find", 0.45, 0.6), ("fresh", 0.65, 0.8),
                    ("house.", 0.85, 1.2))
        pieces = kit.pieces_for([(0, 4)], data, True, kit.MAX_PAUSE)
        cards = kit.build_cards(pieces, data, 40, 4, {})
        self.assertEqual([c["text"] for c in cards], ["could not find", "fresh house."])

    def test_a_fix_changes_the_word_and_keeps_its_mark(self):
        _, cards = self.cards(["1"], fixes={"bread": "loaves"})
        self.assertEqual(cards[-1]["text"].split()[-1], "loaves.")


class FormatTests(unittest.TestCase):
    def test_caption_clock_and_colour(self):
        self.assertEqual(kit._ass_time(61.239), "0:01:01.24")
        self.assertEqual(kit._srt_time(3661.5), "01:01:01,500")
        self.assertEqual(kit._ass_colour("#FFE08A", "FFFFFF"), "&H008AE0FF")
        self.assertEqual(kit._ass_colour("not a colour", "FFFFFF"), "&H00FFFFFF")

    def test_loudness_numbers_are_read_from_ffmpeg_output(self):
        text = 'noise\n{\n "input_i" : "-23.1",\n "input_tp" : "-4.0",\n "input_lra" : "3.2",\n' \
               ' "input_thresh" : "-33.5",\n "target_offset" : "0.1"\n}\n'
        self.assertEqual(kit._loudnorm_numbers(text)["input_i"], "-23.1")
        self.assertIsNone(kit._loudnorm_numbers(text.replace("-23.1", "-inf")))
        self.assertIsNone(kit._loudnorm_numbers("nothing here"))


class LevelTests(unittest.TestCase):
    def facts(self, ffmpeg, whisper, filters=("subtitles", "zscale"), encoders=("libx264",)):
        names = {"-filters": set(filters), "-encoders": set(encoders)}
        with mock.patch.object(kit.shutil, "which", lambda tool: f"/bin/{tool}" if ffmpeg else None), \
                mock.patch.object(kit, "_ffmpeg_names", lambda flag: names[flag] if ffmpeg else set()), \
                mock.patch.object(kit, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, "ffmpeg version 9.9 x", "")), \
                mock.patch.object(kit.importlib.util, "find_spec", lambda name: object() if whisper else None), \
                mock.patch.object(kit, "_gpu", lambda: {"kind": "none", "name": ""}):
            return kit.system_facts(Path("."))

    def test_the_level_follows_what_is_installed(self):
        self.assertEqual(self.facts(False, False)["level"], 0)
        self.assertEqual(self.facts(False, True)["level"], 0)
        self.assertEqual(self.facts(True, False)["level"], 1)
        self.assertEqual(self.facts(True, True)["level"], 2)

    def test_a_missing_tool_comes_with_the_step_that_installs_it(self):
        steps = self.facts(False, False)["next_steps"]
        self.assertEqual([s["install"] for s in steps], ["ffmpeg", "faster-whisper"])
        self.assertTrue(all(s["how"] for s in steps))

    def test_an_ffmpeg_that_cannot_write_mp4_is_not_level_one(self):
        self.assertEqual(self.facts(True, True, encoders=())["level"], 0)

    def test_captions_that_cannot_be_drawn_are_said(self):
        notes = " ".join(self.facts(True, True, filters=("zscale",))["notes"])
        self.assertIn(".srt", notes)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg is not installed")
class EndToEndTests(unittest.TestCase):
    def test_a_plan_becomes_a_clip_that_passes_its_own_check(self):
        if "libx264" not in kit._ffmpeg_names("-encoders"):
            self.skipTest("this ffmpeg has no libx264")
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            made = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=9",
                 "-f", "lavfi", "-i", "sine=frequency=330:duration=9", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", str(work / "talk.mp4")], capture_output=True)
            self.assertEqual(made.returncode, 0, made.stderr)
            data = dict(SAMPLE, source="talk.mp4", duration=9.0)
            (work / "words.json").write_text(json.dumps(data), encoding="utf-8")
            (work / "plan.json").write_text(json.dumps({
                "source": "talk.mp4", "words": "words.json",
                "clips": [{"name": "Try one!", "shape": "9x16", "keep": ["3-4", "1"]}]}), encoding="utf-8")
            code = kit.main(["cut", str(work / "plan.json")])
            self.assertEqual(code, 0)
            clip = work / "out" / "Try-one.mp4"
            self.assertTrue(clip.is_file())
            facts = kit.probe(clip)
            self.assertEqual((facts["width"], facts["height"]), (1080, 1920))
            record = json.loads(clip.with_suffix(".cut.json").read_text(encoding="utf-8"))
            self.assertEqual(record["says"], "Come and try one today. I bake bread.")
            self.assertLess(abs(facts["duration"] - record["seconds"]), 0.25)
            self.assertTrue(clip.with_suffix(".srt").is_file())
            self.assertTrue(json.loads(clip.with_suffix(".check.json").read_text(encoding="utf-8"))["passed"])
            self.assertTrue((work / "talk.mp4").is_file())


if __name__ == "__main__":
    unittest.main()
