'''
FILE PURPOSE: Handle all line follow motion of the robot
'''

from motors.newMotors import moveFR, moveFL
from utilities.cameraUtilities import getCamDimensions
from config import baseSpeed
import numpy as np

minSpeed = baseSpeed-35
maxSpeed = baseSpeed+35
frameWidth, frameHeight = getCamDimensions()

def moveFwdPDController(error, lastFiveErrors):    
    kp = 0.1
    kd = 0.2
    prevErrorAvg = np.average(lastFiveErrors)
    errorChange = error - prevErrorAvg
    
    motorDiff = kp * error + kd * errorChange
    print(f"motor diff: {motorDiff}")

    leftMotors = baseSpeed + motorDiff
    rightMotors = baseSpeed - motorDiff
    # clamp left and right motors to be in the range [minSpeed, maxSpeed]
    leftMotors = min(max(minSpeed, leftMotors), maxSpeed)
    rightMotors = min(max(minSpeed, rightMotors), maxSpeed)


    moveFR(rightMotors, "fwd")
    moveFL(leftMotors, "fwd")