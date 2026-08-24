import time
import board
import busio
import digitalio
import adafruit_vl53l0x
from digitalioMotors import moveFL, moveFR, cleanup

xshut_side = board.D24

i2c = busio.I2C(board.SCL, board.SDA)

#xshut = digitalio.DigitalInOut(xshut_side)
#xshut.direction = digitalio.Direction.OUTPUT
#xshut.value = False
#time.sleep(0.1)
#xshut.value = True
#time.sleep(0.1)
vl53_side = adafruit_vl53l0x.VL53L0X(i2c, address = 0x29)
#vl53_side.set_address(0x30)

#vl53_side = adafruit_vl53l0x.VL53L0X(i2c, address = 0x30)

target = 250

lastErrors = [0,0,0,0,0]

try:
    while True:
        dist = vl53_side.range
        dist = max(150, min(350, dist))

        kP = 0.25
        error = dist-target

        kD = 0.05
        
        change = sum(lastErrors)/len(lastErrors)
        for i in range(len(lastErrors)-1):
            lastErrors[i] = lastErrors[i+1]
        lastErrors[-1] = error-lastErrors[-1]

        R,L = 30-kP*error-kD*change, 30+kP*error+kD*change

        moveFR(R, "fwd")
        moveFL(L, "fwd")
        print(f"dist: {dist}mm, derv: {change}, R: {R}, L: {L}")
        time.sleep(0.2)
except KeyboardInterrupt:
    print("stopped by user")
finally:
    cleanup()