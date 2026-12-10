"""Deterministic regressions for the countdown lifecycle without a display."""
import queue
import unittest
from unittest.mock import Mock, patch

from countdown_timer import CountdownTimer


class CountdownTests(unittest.TestCase):
    def setUp(self):
        self.clock = 100.0
        clock = patch("countdown_timer.current_time", side_effect=lambda: self.clock)
        clock.start()
        self.addCleanup(clock.stop)

        tray_available = patch("countdown_timer.TRAY_AVAILABLE", True)
        tray_available.start()
        self.addCleanup(tray_available.stop)

        self.timer = CountdownTimer.__new__(CountdownTimer)
        self.timer.root = Mock()
        self.timer.root.after.return_value = "after-1"
        for name in ("start_button", "stop_button", "countdown_label", "status_label"):
            setattr(self.timer, name, Mock())
        self.timer.hours_var, self.timer.minutes_var, self.timer.seconds_var = (
            Mock(get=Mock(return_value=value)) for value in ("0", "0", "10")
        )
        self.timer.is_running = self.timer.is_paused = False
        self.timer.is_quitting = self.timer.is_minimized_to_tray = False
        self.timer.tray_icon = None
        self.timer.tray_ready = False
        self.timer.remaining_duration = self.timer.remaining_seconds = 0
        self.timer.end_time = self.timer.timer_after_id = None
        self.timer.ui_queue = queue.Queue()
        self.timer.show_notification = Mock()
        self.timer.show_window = Mock()

    def test_pause_resume_preserves_fractional_remaining_time(self):
        self.timer.toggle_countdown()
        self.clock = 103.25
        self.timer.toggle_countdown()
        self.assertAlmostEqual(self.timer.remaining_duration, 6.75)
        self.assertIsNone(self.timer.end_time)
        self.timer.root.after_cancel.assert_called_once_with("after-1")
        self.clock = 150.0
        self.timer.toggle_countdown()
        self.assertAlmostEqual(self.timer.end_time, 156.75)

    def test_start_after_stop_uses_changed_input(self):
        self.timer.toggle_countdown()
        self.clock = 103.25
        self.timer.stop_countdown()
        self.timer.seconds_var.get.return_value = "20"
        self.timer.toggle_countdown()
        self.assertAlmostEqual(self.timer.end_time, 123.25)

    def test_reset_cancels_callback_and_clears_deadline(self):
        self.timer.toggle_countdown()
        self.timer.reset_countdown()
        self.assertIsNone(self.timer.end_time)
        self.assertFalse(self.timer.is_running)
        self.timer.root.after_cancel.assert_called_once_with("after-1")

    def test_pause_after_deadline_cancels_old_callback(self):
        self.timer.toggle_countdown()
        self.clock = 111.0
        self.timer.toggle_countdown()
        self.timer.root.after_cancel.assert_called_once_with("after-1")
        self.assertFalse(self.timer.is_running)
        self.assertEqual(self.timer.remaining_seconds, 0)
        self.timer.show_notification.assert_called_once_with()

    def test_delayed_tick_finishes_once(self):
        self.timer.toggle_countdown()
        self.clock = 300.0
        self.timer.countdown_tick()
        self.timer.countdown_tick()
        self.timer.show_notification.assert_called_once_with()

    def test_invalid_time_does_not_start(self):
        self.timer.minutes_var.get.return_value = "60"
        with patch("countdown_timer.messagebox.showerror") as showerror:
            self.timer.toggle_countdown()
        showerror.assert_called_once()
        self.timer.root.after.assert_not_called()
        self.assertFalse(self.timer.is_running)

    def test_broken_tray_does_not_interrupt_timer(self):
        class BrokenIcon:
            @property
            def title(self):
                return ""

            @title.setter
            def title(self, value):
                raise RuntimeError("tray backend failed")

        self.timer.tray_icon = BrokenIcon()
        self.timer.tray_ready = self.timer.is_minimized_to_tray = True
        self.timer.toggle_countdown()
        self.timer.show_window.assert_called_once()
        self.assertFalse(self.timer.tray_ready)
        self.timer.root.after.assert_called_once()
        self.clock = 111.0
        self.timer.countdown_tick()
        self.timer.show_notification.assert_called_once_with()

    def test_queue_keeps_polling_after_broken_optional_callback(self):
        self.timer.ui_queue.put(Mock(side_effect=RuntimeError("tray callback failed")))
        healthy_callback = Mock()
        self.timer.ui_queue.put(healthy_callback)
        self.timer.process_ui_queue()
        healthy_callback.assert_called_once_with()
        self.timer.root.report_callback_exception.assert_called_once()
        self.timer.root.after.assert_called_once_with(100, self.timer.process_ui_queue)


if __name__ == "__main__":
    unittest.main()
