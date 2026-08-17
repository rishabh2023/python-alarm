#!/usr/bin/env python3
"""A simple one-shot alarm clock CLI (standard library only).

Subcommands:
    add HH:MM [--label TEXT]   Schedule an alarm.
    list                       Show scheduled alarms.
    remove <id>                Delete an alarm by id.
    run                        Wait and ring alarms as they come due.

Alarms are one-shot: once an alarm rings it is removed. Times are 24-hour
(HH:MM). A time still ahead today is scheduled for today; a time already
passed is scheduled for tomorrow.
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta

STORE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alarms.json")


# --- Pure logic (no I/O, no waiting) — kept separate so it is easy to test. ---

def parse_time(text):
    """Parse an 'HH:MM' 24-hour string into (hour, minute).

    Raises ValueError with a clear message on any invalid input.
    """
    if not isinstance(text, str) or ":" not in text:
        raise ValueError("Time must be in HH:MM format, e.g. 07:30 or 23:59")

    hh, _, mm = text.partition(":")
    if not (hh.isdigit() and mm.isdigit()):
        raise ValueError("Time must contain only digits, e.g. 07:30")

    hour, minute = int(hh), int(mm)
    if not 0 <= hour <= 23:
        raise ValueError("Hour must be between 0 and 23")
    if not 0 <= minute <= 59:
        raise ValueError("Minute must be between 0 and 59")
    return hour, minute


def next_occurrence(hour, minute, now):
    """Return the next datetime for the given hour/minute relative to now.

    If the time is still ahead today, schedule for today; otherwise tomorrow.
    """
    candidate = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if candidate <= now:
        candidate += timedelta(days=1)
    return candidate


# --- Storage helpers ---

def load_alarms():
    if not os.path.exists(STORE_PATH):
        return []
    try:
        with open(STORE_PATH) as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_alarms(alarms):
    with open(STORE_PATH, "w") as f:
        json.dump(alarms, f, indent=2)


def next_id(alarms):
    return max((a["id"] for a in alarms), default=0) + 1


# --- Commands ---

def cmd_add(args):
    try:
        hour, minute = parse_time(args.time)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    when = next_occurrence(hour, minute, datetime.now())
    alarms = load_alarms()
    alarm = {
        "id": next_id(alarms),
        "time": f"{hour:02d}:{minute:02d}",
        "label": args.label or "",
        "fire_at": when.isoformat(),
    }
    alarms.append(alarm)
    save_alarms(alarms)

    label = f" ({alarm['label']})" if alarm["label"] else ""
    print(f"Alarm #{alarm['id']} set for {alarm['time']}{label} "
          f"— rings {when:%Y-%m-%d %H:%M}")
    return 0


def cmd_list(args):
    alarms = load_alarms()
    if not alarms:
        print("No alarms scheduled.")
        return 0
    for a in alarms:
        label = f"  {a['label']}" if a["label"] else ""
        print(f"#{a['id']}  {a['time']}{label}")
    return 0


def cmd_remove(args):
    alarms = load_alarms()
    remaining = [a for a in alarms if a["id"] != args.id]
    if len(remaining) == len(alarms):
        print(f"Error: no alarm with id {args.id}", file=sys.stderr)
        return 1
    save_alarms(remaining)
    print(f"Removed alarm #{args.id}")
    return 0


def ring(alarm):
    label = f": {alarm['label']}" if alarm["label"] else ""
    banner = "=" * 40
    for _ in range(3):
        sys.stdout.write("\a")  # terminal bell
        sys.stdout.flush()
        time.sleep(0.3)
    print(banner, flush=True)
    print(f"  ⏰  ALARM #{alarm['id']} — {alarm['time']}{label}", flush=True)
    print(banner, flush=True)


def due_alarms(alarms, now):
    """Return alarms whose stored fire time is at or before now."""
    due = []
    for a in alarms:
        fire_at = datetime.fromisoformat(a["fire_at"])
        if fire_at <= now:
            due.append(a)
    return due


def cmd_run(args):
    print("Watching for alarms. New alarms added elsewhere are picked up "
          "automatically. Press Ctrl-C to stop.")
    try:
        while True:
            # Re-read the file every tick so alarms added from another
            # terminal are noticed without restarting.
            alarms = load_alarms()
            for alarm in due_alarms(alarms, datetime.now()):
                ring(alarm)
                # One-shot: remove from the store once it rings.
                current = load_alarms()
                save_alarms([a for a in current if a["id"] != alarm["id"]])
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0


def build_parser():
    parser = argparse.ArgumentParser(description="A simple one-shot alarm clock.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Schedule an alarm (HH:MM).")
    p_add.add_argument("time", help="Time in 24-hour HH:MM format, e.g. 07:30")
    p_add.add_argument("--label", help="Optional alarm message.")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List scheduled alarms.")
    p_list.set_defaults(func=cmd_list)

    p_remove = sub.add_parser("remove", help="Remove an alarm by id.")
    p_remove.add_argument("id", type=int, help="Alarm id to remove.")
    p_remove.set_defaults(func=cmd_remove)

    p_run = sub.add_parser("run", help="Wait and ring alarms as they come due.")
    p_run.set_defaults(func=cmd_run)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
