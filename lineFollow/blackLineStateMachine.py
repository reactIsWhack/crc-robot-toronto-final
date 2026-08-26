from lineFollow.navigation import moveFwdPDController
from motors.newMotors import turnLeft, turnRight, moveRobotFwd, stopRobot
from utilities.mathUtilities import checkInRange
from utilities.cameraUtilities import getCamDimensions

frameWidth, frameHeight = getCamDimensions()

def handleBlackLine(destinationAngle, lineFollowState, lineCenter, lineAngle, lowestCandidateIntervalTop, lastFiveErrors):
    # error is the distance b/w the center of the line (x coord) and the center of the cam frame (x coord)
    errorLine = lineCenter[0] - frameWidth//2
    errorTo90 = 5

    errorThreshold = 5 # maximum amount of error (distance) the robot can have from the line
    distTopThreshold = 7 # minimumm amount of white space at the top of the frame before the robot can begin turning
    
    lineIsStraight = checkInRange(lineAngle, errorTo90, 90)

    if lineFollowState == 'stopped':
        return lineFollowState, lastFiveErrors

    if lineFollowState == "aproachingTurn" and lowestCandidateIntervalTop < distTopThreshold:
        return
    
    if abs(errorLine) > errorThreshold:
        # if we were previously not using the PD controller (prev state was not = fwd), then initialize the last 5 errors to be the curr error
        if lineFollowState != "fwd":
            lastFiveErrors = [errorLine] * 5
        
        moveFwdPDController(errorLine, lastFiveErrors)
        lineFollowState = "fwd"
        lastFiveErrors = lastFiveErrors[1:5] + [errorLine]
    # else:
    #     stopRobot()
    #     lineFollowState = "stopped"
    # elif destinationAngle > 90 and destinationAngle < 180:
    #     if lineIsStraight:
    #         return "approachingTurn"
                
    #     # turn left until the line becomes straight (angle from old pos --> line center = 90)
    #     lineFollowState = "turnLeft"
    #     turnLeft(baseSpeed)
    # elif destinationAngle < 90 or destinationAngle > 270:
    #     if lineIsStraight:
    #         return "approachingTurn"
        
    #     # turn right until the line becomes straight (angle from old pos --> line center = 90)
    #     lineFollowState = "turnRight"
    #     turnRight(baseSpeed)
    return lineFollowState, lastFiveErrors