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
# give initial values for previous old pos and line follow state
prevOldPos = (frameWidth//2, frameHeight-1) # middle of bottom row
lineFollowState = ""
lastFiveErrors = [] 

try:
    while True:
        lineFollowState, lastFiveErrors, prevOldPos = lineFollow(picam, prevOldPos, lineFollowState, lastFiveErrors)
except KeyboardInterrupt:
    updateLedRGB(calibrationGUI.red, calibrationGUI.green, calibrationGUI.blue)
    turnLedOff()
    cleanup(picam)
