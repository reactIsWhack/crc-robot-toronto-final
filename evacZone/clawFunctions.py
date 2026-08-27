
from adafruit_servokit import ServoKit
from time import sleep

kit = ServoKit(channels=16)

plate_servo_left = 15
plate_servo_right = 14
claw_servo_right = 12 # 3 = open, 180 = closed
claw_servo_left = 13 # 180 = open, 0 = closed

kit.servo[plate_servo_left].set_pulse_width_range(500, 2500)
kit.servo[plate_servo_right].set_pulse_width_range(500, 2500)
kit.servo[claw_servo_left].set_pulse_width_range(500, 2500)
kit.servo[claw_servo_right].set_pulse_width_range(500, 2500)

stepSize = 1

def smoothMovement(start, end, firstServo, secondServo, backupStart):
    start = backupStart if start == None else int(start)
    # kit.servo[firstServo].angle = end
    # kit.servo[secondServo].angle = 180-end
    step = -stepSize if start > end else stepSize
    for angle in range(start, end, step):
        sleep(0.01)
        kit.servo[firstServo].angle = angle
        kit.servo[secondServo].angle = 180-angle

def lowerClaw(desiredAngle=175, backupStart=5):     
    smoothMovement(kit.servo[plate_servo_left].angle, desiredAngle, plate_servo_left, plate_servo_right, backupStart)

def liftClaw(desiredAngle=5, backupStart=175):
    smoothMovement(kit.servo[plate_servo_left].angle, desiredAngle, plate_servo_left, plate_servo_right, backupStart)

def closeClaw(closedAngle=40, backupStart=120):
    smoothMovement(kit.servo[claw_servo_left].angle, closedAngle, claw_servo_left, claw_servo_right, backupStart)

def openClaw(openAngle=120, backupStart=40):
    smoothMovement(kit.servo[claw_servo_left].angle, openAngle, claw_servo_left, claw_servo_right, backupStart)