'''
FILE PURPOSE: Handle all line follow motion of the robot
'''

from motors.newMotors import moveFR, moveFL
from utilities.cameraUtilities import getCamDimensions
from config import baseSpeed

minSpeed = baseSpeed-35
maxSpeed = baseSpeed+35
frameWidth, frameHeight = getCamDimensions()

def moveFwdPController(lineCenterX):
    cameraX = frameWidth // 2
    
    error = lineCenterX - cameraX
    kp = 0.09
    motorDiff = kp * error

    leftMotors = baseSpeed + motorDiff
    rightMotors = baseSpeed - motorDiff
    # clamp left and right motors to be in the range [minSpeed, maxSpeed]
    leftMotors = min(max(minSpeed, leftMotors), maxSpeed)
    rightMotors = min(max(minSpeed, rightMotors), maxSpeed)

    print(leftMotors, rightMotors)

    moveFR(rightMotors, "fwd")
    moveFL(leftMotors, "fwd")