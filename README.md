# Forza-Horizon-5-Auction-House-Sniper (fast fork)

This is a fork of the original script: <add-original-repo-link-here>

Warning: This kind of automation may violate Forza’s policies. Use at your own risk.

### Display and color settings that affect detection

This bot relies on exact pixel colors. The following can shift colors and break detection:

- Blue light filters / Night Light (Windows) / f.lux / True Tone
- HDR enabled or non-standard color profiles (wide gamut modes)
- Unusual brightness/contrast/gamma settings
- Non-default HUD scaling or UI themes/language

Recommendations:
- Turn off blue light filters and HDR while running the bot.
- Use default HUD scaling, brightness, and standard color profile.
- Keep the game in English for the most predictable UI.

## What’s faster in this fork (non-technical)

- Minimal logs by default: only “Car found”, “Purchase Success”, “Purchase Fail”. Fewer prints = smoother on low-spec PCs.
- Automatically collects the car after a successful buy-out and returns to the Auction House.
- Fewer UI dependencies: removed overlay image for quicker startup.
- Smarter waits: tight polling where needed, tiny sleeps where idle to reduce CPU without slowing snipes.

## How it’s faster (technical)

- Uses a single persistent mss() instance for pixel reads (avoids repeated context creation).
- Avoids Tkinter updates during the loop in the fast variant (headless logic only).
- Minimal console I/O in the hot path. Printing is expensive; default mode prints only 3 events.
- Optional idle jitter to reduce CPU thrash while keeping near-peak responsiveness.

## Scripts

- Main entrypoint: `main.py` (fast variant).

## Requirements

- Windows OS (due to pywin32 and the game itself)
- Python 3.9+ recommended
- Packages:
  - Install using:

```
pip install -r requirements.txt
```

Tip for low-spec PCs: Minimal logging reduces CPU/io overhead, which can help stability and speed.

### Post-purchase flow

After a successful buy-out, the script:
- Dismisses the success dialog,
- Waits for “Collect Car” to be highlighted (supports multiple UI positions),
- Presses Enter to collect, waits for the “Car collected” confirmation, acknowledges it,
- Then backs out to the Auction House and continues.

## Running the script

1) Launch Forza Horizon 5 and focus the game window.
2) Ensure 16:9 display, default HUD scale/brightness (or use `--force-aspect`).
3) Run:

```
python main.py
```

By default, it:
- Waits 10 seconds (so you can alt-tab to the game),
- Runs until 999 successes (practically “infinite”),
- Prints only the three key events,
- Waits for the Forza window to be focused, and
- Enforces ~16:9 aspect ratio.

### Flags

- `-c, --count N` Number of successful purchases before exiting (default 999)
- `-w, --wait SEC` Startup wait before beginning (default 10)
- `-d, --delay SEC` Pause after each successful purchase (default 0)
- `--monitor-index I` Monitor index to sample pixels from (default 1)
- `--width W --height H` Override resolution for coordinate scaling
- `--force-aspect` Bypass 16:9 guard (not recommended; reliability may drop)
- `--no-focus-check` Start immediately without waiting for Forza to be focused
- `--debug` Enable debug prints (keeps logs minimal otherwise)
- `--idle-jitter-min S --idle-jitter-max S` Add tiny random sleeps in idle loops (e.g., 0.008–0.02) to reduce CPU

### Examples

Run fast with minimal logs:

```
python main.py
```

Stop after 3 successes, with a 2s pause between successes:

```
python main.py --count 3 --delay 2
```

Start after 8s on monitor 2, override scaling to 2560x1440:

```
python main.py --wait 8 --monitor-index 2 --width 2560 --height 1440
```

Add small idle jitter for lower CPU usage:

```
python main.py --idle-jitter-min 0.008 --idle-jitter-max 0.02
```

