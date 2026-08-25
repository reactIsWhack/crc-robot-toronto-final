'''
FILE PURPOSE: Perform important calculations for black line frames 

Examples:  identify old position, determine destination point candidates, find line center, etc.
'''

import numpy as np
import cv2
from utilities.mathUtilities import calcAngleWithHorizontal, calcEuclidianDistance
from utilities.cameraUtilities import getCamDimensions
from config import pointRadius

frameWidth, frameHeight = getCamDimensions()
frameCenter = (frameWidth//2, frameHeight//2)
intervalThreshold = 50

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

    # avgPixels is an array of dictionaries, where each dictionary has the length and midpoint (average pixel) of a black interval
    avgPixels = np.array(topAvgPixels + bottomAvgPixels + leftAvgPixels + rightAvgPixels)
    # only keep the average pixels that lie on intervals with length >= threshold
    avgPixels = [avgPixel for avgPixel in avgPixels if avgPixel['intervalLength'] >= intervalThreshold]

    # find the old pos and remove it from average pixels
    oldPos = findOldPos(avgPixels, prevOldPos)
    # avgPixels = [avgPixel for avgPixel in avgPixels if avgPixel['midpoint'] != oldPos]

    # display avg pixels and old pos
    for avgPixel in avgPixels:
        cv2.circle(originalFrame, avgPixel['midpoint'], pointRadius, avgPixelColor, -1)
    cv2.circle(originalFrame, oldPos, pointRadius, oldPosColor, -1)

    return avgPixels, oldPos 

def findOldPos(avgPixels, prevOldPos):
    closestDist = 2e9
    oldPos = (0, 0)
    
    for avgPixelData in avgPixels:
        avgPixel = avgPixelData['midpoint']
        distPrevOldPos = calcEuclidianDistance(avgPixel, prevOldPos) 
        if distPrevOldPos < closestDist:
            oldPos = avgPixel
            closestDist = distPrevOldPos

    return oldPos

def calcTopOfInterval(avgPixel):
    return avgPixel['midpoint'][1] - (avgPixel['intervalLength']//2)

def findDestination(avgPixels, lineAngle, lineCenter, frame):
    # a candidate for the destination pt = the midpoint of a black interval along the frame edge

    destinationPt = (-1, -1)
    destinationAngle = 0
    closestDist = 2e9

    lowestCandidate = avgPixels[0]['midpoint']
    lowestCandidateIntervalTop = calcTopOfInterval(avgPixels[0])
    
    for candidate in avgPixels:
        # check if candidate is better than current destination pt
        angle = calcAngleWithHorizontal(lineCenter, candidate['midpoint'])
        currDist = abs(lineAngle - angle) 

        if currDist < closestDist:
            destinationPt = candidate['midpoint']
            destinationAngle = angle
            closestDist = currDist

        # update lowest candidate
        if candidate['midpoint'][1] > lowestCandidate[1]:
            lowestCandidate = candidate['midpoint']
            lowestCandidateIntervalTop = calcTopOfInterval(candidate)

    cv2.circle(frame, lowestCandidate, pointRadius, (35, 142, 186), -1)
    if destinationPt != (-1, -1):
        cv2.circle(frame, destinationPt, pointRadius, destinationPtColor, -1)
    return lowestCandidateIntervalTop, destinationAngle