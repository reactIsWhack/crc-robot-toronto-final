import cv2
from ledRing import turnLedOff
from time import sleep
from utilities.cameraUtilities import displayPreview
from config import displayWindowWidth, monitorWidth, mainFrameHeight, namedWindowStartY

def onClose(calibrationGUI, xClicked=False):
    turnLedOff()
    calibrationGUI.window.destroy()
    if xClicked: 
        quit()


def initializeGUI(picam, calibrationGUI):
    calibrationGUI.createButtons() # place buttons on GUI
    calibrationGUI.createRGBLabels() # place rgb labels with default values

    # define the coordinates of the top-left corner of the "Preview" image
    cv2.namedWindow("Preview", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Preview", displayWindowWidth, mainFrameHeight)
    cv2.moveWindow("Preview", monitorWidth-displayWindowWidth, namedWindowStartY)

    sleep(2)
    displayPreview(picam, calibrationGUI)
        
    calibrationGUI.window.protocol("WM_DELETE_WINDOW", lambda: onClose(calibrationGUI, True))
    calibrationGUI.displayWindow() # start displaying the GUI
