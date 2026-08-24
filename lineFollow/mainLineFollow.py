import numpy as np
from utilities.cameraUtilities import cleanup, getCameraCaptures, displayImages
from config import monitorWidth, namedWindowStartY, displayWindowWidth, displayWindowHeight, monitorHeight
from lineFollow.blackLineComputations import getAvgPixelsAndOldPos, getLineCenter, findDestination
from utilities.mathUtilities import calcAngleWithHorizontal
from lineFollow.dataDisplayScreen import displayRobotDataOnCanvas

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
    oldPosAngle = calcAngleWithHorizontal(oldPos, lineCenter) # calculate angle of line connecting old pos and line center

    if (oldPos == (0, 0)):
        # handle no old pos found
        return

    destinationPt, destinationAngle = findDestination(lineCenter, avgPixels, oldPosAngle, frame)

    itemsToPrint.extend([
        ("State", lineFollowState),
        ("Old pos angle", round(oldPosAngle, 2)),
        ("Destination angle", round(destinationAngle, 2))
    ])
    displayRobotDataOnCanvas(blackCanvas, itemsToPrint)
    displayImages(imagesToDisplay)