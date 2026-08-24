import time
import board
import digitalio
import pwmio

stby_pin = board.D23

# left a corresponds to front left
left_a1_pin = board.D6
left_a2_pin = board.D13
left_pwm_a = board.D5

# right a corresponds to front right
right_b1_pin = board.D12
right_b2_pin = board.D27
right_pwm_b = board.D26

left_a1 = digitalio.DigitalInOut(left_a1_pin)
left_a2 = digitalio.DigitalInOut(left_a2_pin)
right_b1 = digitalio.DigitalInOut(right_b1_pin)
right_b2 = digitalio.DigitalInOut(right_b2_pin)
stby = digitalio.DigitalInOut(stby_pin)

left_a1.direction = digitalio.Direction.OUTPUT
left_a2.direction = digitalio.Direction.OUTPUT
right_b1.direction = digitalio.Direction.OUTPUT
right_b2.direction = digitalio.Direction.OUTPUT
stby.direction = digitalio.Direction.OUTPUT

pwmFR = pwmio.PWMOut(right_pwm_b, frequency = 10000)
pwmFL = pwmio.PWMOut(left_pwm_a, frequency = 10000)

stby.value = True

def moveFL(speed, direction):
    reverse = True
    if reverse:
        direction = "bwd" if direction == "fwd" else "fwd"
    if direction == "fwd":
        left_a1.value = True
        left_a2.value = False
    else:
        left_a1.value = False
        left_a2.value = True

    pwmFL.duty_cycle = speed/100*65535
    
def moveFR(speed, direction):
    reverse = False
    if reverse:
        direction = "bwd" if direction == "fwd" else "fwd"
    if direction == "fwd":
        right_b1.value = True
        right_b2.value = False
    else:
        right_b1.value = False
        right_b2.value = True
   
    pwmFR.duty_cycle = speed/100*65535
    

def moveRobotFwd(speed):
    moveFL(speed, "fwd")
    moveFR(speed, "fwd")

def moveRobotBwd(speed):
    moveFL(speed, "bwd")
    moveFR(speed, "bwd")

def moveRobotRight(speed):
    moveFL(speed-15,"fwd")
    moveFR(speed+5,"bwd")

def moveRobotLeft(speed):
    moveFL(speed+5,"bwd")
    moveFR(speed-15,"fwd")

def stopRobot():
    moveFL(0,"stop")
    moveFR(0,"stop")
    
def cleanup():
    stby.value = False
    left_a1.deinit()
    left_a2.deinit()
    right_b1.deinit()
    right_b2.deinit()
    pwmFR.deinit()
    pwmFL.deinit()
    stby.deinit()