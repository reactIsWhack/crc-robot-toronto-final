import numpy as np
from utilities.cameraUtilities import cleanup, getCameraCaptures, displayImages
from config import monitorWidth, namedWindowStartY, displayWindowWidth, displayWindowHeight, monitorHeight, baseSpeed
from lineFollow.blackLineComputations import getAvgPixelsAndOldPos, getLineCenter, findDestination
from utilities.mathUtilities import calcAngleWithHorizontal, checkInRange
from lineFollow.dataDisplayScreen import displayRobotDataOnCanvas
from lineFollow.navigation import moveFwdPController
from motors.newMotors import turnLeft, turnRight, moveRobotFwd

def handleBlackLine(destinationAngle, lineFollowState, lineCenter, lineAngle, lowestCandidateIntervalTop):
    errorTo90 = 10
    distTopThreshold = 7
    
    lineIsStraight = checkInRange(lineAngle, errorTo90, 90)

    if lineFollowState == "aproachingTurn" and lowestCandidateIntervalTop < distTopThreshold:
        moveRobotFwd(7)
        return
    
    if (checkInRange(destinationAngle, errorTo90, 90)):
        # if the line is straight, use the p controller to stay on the line/move onto the line
        moveFwdPController(lineCenter[0])
        lineFollowState = "fwd"
    elif destinationAngle > 90 and destinationAngle < 180:
        if lineIsStraight:
            return "approachingTurn"
                
        # turn left until the line becomes straight (angle from old pos --> line center = 90)
        lineFollowState = "turnLeft"
        turnLeft(baseSpeed)
    elif destinationAngle < 90 or destinationAngle > 270:
        if lineIsStraight:
            return "approachingTurn"
        
        # turn right until the line becomes straight (angle from old pos --> line center = 90)
        lineFollowState = "turnRight"
        turnRight(baseSpeed)
    return lineFollowState

def lineFollow(picam, prevOldPos, lineFollowState):
    frame, blackLineMask, blackPixelCoords, greenSquareMask = getCameraCaptures(picam)
    blackCanvas = np.zeros((displayWindowHeight, displayWindowWidth), np.uint8) # empty canvas for displaying data (e.g. calculations, state)

    itemsToPrint = []
    imagesToDisplay = [
        # (img, name, top left corner position),
        (frame, "Frame", (10,namedWindowStartY)), # top left corner
        (blackLineMask, "Black Line Mask", (monitorWidth-displayWindowWidth, namedWindowStartY)), # top right corner
        (blackCanvas, "Robot Data", (monitorWidth-displayWindowWidth, monitorHeight - displayWindowHeight - 20)), # bottom right corner
    ]

    if (len(blackPixelCoords) == 0):
        # handle no black pixels
        return
    
    # get important features on black line. avgPixels = candidates for destination point
    lineCenter = getLineCenter(blackPixelCoords, frame)
    avgPixels, oldPos = getAvgPixelsAndOldPos(blackLineMask, frame, prevOldPos)
    # calculate angle of segmenting connecting old pos and line center = estimate of the angle of the black line relative to the horizontal
    lineAngle = calcAngleWithHorizontal(oldPos, lineCenter) 


    if (oldPos == (0, 0)):
        # handle no old pos found
        return

    # handle green square intersections here

    lowestCandidateIntervalTop, destinationAngle = findDestination(avgPixels, lineAngle, lineCenter, frame)

    # handle straight black line, black line turns, and black line intersections
    lineFollowState = handleBlackLine(destinationAngle, lineFollowState, lineCenter, lineAngle, lowestCandidateIntervalTop)

    itemsToPrint.extend([
        ("State", lineFollowState),
        ("Line angle", round(lineAngle, 2)),
        ("Destination angle", round(destinationAngle, 2)),
        ("Lowest candidate top", lowestCandidateIntervalTop),
    ])
    displayRobotDataOnCanvas(blackCanvas, itemsToPrint)
    displayImages(imagesToDisplay)