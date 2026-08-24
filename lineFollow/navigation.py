'''
FILE PURPOSE: Handle all line follow motion of the robot
'''

from motors.newMotors import moveFR, moveFL

baseSpeed = 30
minSpeed = 20
maxSpeed = 80

def moveFwdPController(lineCenterX, cameraX):
    error = lineCenterX - cameraX
    kp = 0.15
    motorDiff = kp * error

    leftMotors = baseSpeed + motorDiff
    rightMotors = baseSpeed - motorDiff
    # clamp left and right motors to be in the range [minSpeed, maxSpeed]
    leftMotors = min(max(minSpeed, leftMotors), maxSpeed)
    rightMotors = min(max(minSpeed, rightMotors), maxSpeed)

    moveFR(rightMotors, "fwd")
    moveFL(leftMotors, "fwd")
