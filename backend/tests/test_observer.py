import unittest

from app.patterns import AudioEngine, GameLoopSubject, GameObserver, UINotifier


class RecordingObserver(GameObserver):
    def __init__(self):
        self.notifications = []

    def on_frame_tick(self, frame, dt, state_snapshot):
        self.notifications.append((frame, dt, state_snapshot))


class TestGameLoopSubject(unittest.TestCase):
    def test_attach_deduplicates_and_detach_stops_notifications(self):
        subject = GameLoopSubject()
        observer = RecordingObserver()
        snapshot = {"wave": 2}

        subject.attach(observer)
        subject.attach(observer)
        subject.notify(10, 1 / 60, snapshot)
        subject.detach(observer)
        subject.notify(11, 1 / 60, snapshot)

        self.assertEqual(observer.notifications, [(10, 1 / 60, snapshot)])

    def test_ui_notifier_summarizes_frame_snapshot(self):
        notifier = UINotifier()

        notifier.on_frame_tick(
            12,
            1 / 60,
            {
                "wave": 3,
                "enemies": [{"id": "goblin_1"}],
                "player": {"state": "AttackingState"},
            },
        )

        self.assertEqual(
            notifier.last_summary,
            "Frame #12 | Wave 3 | Enemies: 1 | AttackingState",
        )


class TestAudioEngine(unittest.TestCase):
    def test_heartbeat_is_queued_each_120_frames_and_cues_are_consumed_once(self):
        audio = AudioEngine()
        audio.emit_cue("slash")

        audio.on_frame_tick(119, 1 / 60, {})
        self.assertEqual(audio.consume_cues(), ["slash"])
        self.assertEqual(audio.consume_cues(), [])

        audio.on_frame_tick(120, 1 / 60, {})
        self.assertEqual(audio.consume_cues(), ["heartbeat"])


if __name__ == "__main__":
    unittest.main()
