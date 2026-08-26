import numpy as np
from utilities.cameraUtilities import getCameraCaptures, displayImages, getCamDimensions
from config import monitorWidth, namedWindowStartY, displayWindowWidth, displayWindowHeight, monitorHeight
from lineFollow.blackLineComputations import getAvgPixelsAndOldPos, getLineCenter, findDestination
from utilities.mathUtilities import calcAngleWithHorizontal
from lineFollow.dataDisplayScreen import displayRobotDataOnCanvas
from lineFollow.blackLineStateMachine import handleBlackLine

def lineFollow(picam, prevOldPos, lineFollowState, lastFiveErrors):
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
    lineFollowState, lastFiveErrors = handleBlackLine(destinationAngle, lineFollowState, lineCenter, lineAngle, lowestCandidateIntervalTop, lastFiveErrors)

    itemsToPrint.extend([
        ("State", lineFollowState),
        ("Line angle", round(lineAngle, 2)),
        ("Destination angle", round(destinationAngle, 2)),
        ("Lowest candidate top", lowestCandidateIntervalTop),
    ])
    displayRobotDataOnCanvas(blackCanvas, itemsToPrint)
    displayImages(imagesToDisplay)

    # update prev old pos to be the current old pos
    prevOldPos = oldPos

    return lineFollowState, lastFiveErrors, prevOldPos