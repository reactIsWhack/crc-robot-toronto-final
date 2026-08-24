'''
FILE PURPOSE: Perform important calculations for black line frames 

Examples:  identify old position, determine destination point candidates, find line center, etc.
'''

import numpy as np
import cv2
from utilities.mathUtilities import calcAngleWithHorizontal, calcEuclidianDistance
from utilities.cameraUtilities import getCamDimensions

frameWidth, frameHeight = getCamDimensions()
frameCenter = (frameWidth//2, frameHeight//2)
intervalThreshold = 50
pointRadius = 12

avgPixelColor = (0, 0, 255) # red
oldPosColor = (255,0,0) # blue
centerColor = (0, 255, 0) # green
destinationPtColor = (255, 179, 222) # light pink

def getLineCenter(blackPixelCoords, frame):
    xSum = 0
    ySum = 0

    for blackPixelCoord in blackPixelCoords:
        xSum += blackPixelCoord[1]
        ySum += blackPixelCoord[0]

    # handle no black pixels before running this function
    xCenter = xSum // len(blackPixelCoords)
    yCenter = ySum // len(blackPixelCoords)
    cv2.circle(frame, (xCenter, yCenter), pointRadius, centerColor, -1)
    return (xCenter, yCenter)

def findAvgPixelsRows(row, blackLineMask):
    # if the first pixel in the row is black, start = first pixel in the row (col = 0)
    startCol = 0 if blackLineMask[row][0] == 0 else -1

    avgPixels = [] # element structure: {intervalLength: int, midpoint: (x, y)}
    for i in range(0, frameWidth-1):
        # check for a start pixel
        if blackLineMask[row][i] == 0 and blackLineMask[row][i - 1] == 255:
            startCol = i
            continue

        # check for an end pixel
        if blackLineMask[row][i] == 0 and blackLineMask[row][i + 1] == 255:
            # calculate avg pixel (middle pixel)
            avgPixelX = (startCol + i) // 2
            avgPixels.append({'intervalLength': i-startCol, 'midpoint': (avgPixelX, row)})
    
    # account for top/bottom interval ending at a corner
    if blackLineMask[row][frameWidth-1] == 0:
        avgPixelX = (frameWidth-1 + startCol) // 2
        avgPixels.append({'intervalLength': frameWidth-1-startCol, 'midpoint': (avgPixelX, row)})
    return avgPixels

def findAvgPixelsCols(col, blackLineMask):
    # if the first pixel in the col is black, the start row = first row (0)
    startRow = 0 if blackLineMask[0][col] == 0 else -1
    
    avgPixels = []
    for i in range(0, frameHeight-1):
        # check for a start pixel
        if blackLineMask[i][col] == 0 and blackLineMask[i-1][col] == 255:
            startRow = i
            continue

        # check for an end pixel
        if blackLineMask[i][col] == 0 and blackLineMask[i+1][col] == 255:
            # calculate avg pixel (middle pixel)
            avgPixelY = (startRow + i) // 2
            avgPixels.append({'intervalLength': i-startRow, 'midpoint': (col, avgPixelY)})
    
    # account for left/right interval ending at a corner
    if blackLineMask[frameHeight-1][col] == 0:
        avgPixelY = (frameHeight-1 + startRow) // 2
        avgPixels.append({'intervalLength': frameHeight-1-startRow, 'midpoint': (col, avgPixelY)})

    return avgPixels

def getAvgPixelsAndOldPos(blackLineMask, originalFrame, prevOldPos):
    topAvgPixels = findAvgPixelsRows(0, blackLineMask)
    bottomAvgPixels = findAvgPixelsRows(frameHeight-1, blackLineMask)
    leftAvgPixels = findAvgPixelsCols(0, blackLineMask)
    rightAvgPixels = findAvgPixelsCols(frameWidth-1, blackLineMask)

    avgPixels = np.array(topAvgPixels + bottomAvgPixels + leftAvgPixels + rightAvgPixels)
    # only keep the average pixels that lie on intervals with length >= threshold
    avgPixels = [avgPixel['midpoint'] for avgPixel in avgPixels if avgPixel['intervalLength'] >= intervalThreshold]

    # find the old pos and remove it from average pixels
    oldPos = findOldPos(avgPixels, prevOldPos)
    avgPixels = [avgPixel for avgPixel in avgPixels if avgPixel != oldPos]

    # display avg pixels and old pos
    for avgPixel in avgPixels:
        cv2.circle(originalFrame, avgPixel, pointRadius, avgPixelColor, -1)
    cv2.circle(originalFrame, oldPos, pointRadius, oldPosColor, -1)

    return avgPixels, oldPos 

def findOldPos(avgPixels, prevOldPos):
    closestDist = 2e9
    oldPos = (0, 0)
    
    for avgPixel in avgPixels:
        distPrevOldPos = calcEuclidianDistance(avgPixel, prevOldPos) 
        if distPrevOldPos < closestDist:
            oldPos = avgPixel
            closestDist = distPrevOldPos

    return oldPos

def findDestination(lineCenter, candidates, oldPosAngle, frame):

    # candidates is a list of (x, y) coordinates
    destinationPt = (-1, -1)
    destinationAngle = 0
    closestDist = 2e9
    
    for candidate in candidates:
        angle = calcAngleWithHorizontal(frameCenter, candidate)
        currDist = abs(oldPosAngle - angle) 

        if currDist < closestDist:
            destinationPt = candidate
            destinationAngle = angle
            closestDist = currDist

    if destinationPt != (-1, -1):
        cv2.circle(frame, destinationPt, pointRadius, destinationPtColor, -1)
    return destinationPt, destinationAngle