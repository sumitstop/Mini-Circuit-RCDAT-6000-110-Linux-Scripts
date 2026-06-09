#!/usr/bin/env python3
import time
from rcdat_hid2 import RCDAT

def main():
    dev = RCDAT()

    sn = dev.get_serial()
    print("Serial Number:", sn)

    mn = dev.get_model()
    print("Model:", mn)

    r = dev.set_attenuation(32.75)
    if r == "":
        print("Set Response: OK")
    else:
        print("Set Error:", r)

    time.sleep(0.05)

    a = dev.get_attenuation()
    print("Current Attenuation:", a)

    dev.close()

if __name__ == "__main__":
    main()

