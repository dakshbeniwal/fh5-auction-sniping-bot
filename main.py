"""
Refactored, faster Forza Horizon 5 Auction House sniper (main variant).

Highlights:
- Minimal logs: prints only "Car found", "Purchase Success", "Purchase Fail" by default.
- Automatically handles the post-buy "Collect Car" popup and returns to AH.
- 16:9 aspect-ratio guard by default; can be bypassed with a flag.
- Single persistent mss() instance for fast pixel reads.
- CLI options: count, wait, delay, debug, monitor index, width/height overrides, focus/aspect guards.

Notes:
- Windows-only (pywin32) and Forza window should be focused unless bypassed.
- Pixel colors and ratios are brittle; use default HUD scale/brightness and English language.
"""

import sys
import time
import argparse
import random
from typing import Tuple

try:
    from pynput.keyboard import Key, Controller
    from win32gui import GetWindowText, GetForegroundWindow
    from win32api import GetSystemMetrics
    import mss
except Exception as e:
    # Minimal error message; no noisy logs otherwise
    print(f"Missing dependency or unsupported platform: {e}")
    sys.exit(1)


class PixelSampler:
    def __init__(self, monitor_index: int = 1):
        self.sct = mss.mss()
        self.monitor_index = monitor_index

    def color(self, x: int, y: int) -> Tuple[int, int, int]:
        pic = self.sct.grab({
            'mon': self.monitor_index,
            'top': y,
            'left': x,
            'width': 1,
            'height': 1,
        })
        return pic.pixel(0, 0)


def approx_aspect_equal(w: int, h: int, target_w: int, target_h: int, tol: float = 0.02) -> bool:
    return abs((w / h) - (target_w / target_h)) <= tol


