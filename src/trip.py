#!/usr/bin/env python3
"""Plan an overnight Bengaluru-Sringeri bus trip from your own booking details.

Dependency-free. Everything runs locally; no data leaves your machine.
"""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

DEFAULT_CHECKLIST = [
    "Government ID used for the booking",
    "Booking confirmation SMS or email (saved offline)",
    "Water bottle",
    "Light jacket or shawl (overnight buses get cold)",
    "Phone charger and power bank",
    "Toiletries and a change of clothes for the morning arrival",
    "Small cash for autos and early-morning tea",
    "Any medicines you take daily",
]


@dataclass
class Trip:
    origin: str
    destination: str
    travel_date: date
    departure: time
    arrival: time
    boarding_point: str = ""
    operator: str = ""
    seat: str = ""
    buffer_minutes: int = 60

    @property
    def departure_dt(self) -> datetime:
        return datetime.combine(self.travel_date, self.departure)

    @property
    def arrival_dt(self) -> datetime:
        arrival = datetime.combine(self.travel_date, self.arrival)
        if arrival <= self.departure_dt:  # overnight bus
            arrival += timedelta(days=1)
        return arrival

    @property
    def leave_by_dt(self) -> datetime:
        return self.departure_dt - timedelta(minutes=self.buffer_minutes)

    @property
    def duration(self) -> timedelta:
        return self.arrival_dt - self.departure_dt

    def summary(self) -> dict:
        hours, minutes = divmod(int(self.duration.total_seconds()) // 60, 60)
        return {
            "route": f"{self.origin} -> {self.destination}",
            "departure": self.departure_dt.isoformat(timespec="minutes"),
            "arrival": self.arrival_dt.isoformat(timespec="minutes"),
            "duration": f"{hours}h {minutes:02d}m",
            "leave_by": self.leave_by_dt.isoformat(timespec="minutes"),
            "boarding_point": self.boarding_point,
            "operator": self.operator,
            "seat": self.seat,
            "checklist": DEFAULT_CHECKLIST,
        }

    def to_ics(self) -> str:
        fmt = "%Y%m%dT%H%M%S"
        title = f"Bus: {self.origin} to {self.destination}"
        details = ", ".join(
            part
            for part in [
                f"Operator: {self.operator}" if self.operator else "",
                f"Seat: {self.seat}" if self.seat else "",
                f"Boarding: {self.boarding_point}" if self.boarding_point else "",
                f"Leave by: {self.leave_by_dt.strftime('%H:%M')}",
            ]
            if part
        )
        return "\r\n".join(
            [
                "BEGIN:VCALENDAR",
                "VERSION:2.0",
                "PRODID:-//bengaluru-sringeri-bus-helper//EN",
                "BEGIN:VEVENT",
                f"UID:{self.departure_dt.strftime(fmt)}-{self.origin}-{self.destination}@bus-helper",
                f"DTSTART:{self.departure_dt.strftime(fmt)}",
                f"DTEND:{self.arrival_dt.strftime(fmt)}",
                f"SUMMARY:{title}",
                f"DESCRIPTION:{details}",
                f"LOCATION:{self.boarding_point or self.origin}",
                "END:VEVENT",
                "END:VCALENDAR",
                "",
            ]
        )


def save_trip(path: str, summary: dict) -> int:
    """Append a trip summary to a JSON file, creating it if needed.

    Returns the total number of saved trips.
    """
    trips = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            trips = json.load(handle)
    trips.append(summary)
    trips.sort(key=lambda item: item["departure"])
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(trips, handle, indent=2)
    return len(trips)


def load_trips(path: str) -> list:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _parse_time(value: str) -> time:
    return datetime.strptime(value, "%H:%M").time()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan", help="Plan one trip")
    plan.add_argument("--from", dest="origin", default="Bengaluru")
    plan.add_argument("--to", dest="destination", default="Sringeri")
    plan.add_argument("--date", required=True, help="Departure date, YYYY-MM-DD")
    plan.add_argument("--departure", required=True, help="Departure time, HH:MM (24h)")
    plan.add_argument("--arrival", required=True, help="Arrival time, HH:MM (24h)")
    plan.add_argument("--boarding", default="", help="Boarding point")
    plan.add_argument("--operator", default="")
    plan.add_argument("--seat", default="")
    plan.add_argument("--buffer-minutes", type=int, default=60)
    plan.add_argument("--ics", help="Also write a calendar file to this path")
    plan.add_argument("--json", action="store_true", help="Print JSON instead of text")
    plan.add_argument("--save", metavar="FILE",
                      help="Append this trip to a JSON file of saved trips")
    plan.add_argument("--return-date", help="Return departure date, YYYY-MM-DD")
    plan.add_argument("--return-departure", help="Return departure time, HH:MM (24h)")
    plan.add_argument("--return-arrival", help="Return arrival time, HH:MM (24h)")
    plan.add_argument("--return-boarding", default="", help="Return boarding point")
    plan.add_argument("--return-seat", default="")
    listing = sub.add_parser("list", help="List saved trips")
    listing.add_argument("--file", required=True, help="JSON file written by --save")
    args = parser.parse_args()

    if args.command == "list":
        for item in load_trips(args.file):
            print(f"{item['departure'].replace('T', ' ')}  {item['route']}"
                  f"  ({item['duration']})  leave by {item['leave_by'][11:]}")
        return

    trip = Trip(
        origin=args.origin,
        destination=args.destination,
        travel_date=date.fromisoformat(args.date),
        departure=_parse_time(args.departure),
        arrival=_parse_time(args.arrival),
        boarding_point=args.boarding,
        operator=args.operator,
        seat=args.seat,
        buffer_minutes=args.buffer_minutes,
    )
    summary = trip.summary()

    return_trip = None
    if args.return_date and args.return_departure and args.return_arrival:
        return_trip = Trip(
            origin=args.destination,
            destination=args.origin,
            travel_date=date.fromisoformat(args.return_date),
            departure=_parse_time(args.return_departure),
            arrival=_parse_time(args.return_arrival),
            boarding_point=args.return_boarding,
            operator=args.operator,
            seat=args.return_seat,
            buffer_minutes=args.buffer_minutes,
        )
        summary["return"] = return_trip.summary()

    if args.save:
        count = save_trip(args.save, summary)
        if return_trip is not None:
            count = save_trip(args.save, return_trip.summary())
        summary["saved_trips_total"] = count

    if args.ics:
        with open(args.ics, "w", encoding="utf-8", newline="") as handle:
            handle.write(trip.to_ics())

    if args.json:
        print(json.dumps(summary, indent=2))
        return

    print(f"{summary['route']}")
    print(f"  Departs : {summary['departure'].replace('T', ' ')}"
          + (f" from {trip.boarding_point}" if trip.boarding_point else ""))
    print(f"  Arrives : {summary['arrival'].replace('T', ' ')}  ({summary['duration']})")
    if trip.operator or trip.seat:
        print(f"  Bus     : {trip.operator}  Seat: {trip.seat}".rstrip())
    print(f"  Leave by: {summary['leave_by'].replace('T', ' ')}"
          f"  ({trip.buffer_minutes} min before departure)")
    if return_trip is not None:
        ret = return_trip.summary()
        print(f"\nReturn: {ret['route']}")
        print(f"  Departs : {ret['departure'].replace('T', ' ')}"
              + (f" from {return_trip.boarding_point}" if return_trip.boarding_point else ""))
        print(f"  Arrives : {ret['arrival'].replace('T', ' ')}  ({ret['duration']})")
        print(f"  Leave by: {ret['leave_by'].replace('T', ' ')}")
    print("\nChecklist:")
    for item in DEFAULT_CHECKLIST:
        print(f"  [ ] {item}")
    if args.ics:
        print(f"\nCalendar file written to {args.ics}")


if __name__ == "__main__":
    main()
