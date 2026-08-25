from ledRing import turnLedOff
import cv2
from config import mainFrameHeight, displayWindowWidth, displayWindowHeight, pointRadius
import numpy as np
from picamera2 import Picamera2
import json
from pathlib import Path

# define lower and upper bounds for masks, in hsv
blackLineLower = np.array([0, 0, 0])
blackLineUpper = np.array([180, 255, 50])
lowerGreen = np.array([35, 60, 60])
upperGreen = np.array([85, 255, 255])
whiteBlobLower = np.array([0, 0, 95])
whiteBlobUpper = np.array([180, 40, 255])

def cleanup(picam):
    picam.stop()
    turnLedOff()

def initLineFollowCam():
    # IMAGE FORMAT = BGR ---> RGB888 is actually BGR
    picam = Picamera2()
    config = picam.create_preview_configuration(main={"format":"RGB888", "size":(640,480)})
    picam.configure(config)
    picam.set_controls({
        "ExposureValue": -1
    })
    picam.start()

    # save the width and height of the cam frame in a json file for global access
    sampleFrame = picam.capture_array()
    frameHeight, frameWidth = sampleFrame.shape[:2]

    with open("camFrameDimensions.json", "w") as file:
        json.dump({'width': frameWidth, 'height': frameHeight}, file)    

    return picam


def getCamDimensions():
    if not Path('camFrameDimensions.json').is_file():
        return
    
    width = height = 0
    with open("camFrameDimensions.json", "r") as file:
        dimensions = json.load(file)
        width = dimensions['width']
        height = dimensions['height']
    return width, height

def getCameraCaptures(picam):
    frame = picam.capture_array()
    frame = cv2.rotate(frame, cv2.ROTATE_180)
    frame = cv2.GaussianBlur(frame, (5,5), 0) # blur the frame
    frameHSV = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV) # copy of frame in hsv for masks
    '''
    Create two masks:

    1st --> Isolates green squares as white regions, everything else is black.
    2nd --> Isolates black line as white, white regions become black. 
            Invert to get the line to be black and white regions to be white.
    '''

    blackLineMask = cv2.inRange(frameHSV, blackLineLower, blackLineUpper)
    blackLineMask = cv2.bitwise_not(blackLineMask) # invert black line mask
    greenSquareMask = cv2.inRange(frameHSV, lowerGreen, upperGreen)   

    blackPixelCoords = np.argwhere(blackLineMask == 0)

    # draw frame center on frame
    frameWidth, frameHeight = getCamDimensions()
    cv2.circle(frame, (frameWidth//2, frameHeight//2), pointRadius, (128, 0, 128), -1)
 
    return frame, blackLineMask, blackPixelCoords, greenSquareMask

def displayImages(images):
    '''
    images = [(image, name, position)]
    position = (x, y)
    '''

    for item in images:
        image, name, position = item
        height = mainFrameHeight if name == "Frame" else displayWindowHeight 

        cv2.namedWindow(name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(name, displayWindowWidth, height)
        cv2.moveWindow(name, position[0], position[1])
        cv2.imshow(name, image)

    cv2.waitKey(1)


def displayPreview(picam, calibrationGUI):
    preview = picam.capture_array()
    preview = cv2.rotate(preview, cv2.ROTATE_180)
    cv2.imshow("Preview", preview)
    cv2.waitKey(1)

    previewWaitTime = 3
    calibrationGUI.window.after(previewWaitTime, displayPreview, picam, calibrationGUI) # schedule the function to run again in 3s --> ensures the preview is constantly updating