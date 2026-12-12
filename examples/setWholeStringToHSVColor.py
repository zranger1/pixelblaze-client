#!/usr/bin/env python3
import argparse
from pixelblaze import *

if __name__ == "__main__":

    # Create the top-level parser.
    parser = argparse.ArgumentParser(prog='pbbTool')
    parser.add_argument("--ipAddress", required=True, help="The IP address of the Pixelblaze")
    parser.add_argument("--h", required=True, help="The Hue value to be sent to the Pixelblaze")
    parser.add_argument("--s", required=True, help="The Saturation value to be sent to the Pixelblaze")
    parser.add_argument("--v", required=True, help="The Value (a/k/a Brightness) value to be sent to the Pixelblaze")
    # Parse the command line.
    args = parser.parse_args()

    # Connect to the Pixelblaze and compile a pattern that sets all the LEDs on the string to a single HSV color.
    # The pattern is compiled on the Pixelblaze's own compiler, so it works on v2, v3 and v4 firmware.
    patternSource = "var h, s, v; export function hsvPickerHSV(_h, _s, _v) { h = _h; s = _s; v = _v; } export function render() { hsv(h, s, v); }"
    with Pixelblaze(args.ipAddress) as pb:
        patternBytecode = pb.compilePattern(patternSource)
        # Send the pattern and set the color picker to the (Hue, Saturation, Value) specified.
        pb.sendPatternToRenderer(patternBytecode, {"hsvPickerHSV": [args.h, args.s, args.v]})
