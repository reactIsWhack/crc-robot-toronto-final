from gpiozero import OutputDevice, Device, PWMOutputDevice
from gpiozero.pins.lgpio import LGPIOFactory

Device.pin_factory = LGPIOFactory()

# turn stby on
stby_pin = 23
stby = OutputDevice(stby_pin)
stby.on()

# left a corresponds to front left
left_a1_pin = 6
left_a2_pin = 13
left_pwm_a = 5

# right a corresponds to front right
right_b1_pin = 12
right_b2_pin = 27
right_pwm_b = 26

left_a1 = OutputDevice(left_a1_pin)
left_a2 = OutputDevice(left_a2_pin)

right_b1 = OutputDevice(right_b1_pin)
right_b2 = OutputDevice(right_b2_pin)

pwmFR = PWMOutputDevice(right_pwm_b)
pwmFL = PWMOutputDevice(left_pwm_a)

pwmFL.value = 0
pwmFR.value = 0

on = True
off = False

def moveFL(speed, direction):
    reverse = True
    if reverse:
        direction = "bwd" if direction == "fwd" else "fwd"
    if direction == "fwd":
        left_a1.on()
        left_a2.off()
    else:
        left_a1.off()
        left_a2.on()

    pwmFL.value = speed/100
    
def moveFR(speed, direction):
    reverse = False
    if reverse:
        direction = "bwd" if direction == "fwd" else "fwd"
    if direction == "fwd":
        right_b1.on()
        right_b2.off()
    else:
        right_b1.off()
        right_b2.on()
   
    pwmFR.value = speed/100
    

def moveRobotFwd(speed):
    print(speed)
    moveFL(speed, "fwd")
    moveFR(speed, "fwd")

def moveRobotBwd(speed):
    moveFL(speed, "bwd")
    moveFR(speed, "bwd")

def turnRight(speed):
    moveFL(speed,"fwd")
    moveFR(speed,"bwd")

def turnLeft(speed):
    moveFL(speed,"bwd")
    moveFR(speed,"fwd")

def stopRobot():
    moveFL(0,"stop")
    moveFR(0,"stop")
