import sys
import unittest
from datetime import date, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trip import Trip


def make_trip(**overrides):
    defaults = dict(
        origin="Bengaluru",
        destination="Sringeri",
        travel_date=date(2026, 12, 25),
        departure=time(21, 30),
        arrival=time(5, 30),
        boarding_point="Majestic",
        operator="KSRTC",
        seat="L7",
        buffer_minutes=60,
    )
    defaults.update(overrides)
    return Trip(**defaults)


class TripTests(unittest.TestCase):
    def test_overnight_arrival_rolls_to_next_day(self):
        trip = make_trip()
        self.assertEqual(trip.arrival_dt.day, 26)
        self.assertEqual(trip.summary()["duration"], "8h 00m")

    def test_same_day_trip_does_not_roll(self):
        trip = make_trip(departure=time(6, 0), arrival=time(14, 0))
        self.assertEqual(trip.arrival_dt.day, 25)
        self.assertEqual(trip.summary()["duration"], "8h 00m")

    def test_leave_by_uses_buffer(self):
        trip = make_trip(buffer_minutes=45)
        self.assertEqual(trip.leave_by_dt.hour, 20)
        self.assertEqual(trip.leave_by_dt.minute, 45)

    def test_ics_contains_event(self):
        ics = make_trip().to_ics()
        self.assertIn("BEGIN:VEVENT", ics)
        self.assertIn("DTSTART:20261225T213000", ics)
        self.assertIn("DTEND:20261226T053000", ics)
        self.assertIn("LOCATION:Majestic", ics)


if __name__ == "__main__":
    unittest.main()


class SaveTripTests(unittest.TestCase):
    def test_save_and_load_round_trip(self):
        import tempfile, os
        from trip import load_trips, save_trip
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "trips.json")
            self.assertEqual(save_trip(path, make_trip().summary()), 1)
            self.assertEqual(save_trip(path, make_trip().summary()), 2)
            trips = load_trips(path)
            self.assertEqual(len(trips), 2)
            self.assertEqual(trips[0]["route"], "Bengaluru -> Sringeri")
