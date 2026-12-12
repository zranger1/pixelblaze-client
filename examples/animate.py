#!/usr/bin/env python3
import argparse
import math
import time
from PIL import Image, ImageSequence
from pixelblaze import *

# A listener pattern that receives and displays the frames. It is compiled on the Pixelblaze's own
# compiler at run time, so the same source works on v2, v3 and v4 firmware.
patternSource = """
//  A buffer to contain the received pixels.
export var pixels = array(pixelCount);
export var frameNumber = -1;

//  Working storage to split out the frame components.
var _r = array(pixelCount), _g = array(pixelCount), _b = array(pixelCount);

// A render function to display the received pixels.
var currentFrame = -1;
export function beforeRender(delta) {
    //  Wait until it's time to display the next frame.
    if (currentFrame == frameNumber) return;
    currentFrame = frameNumber;
    //  Break apart the frame buffer into its RGB components. Each value is the 24-bit RGB number divided by 512.
    pixels.forEach((v, i, a) => {
        _r[i] = (v >> 7) & 0xff; _g[i] = (v << 1) & 0xff;  _b[i] = (v << 9) & 0xff;
    });
}

var matrixWidth = sqrt(pixelCount);
export function render2D(index, x, y) {
    var offset = trunc((trunc(y * matrixWidth) + x) * matrixWidth);
    rgb(_r[offset] / 255, _g[offset] / 255, _b[offset] / 255);
}
"""

if __name__ == "__main__":

    # Create the top-level parser.
    parser = argparse.ArgumentParser(prog='animate')
    parser.add_argument("--ipAddress", required=True, help="The IP address of the Pixelblaze")
    parser.add_argument("--fileName", required=True, help="The animated GIF/PNG file to be sent to the Pixelblaze")
    # Parse the command line.
    args = parser.parse_args()

    # Open the image file and analyze it.
    with Image.open(args.fileName, mode='r') as im:
        print(f"Image is {im.width}x{im.height} pixels, with {im.n_frames} frames.")

        # Connect to the Pixelblaze.
        with Pixelblaze(args.ipAddress) as pb:
            # Query the pixelcount of the Pixelblaze.
            pixelCount = pb.getPixelCount()
            frameSize = int(math.sqrt(pixelCount))
            print(f"Pixelblaze has {pixelCount} pixels; assuming a square matrix of {frameSize}x{frameSize} pixels.")

            # Compile the listener pattern on the Pixelblaze's compiler and send it to the renderer.
            print("Compiling and downloading pixel proxy pattern.")
            patternBytecode = pb.compilePattern(patternSource)
            pb.sendPatternToRenderer(patternBytecode, {})

            # Set an exception handler to catch [Ctrl-C].
            try:
                print("Rendering frames...press [Ctrl]-[C] to exit.")
                # Loop through the image frames.
                while True:
                    frameNumber = 0
                    for frame in ImageSequence.Iterator(im):
                        frameNumber = frameNumber + 1
                        # Convert the image into an RGB sequence (i.e. remove the GIF palette).
                        convertedFrame = frame.convert(mode='RGB')
                        # Rescale this frame to match the Pixelblaze's dimensions.
                        resizedFrame = convertedFrame.resize((frameSize, frameSize), resample=Image.Resampling.NEAREST)
                        # Pack each RGB tuple into one number. The 24-bit RGB value divided by 512 is positive and
                        # below 32768, so it is exact both in the 16.16 fixed point numbers of v2 and v3 firmware
                        # and in the 32-bit floats of v4 firmware.
                        packed = []
                        tupNum = 0
                        for tup in list(resizedFrame.getdata()):
                            r = tup[0]
                            g = tup[1]
                            b = tup[2]
                            longWord = ((r << 16) | (g << 8) | b) / 512
                            packed.append(longWord)
                            tupNum += 1
                        # Set the pattern variables to the (R, G, B) values specified.
                        pb.setActiveVariables({"frameNumber": frameNumber, "pixels": packed})
                        time.sleep(0.04)
            except KeyboardInterrupt:
                # Clear the frame and exit.
                clearFrame = []
                for pixel in range(pixelCount): clearFrame.append(0)
                pb.setActiveVariables({"frameNumber": -1, "pixels": clearFrame})
                print("")
