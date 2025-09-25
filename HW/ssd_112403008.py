import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

segments = [21, 20, 16, 24, 23, 18, 15, 12]  # a, b, c, d, e, f, g, dp
led = 14
buzz = 2
btn_add = 0
btn_minus = 25

for pin in segments:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

GPIO.setup(led, GPIO.OUT)
GPIO.output(led, GPIO.LOW)

GPIO.setup(buzz, GPIO.OUT)
GPIO.output(buzz, GPIO.LOW)

GPIO.setup(btn_add, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(btn_minus, GPIO.IN, pull_up_down=GPIO.PUD_UP)

digits = {
    0: [1,1,1,1,1,1,0,0],
    1: [0,1,1,0,0,0,0,0],
    2: [1,1,0,1,1,0,1,0],
    3: [1,1,1,1,0,0,1,0],
    4: [0,1,1,0,0,1,1,0],
    5: [1,0,1,1,0,1,1,0],
    6: [1,0,1,1,1,1,1,0],
    7: [1,1,1,0,0,0,0,0],
    8: [1,1,1,1,1,1,1,0],
    9: [1,1,1,1,0,1,1,0],
}

# --- functions ---
def display_number(num):
    pattern = digits[num]
    for i in range(len(segments)):
        GPIO.output(segments[i], GPIO.HIGH if pattern[i] else GPIO.LOW)

def clear_display():
    for i in segments:
        GPIO.output(i, GPIO.LOW)

def beep(duration=0.2):
    GPIO.output(buzz, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(buzz, GPIO.LOW)

def blink_led_and_beep():
    for i in range(3):
        GPIO.output(led, GPIO.HIGH)
        beep(0.1)
        time.sleep(0.1)
        GPIO.output(led, GPIO.LOW)
        time.sleep(0.1)



def blink_until_valid():
    while True:
        blink_led_and_beep()
        
        user_input = input("Enter a digit 0–9 (b for back to menu): ")
        if user_input == "b":
            clear_display()
            GPIO.output(led, GPIO.LOW)
            return -1
        if user_input.isdigit():
            num = int(user_input)
            if 0 <= num <= 9:
                GPIO.output(led, GPIO.HIGH) 
                return num
        

def check_input():
    
    GPIO.output(led, GPIO.HIGH)
    user_input = input("Choose a digit from 0 to 9 (b for back): ")
    if user_input == "b":
        clear_display()
        GPIO.output(led, GPIO.LOW)
        return -1
    if user_input.isdigit():
        num = int(user_input)
        if 0 <= num <= 9:
            GPIO.output(led, GPIO.HIGH)  
            return num
    
   
    print("Invalid input!")
    return blink_until_valid()

def button_control():
    current_num = 0
    display_number(current_num)
    GPIO.output(led, GPIO.HIGH)  
    print("Button control: Press and hold minus button for 2 seconds to return to menu")

    btn_add_pressed = False
    btn_minus_pressed = False
    minus_hold_time = 0

    while True:
        add_state = GPIO.input(btn_add) == GPIO.LOW
        minus_state = GPIO.input(btn_minus) == GPIO.LOW

        
        if add_state:
            if not btn_add_pressed:
                btn_add_pressed = True
                if current_num < 9:
                    current_num += 1
                    display_number(current_num)
                    GPIO.output(led, GPIO.HIGH)  # valid
                else:
                    print("Maximum reached!")
                    blink_led_and_beep()
                    GPIO.output(led, GPIO.HIGH)  
        else:
            btn_add_pressed = False

        
        if minus_state:
            minus_hold_time += 0.1
            if minus_hold_time >= 2.0:
                print("Back to menu")
                GPIO.output(led, GPIO.LOW)  
                break
            if not btn_minus_pressed:
                btn_minus_pressed = True
                if current_num > 0:
                    current_num -= 1
                    display_number(current_num)
                    GPIO.output(led, GPIO.HIGH)  # valid
                else:
                    
                    print("Minimum reached!")
                    blink_led_and_beep()
                    GPIO.output(led, GPIO.HIGH)  
        else:
            btn_minus_pressed = False
            minus_hold_time = 0

        time.sleep(0.1)

# --- main ---
while True:
    opt = input(
        "Choose the mode:\n\t1. 0 to 9 sequentially\n\t2.Reads a digit and display\n\t3.Button control mode\n\tq for quit\n"
    )
    if opt == '1':
        for j in range(10):
            display_number(j)
            GPIO.output(led, GPIO.HIGH)
            time.sleep(1)
        clear_display()
        GPIO.output(led, GPIO.LOW)
    elif opt == '2':
        while True:
            num = check_input()
            if num == -1:
                break
            display_number(num)
    elif opt == '3':
        button_control()
        clear_display()
    elif opt == 'q':
        print("End")
        break
    else:
        print("Invalid option!")
        blink_led_and_beep()

clear_display()
GPIO.output(led, GPIO.LOW)
GPIO.cleanup()