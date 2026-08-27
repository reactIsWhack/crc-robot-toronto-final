import numpy as np
from utilities.cameraUtilities import cleanup, getCameraCaptures, displayImages, getCamDimensions
from config import monitorWidth, namedWindowStartY, displayWindowWidth, displayWindowHeight, monitorHeight, baseSpeed
from lineFollow.blackLineComputations import getAvgPixelsAndOldPos, getLineCenter, findDestination
from utilities.mathUtilities import calcAngleWithHorizontal, checkInRange
from lineFollow.dataDisplayScreen import displayRobotDataOnCanvas
from lineFollow.navigation import moveFwdPController
from motors.newMotors import turnLeft, turnRight, moveRobotFwd, stopRobot
from utilities.lineFollowGeneral import isTurning

frameWidth, frameHeight = getCamDimensions()

def handleBlackLine(destinationAngle, lineFollowState, lineCenter, lineAngle, lowestCandidateIntervalTop, itemsToPrint):
    
    lineError = lineCenter[0] - frameWidth//2
    itemsToPrint.append(('line error abs', abs(lineError)))
    lineErrorThresh = 180
    
    errorTo90 = 15
    distTopThreshold = 130

    lineBeginningIsStraight = checkInRange(lineAngle, errorTo90, 90)
    lineEndIsStraight = checkInRange(destinationAngle, errorTo90, 90)
    fullLineStraight = lineBeginningIsStraight and lineEndIsStraight
    # if lineFollowState == "stopped":
    #     return lineFollowState

    if lineFollowState == "aproachingTurn" and lowestCandidateIntervalTop < distTopThreshold:
        moveRobotFwd(baseSpeed)
        return lineFollowState
            
    if (abs(lineError) > lineErrorThresh and not isTurning(lineFollowState)) or fullLineStraight:
        moveFwdPController(lineError)
        lineFollowState = "fwd"
    # else:
    #     stopRobot()
    #     lineFollowState = "stopped"
    elif destinationAngle > 90 and destinationAngle < 180 and not lineEndIsStraight:
        if lineBeginningIsStraight and not isTurning(lineFollowState):
            return "approachingTurn"
                
        # turn left until the line becomes straight (angle from old pos --> line center = 90)
        lineFollowState = "turnLeft"
        turnLeft(baseSpeed)
    elif (destinationAngle < 90 or destinationAngle > 270) and not lineEndIsStraight:
        if lineBeginningIsStraight and not isTurning(lineFollowState):
            return "approachingTurn"
        
        # turn right until the line becomes straight (angle from old pos --> line center = 90)
        lineFollowState = "turnRight"
        turnRight(baseSpeed)
    elif isTurning(lineFollowState) and lineEndIsStraight:
        lineFollowState = "moveFwdOnTurn"
        moveRobotFwd(baseSpeed)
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
        return lineFollowState, prevOldPos
    
    # get important features on black line. avgPixels = candidates for destination point
    lineCenter = getLineCenter(blackPixelCoords, frame)
    avgPixels, oldPos = getAvgPixelsAndOldPos(blackLineMask, frame, prevOldPos)
    # calculate angle of segmenting connecting old pos and line center = estimate of the angle of the black line relative to the horizontal
    lineAngle = calcAngleWithHorizontal(oldPos, lineCenter) 


    if (oldPos == (0, 0)):
        # handle no old pos found
        return lineFollowState, prevOldPos

    # handle green square intersections here

    lowestCandidateIntervalTop, destinationAngle = findDestination(avgPixels, lineAngle, lineCenter, frame, oldPos)

    # handle straight black line, black line turns, and black line intersections
    lineFollowState = handleBlackLine(destinationAngle, lineFollowState, lineCenter, lineAngle, lowestCandidateIntervalTop, itemsToPrint)

    itemsToPrint.extend([
        ("State", lineFollowState),
        ("Line angle", round(lineAngle, 2)),
        ("Destination angle", round(destinationAngle, 2)),
        ("Lowest candidate top", lowestCandidateIntervalTop),
    ])
    displayRobotDataOnCanvas(blackCanvas, itemsToPrint)
    displayImages(imagesToDisplay)

    # prevOldPos = oldPos

    return lineFollowState, prevOldPos
