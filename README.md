# Bengaluru–Sringeri Bus Travel Helper

A small, dependency-free Python tool for people who travel overnight by bus
between Bengaluru and Sringeri. It turns the details from your own booking
confirmation into a clear trip plan: when to leave for the boarding point,
what to pack, and a calendar file you can add to your phone.

It does not scrape booking sites or store your data anywhere. Everything
runs locally, from details you type in yourself.

## Why this route?

Sringeri is a temple town in the Western Ghats, and many travellers reach it
on overnight buses from Bengaluru, arriving early in the morning. The tricky
parts are rarely the bus itself — they are getting to the right boarding
point on time at night, remembering everything for an early-morning arrival,
and keeping the return trip straight. This tool covers those.

## Quick start

Requires Python 3.10+. No packages to install.

```bash
python3 src/trip.py plan \
  --from Bengaluru --to Sringeri \
  --date 2026-12-25 --departure 21:30 --arrival 05:30 \
  --boarding "Majestic" --operator "KSRTC" \
  --seat "L7" --buffer-minutes 60
```

That prints a trip summary, the time to leave for the boarding point, and a
packing checklist. Add `--ics trip.ics` to also write a calendar file, and
`--json` for machine-readable output.

## Features

- **Leave-by time** — departure minus your chosen buffer, so a late-night
  boarding point is never a scramble.
- **Overnight aware** — an arrival time earlier than departure is treated as
  the next morning, and journey duration is calculated correctly.
- **Checklist** — a sensible default list for overnight bus travel and an
  early temple-town arrival (ID, booking SMS, water, light jacket, charger,
  toiletries, change of clothes).
- **Calendar export** — writes a standard `.ics` file for the journey.
- **JSON output** — for scripting or building a small front end on top.
- **Round trips** — plan the return journey in the same command with
  `--return-date`, `--return-departure` and `--return-arrival`.
- **Saved trips** — `--save trips.json` keeps a local history of your
  journeys; `python3 src/trip.py list --file trips.json` shows them in
  date order, handy for regular travellers.

## Run the tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome — especially route notes from regular
travellers (boarding points, typical durations, food stops), checklist
improvements, and translations. Please keep contributions based on your own
travel experience and do not add scraped data from booking platforms.

## Licence

MIT — see [LICENSE](LICENSE).
