import board
import neopixel
import json

pixel_pin = board.D10
smallLedPixels = 8
largeLedPixels = 35
totalPixels = 8

pixels = neopixel.NeoPixel(pixel_pin, totalPixels, brightness=0.1, auto_write=True)

def turnLedOn(red, green, blue):
    for i in range(len(pixels)):
        if i == 3 or i == 4 or i == 5: 
            continue
        pixels[i] = (red, green, blue)
    

def turnLedOff():
    for i in range(len(pixels)):
        pixels[i] = (0, 0, 0)

def getLedRGB():
    with open("ledRing.json", "r") as file:
        ledRingData = json.load(file)
        return (ledRingData['red'], ledRingData['green'], ledRingData['blue'])

def updateLedRGB(r, g, b):
    with open("ledRing.json", "w") as file:
        json.dump({"red": r, "green": g, "blue": b}, file)


# turnLedOn(255, 0, 0)
# print("RED PIXELS")
# print(pixels)
# time.sleep(4)
# turnLedOn(0, 255, 0)
# print("GREEN PIXELS")
# print(pixels)
# time.sleep(4)
# turnLedOn(0, 0, 255)
# time.sleep(4)
# turnLedOn(0, 0, 0)