def main():
    parser = argparse.ArgumentParser(description="Forza Horizon 5 Auction House sniper (main)")
    parser.add_argument("-c", "--count", type=int, default=999, help="number of successful purchases before exiting")
    parser.add_argument("-w", "--wait", type=float, default=10, help="seconds to wait before starting")
    parser.add_argument("-d", "--delay", type=float, default=0, help="seconds to wait after a successful purchase")
    parser.add_argument("--debug", action="store_true", help="enable debug prints")
    parser.add_argument("--monitor-index", type=int, default=1, help="monitor index for pixel sampling (1=primary)")
    parser.add_argument("--width", type=int, help="override monitor width in pixels for coordinate scaling")
    parser.add_argument("--height", type=int, help="override monitor height in pixels for coordinate scaling")
    parser.add_argument("--force-aspect", action="store_true", help="bypass 16:9 aspect ratio guard")
    parser.add_argument("--no-focus-check", action="store_true", help="do not wait for Forza window focus before starting")
    parser.add_argument("--idle-jitter-min", type=float, default=0.0, help="min seconds for idle jitter (0 disables jitter)")
    parser.add_argument("--idle-jitter-max", type=float, default=0.0, help="max seconds for idle jitter (0 disables jitter)")
    args = parser.parse_args()

    # Optional startup wait (lets you alt-tab back to the game)
    if args.wait > 0:
        time.sleep(args.wait)

    def dprint(msg: str):
        if args.debug:
            print(msg)

    # Guard: require FH5 focused unless bypassed
    if not args.no_focus_check:
        while True:
            if GetWindowText(GetForegroundWindow()) == "Forza Horizon 5":
                break
            time.sleep(0.25)

    # Monitor dimensions: use overrides if provided, else query system
    monitor_width = args.width if args.width else GetSystemMetrics(0)
    monitor_height = args.height if args.height else GetSystemMetrics(1)

    # Guard: require ~16:9 aspect ratio (per original script/readme constraints)
    if not args.force_aspect and not approx_aspect_equal(monitor_width, monitor_height, 16, 9):
        print("Unsupported aspect ratio. This bot currently supports 16:9 only. Use --force-aspect to bypass.")
        sys.exit(2)

    # Coordinates (scaled by resolution), derived from original script
    ahsearchx = int(0.171875 * monitor_width)
    ahsearchy = int(0.2305555556 * monitor_height)
    sconfirmx = int(0.3171875 * monitor_width)
    sconfirmy = int(0.677777778 * monitor_height)
    Rear_Windowx = int(0.2140625 * monitor_width)
    Rear_Windowy = int(0.159259259 * monitor_height)
    carx = int(0.515625 * monitor_width)
    cary = int(0.213888889 * monitor_height)
    pxx = int(0.4546875 * monitor_width)
    pxy = int(0.216666667 * monitor_height)
    David_Josephx = int(0.4546875 * monitor_width)
    David_Josephy = int(0.216666667 * monitor_height)
    BuyoutOptionx = int(0.329166667 * monitor_width)
    BuyoutOptiony = int(0.492592593 * monitor_height)
    Budget_Shaedenx = int(0.3265625 * monitor_width)
    Budget_Shaedeny = int(0.52962963 * monitor_height)
    buyoutoutcomex = int(0.33489583333 * monitor_width)
    buyoutoutcomey = int(0.40925925925 * monitor_height)
    buyoutx = int(0.3328125 * monitor_width)
    buyouty = int(0.42592592592 * monitor_height)
    buyoutfailedx = int(0.33020833333 * monitor_width)
    buyoutfailedy = int(0.49259259259 * monitor_height)

    collectcar1x = int(0.32291666666 * monitor_width)  # retained but unused
    collectcar1y = int(0.46481481481 * monitor_height)
    collectcarx = int(0.328645833 * monitor_width)
    collectcary = int(0.490740741 * monitor_height)
    carcollectedx = int(0.3296875 * monitor_width)
    carcollectedy = int(0.47685185185 * monitor_height)
    sellerdetailsx = int(0.327604167 * monitor_width)
    sellerdetailsy = int(0.489814815 * monitor_height)
    sellerdetails2x = int(0.327604167 * monitor_width)
    sellerdetails2y = int(0.514814815 * monitor_height)

    collectcar2x = int(0.31818181818 * monitor_width)
    collectcar2y = int(0.46666666666 * monitor_height)
    sellerdetails3x = int(0.31818181818 * monitor_width)
    sellerdetails3y = int(0.46666666666 * monitor_height)
    BuyoutOption2x = int(0.32916666666 * monitor_width)
    BuyoutOption2y = int(0.47592592592 * monitor_height)
    auctionoptionsx = int(0.32864583333 * monitor_width)
    auctionoptionsy = int(0.3537037037 * monitor_height)
    auctionoptions1x = int(0.33020833333 * monitor_width)
    auctionoptions1y = int(0.41944444444 * monitor_height)

    searchloadingx = int(0.4703125 * monitor_width)
    searchloadingy = int(0.52962962963 * monitor_height)

    buyoutoutcomecheckx = int(0.33020833333 * monitor_width)
    buyoutoutcomechecky = int(0.47685185185 * monitor_height)

    # Colors (as in original)
    C_HIGHLIGHT = (255, 0, 134)
    C_PANEL = (52, 23, 53)
    C_LOADER = (247, 247, 247)
    C_REARWINDOW = (255, 222, 57)

    sampler = PixelSampler(monitor_index=args.monitor_index)
    kb = Controller()
    key_y = "y"

    def get(x: int, y: int) -> Tuple[int, int, int]:
        return sampler.color(x, y)

    def press(key):
        kb.press(key)
        kb.release(key)

    def idle_sleep(default_seconds: float):
        # Fastest default: no jitter unless enabled
        if args.idle_jitter_max and args.idle_jitter_max > 0:
            lo = max(0.0, args.idle_jitter_min or 0.0)
            hi = max(lo, args.idle_jitter_max)
            time.sleep(random.uniform(lo, hi))
        else:
            if default_seconds > 0:
                time.sleep(default_seconds)

    successes = 0

    # Main loop
    while successes < args.count:
        # Wait for the AH "search" affordance to be highlighted, then enter AH
        dprint("Waiting for AH search highlight")
        while get(ahsearchx, ahsearchy) != C_HIGHLIGHT:
            idle_sleep(0.01)
        press(Key.enter)
        dprint("Entered Auction House search menu")

        # Wait for the search form to load
        dprint("Waiting for search form to load")
        while get(searchloadingx, searchloadingy) != C_LOADER:
            idle_sleep(0.01)

        # When search-confirm highlight appears, press Enter to execute the search
        dprint("Waiting for search confirm highlight")
        while get(sconfirmx, sconfirmy) != C_HIGHLIGHT:
            idle_sleep(0.01)
        press(Key.enter)
        dprint("Executed search")

        # Wait until we're on the results listing view
        dprint("Waiting for results list view")
        while get(Rear_Windowx, Rear_Windowy) != C_REARWINDOW:
            idle_sleep(0.01)

        # Check if a car is available
        if get(carx, cary) == C_PANEL:
            # Optionally wait for listing details to finish loading
            if get(pxx, pxy) == C_LOADER:
                dprint("Waiting for listing details to load")
                while get(David_Josephx, David_Josephy) == C_LOADER:
                    idle_sleep(0.005)

            # Car detected
            print("Car found")

            # Open auction options and navigate to Buy-out
            press(key_y)

            # Determine which buyout option position is active
            if get(auctionoptionsx, auctionoptionsy) == C_PANEL:
                bx, by = BuyoutOption2x, BuyoutOption2y
            elif get(auctionoptions1x, auctionoptions1y) == C_PANEL:
                bx, by = BuyoutOptionx, BuyoutOptiony
            else:
                # Fallback to default position
                bx, by = BuyoutOptionx, BuyoutOptiony

            # Move selection down until Buy-out is highlighted
            while get(bx, by) != C_HIGHLIGHT:
                press(Key.down)
                time.sleep(0.02)

            # Select Buy-out
            press(Key.enter)
            time.sleep(0.25)

            # Confirm buy if confirm button is highlighted
            if get(Budget_Shaedenx, Budget_Shaedeny) == C_HIGHLIGHT:
                press(Key.enter)

            # Wait for outcome dialog and determine result
            # 1) Wait for outcome popup to appear then settle
            while get(buyoutoutcomex, buyoutoutcomey) != C_PANEL:
                idle_sleep(0.01)
            while get(buyoutoutcomex, buyoutoutcomey) == C_PANEL:
                idle_sleep(0.01)
            # 2) Ensure outcome content is visible
            while get(buyoutoutcomecheckx, buyoutoutcomechecky) != C_PANEL:
                idle_sleep(0.01)

            if get(buyoutx, buyouty) == C_PANEL:
                print("Purchase Success")
                # Dismiss success screen
                press(Key.enter)
                # Wait for Collect Car to be selected (supports multiple positions)
                dprint("Waiting for Collect Car selection")
                while True:
                    sel = (
                        get(collectcarx, collectcary),
                        get(collectcar1x, collectcar1y),
                        get(collectcar2x, collectcar2y),
                    )
                    if C_HIGHLIGHT in sel:
                        break
                    idle_sleep(0.01)

                # Press Enter to collect the car; repeat while still selected
                dprint("Collecting car")
                press(Key.enter)
                idle_sleep(0.5)
                while True:
                    sel2 = (
                        get(collectcarx, collectcary),
                        get(collectcar1x, collectcar1y),
                        get(collectcar2x, collectcar2y),
                    )
                    if C_HIGHLIGHT not in sel2:
                        break
                    press(Key.enter)
                    idle_sleep(0.05)

                # Wait until car is confirmed collected
                dprint("Waiting for car collected confirmation")
                while get(carcollectedx, carcollectedy) != C_PANEL:
                    idle_sleep(0.01)

                # Acknowledge
                press(Key.enter)

                successes += 1
                if successes < args.count and args.delay > 0:
                    time.sleep(args.delay)
            else:
                # Optionally check explicit failure pixel
                # if get(buyoutfailedx, buyoutfailedy) == C_PANEL:
                print("Purchase Fail")

            # Back out to AH and continue loop
            press(Key.esc)
            idle_sleep(0.2)
        else:
            # No car available; return to start quickly
            press(Key.esc)
            idle_sleep(0.1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Silent exit on Ctrl+C
        pass
