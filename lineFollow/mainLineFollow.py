from utilities.cameraUtilities import cleanup, getCameraCaptures, displayImages
from config import monitorWidth, namedWindowStartY, displayWindowWidth
from lineFollow.blackLineComputations import getAvgPixelsAndOldPos

def lineFollow(picam, prevOldPos):
    frame, blackLineMask, blackPixelCoords, greenSquareMask = getCameraCaptures(picam)
    imagesToDisplay = [
        (frame, "Frame", (10,namedWindowStartY)), # (img, name, left corner position), top left corner
        (blackLineMask, "Black Line Mask", (monitorWidth-displayWindowWidth, namedWindowStartY)) # top right corner
    ]

    avgPixels, oldPos = getAvgPixelsAndOldPos(blackLineMask, frame, prevOldPos)

    displayImages(imagesToDisplay)