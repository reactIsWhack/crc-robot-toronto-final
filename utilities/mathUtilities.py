import math

def calcAngleWithHorizontal(originPt, finalPt):
    originX, originY = originPt
    finalX, finalY = finalPt

    angle = math.degrees(math.atan2(-finalY + originY, finalX - originX))
    if finalY > originY:
        angle += 360
        
    return angle

def checkInRange(value, error, target):
    if value >= target - error and value <= target + error:
        return True
    return False

def calcEuclidianDistance(ptA, ptB):
    return math.sqrt((ptA[0] - ptB[0])**2 + (ptA[1] - ptB[1])**2)