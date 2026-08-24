from ledRing import turnLedOff, updateLedRGB, getLedRGB, turnLedOn
from lineFollow.mainLineFollow import lineFollow
from utilities.cameraUtilities import cleanup, initLineFollowCam, getCamDimensions
from GUI.starterGUI import StarterGUI
from GUI.initStarterGUI import initializeGUI

# Initialize line follow camera and write dimensions of the camera frame into a json file for global access
picam = initLineFollowCam()

# turn led ring on
r, g, b = getLedRGB()
turnLedOn(r, g, b)

# initialize calibration/starter GUI
calibrationGUI = StarterGUI(r, g, b)
initializeGUI(picam, calibrationGUI) # displays camera preview along with calibration GUI

frameWidth, frameHeight = getCamDimensions()
# initialize previous old pos as the middle of the bottom row
prevOldPos = (frameWidth//2, frameHeight-1)

def runRobot():
    try:
        while True:
            lineFollow(picam, prevOldPos)
    except KeyboardInterrupt:
        updateLedRGB(calibrationGUI.red, calibrationGUI.green, calibrationGUI.blue)
        turnLedOff()
        cleanup(picam)

runRobot()