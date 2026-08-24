from motors.newMotors import moveRobotFwd, moveRobotBwd, stopRobot, moveRobotLeft, moveRobotRight
from evacZone.clawFunctions import openClaw, closeClaw, liftClaw, lowerClaw
import keyboard
from gpiozero import OutputDevice
from time import sleep

stby_pin = 23
stby = OutputDevice(stby_pin)
stby.on()

base_speed = 50

try:
    while True:
        w_pressed = keyboard.is_pressed('w')
        s_pressed = keyboard.is_pressed('s')
        a_pressed = keyboard.is_pressed('a')
        d_pressed = keyboard.is_pressed('d')
        
        if not w_pressed and not s_pressed and not a_pressed and not d_pressed:
            stopRobot()
            
        if w_pressed:
            moveRobotFwd(base_speed)
        if s_pressed:
            moveRobotBwd(base_speed)
        if a_pressed:
            moveRobotLeft(base_speed)
        if d_pressed:
            moveRobotRight(base_speed)
            
        r_pressed = keyboard.is_pressed('r')
        t_pressed = keyboard.is_pressed('t')
        f_pressed = keyboard.is_pressed('f')
        g_pressed = keyboard.is_pressed('g')
        
        if r_pressed:
            liftClaw()
        elif t_pressed:
            lowerClaw()
        elif f_pressed:
            openClaw()
        elif g_pressed:
            closeClaw()
            
except KeyboardInterrupt:
    print("done")
    
    
    
    
##############################