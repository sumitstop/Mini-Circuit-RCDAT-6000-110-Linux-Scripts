#!/usr/bin/env python3
import sys
import time
from rcdat_hid2 import RCDAT

def prompt_attenuation():
    """
    Ask the user to enter an attenuation value (0.00–110.00, in 0.25 dB steps),
    or 'q' to quit. Returns:
      • None if the user wants to quit
      • A valid float otherwise
    """
    while True:
        text = input("Enter attenuation (0.00–110.00 dB, or 'q' to quit): ").strip()
        if text.lower() in ('q', 'quit'):
            return None
        try:
            val = float(text)
        except ValueError:
            print("  ► Invalid input. Please enter a number (e.g. 12.75) or 'q'.")
            continue

        # Validate range
        if val < 0.0 or val > 110.0:
            print("  ► Out of range. Must be between 0.00 and 110.00 dB.")
            continue
        # Validate 0.25 dB steps
        if (val * 4) % 1 != 0:
            print("  ► Must be a multiple of 0.25 dB (e.g. 0.25, 1.00, 12.75).")
            continue

        return val

def main():
    print("Opening RCDAT‐6000‐110...")
    try:
        dev = RCDAT()
    except Exception as e:
        print(f"ERROR: Could not open device: {e}")
        sys.exit(1)

    sn = dev.get_serial()
    print("Serial Number:", sn)

    mn = dev.get_model()
    print("Model:       ", mn)
    print()

    while True:
        atn = prompt_attenuation()
        if atn is None:
            print("Exiting.")
            break

        # Set attenuation
        err = dev.set_attenuation(atn)
        if err == "":
            print(f"  ► Attenuation set to {atn:.2f} dB")
        else:
            print(f"  ► Error from device: {err}")
            # If it was a fatal error, you might choose to break here

        # Small delay before reading back
        time.sleep(0.05)

        cur = dev.get_attenuation()
        if cur == "":
            print("  ► Could not read back attenuation.")
        else:
            print(f"  ► Device reports current attenuation = {cur} dB")
        print()

    dev.close()

if __name__ == "__main__":
    main()

