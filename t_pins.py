import gen_p as g_p
import RPi.GPIO as gpio

pins = g_p.pins
def reset_pins():
    for i in pins:
        gpio.setup(i, gpio.IN)
def led_on(led):
    gpio.setup(led[0], gpio.OUT, initial=gpio.HIGH)
    gpio.setup(led[1], gpio.OUT, initial=gpio.LOW)

stations = g_p.gp()
for i in stations:
    reset_pins()
    led_on(stations[i])
    input(f"{i} : {str(stations[i])}")
