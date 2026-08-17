# Alarm Clock CLI

A simple, one-shot alarm clock as a Python command-line application.
Standard library only — **no dependencies, nothing to install.**

Built as a time-boxed exercise: small, readable, and fully tested on its core logic.

## Requirements

- Python 3.7+ (uses `datetime.fromisoformat`)
- No third-party packages

## Usage

All commands are run with `python3 alarm.py <command>`.

| Command | Description |
|---|---|
| `add HH:MM [--label TEXT]` | Schedule an alarm. Optional message. |
| `list` | Show all scheduled alarms. |
| `remove <id>` | Delete an alarm by its id. |
| `run` | Watch and ring alarms as they come due. |

### Examples

```bash
# Schedule alarms (24-hour time)
python3 alarm.py add 07:30 --label "standup"
python3 alarm.py add 23:59

# See what's scheduled
python3 alarm.py list

# Remove one by id
python3 alarm.py remove 1

# Start watching — rings alarms as their time arrives
python3 alarm.py run
```

## How it works

- **Time format:** 24-hour `HH:MM`. Hours `0–23`, minutes `0–59`
  (e.g. `07:30`, `15:45`, `23:59`, `00:00`). Invalid input gives a clear
  error message and a non-zero exit code — never a traceback.
- **Today vs. tomorrow:** if the time is still ahead today, the alarm is
  scheduled for today; if it has already passed, it's scheduled for tomorrow.
- **One-shot:** an alarm is removed automatically once it rings.
- **Ringing:** a terminal bell plus a clear banner printed to the screen.
- **Storage:** alarms are saved in `alarms.json` next to the script, so they
  persist between separate commands.

### Two terminals work together

`run` re-reads `alarms.json` while it waits, so you can add an alarm from a
second terminal and the already-running `run` picks it up automatically —
no restart needed.

```bash
# Terminal 1
python3 alarm.py run

# Terminal 2 (any time later)
python3 alarm.py add 08:00 --label "coffee"   # Terminal 1 picks it up
```

Press `Ctrl-C` to stop `run` cleanly.

## Running the tests

The core time logic is kept separate from the waiting/ringing logic so it
can be unit-tested directly.

```bash
python3 -m unittest test_alarm
```

Covers: alarm later today, time already passed (rollover to tomorrow),
midnight `00:00` rollover, boundary times (`00:00`, `23:59`), invalid minutes
(`15:60`, `15:61`), invalid hour (`24:00`), bad formats, and due-alarm
detection.

## Scope note

This is **version 1**, deliberately kept to the agreed scope for the time box.
The following are intentionally **left for the next version:**

- Snooze support
- Recurring / daily alarms
- Timezone and DST handling
- Real audio playback (sound files instead of the terminal bell)
- Background / daemon mode (so alarms fire without a terminal open)
- File-locking to fully harden concurrent writes from multiple terminals

The current version covers the agreed core: add, list, remove, and a
one-shot `run` that rings on time and picks up newly added alarms.
