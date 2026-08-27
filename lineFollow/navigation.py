'''
FILE PURPOSE: Handle all line follow motion of the robot
'''

from motors.newMotors import moveFR, moveFL
from utilities.cameraUtilities import getCamDimensions
from config import baseSpeed

minSpeed = 0
maxSpeed = 80
frameWidth, frameHeight = getCamDimensions()

def moveFwdPController(error):    
    kp = 0.1
    motorDiff = kp * error

    leftMotors = baseSpeed + motorDiff
    rightMotors = baseSpeed - motorDiff
    # clamp left and right motors to be in the range [minSpeed, maxSpeed]
    leftMotors = min(max(minSpeed, leftMotors), maxSpeed)
    rightMotors = min(max(minSpeed, rightMotors), maxSpeed)

    moveFR(rightMotors, "fwd")
    moveFL(leftMotors, "fwd")