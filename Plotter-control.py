# Lab 7 - Plotter Control
# Zahra Ailan - 300389429

import machine, time
# Import necessary tools: 'machine' for hardware control, 'time' for delays.
from servo_translator import translate

# Initialize the three servo motors on their respective physical pins (GP0, GP1, GP2).
shoulder_servo = machine.PWM(machine.Pin(0))
elbow_servo = machine.PWM(machine.PWM(machine.Pin(1)))
wrist_servo = machine.PWM(machine.Pin(2))

# Set the control frequency to 50 Hz (standard signal frequency).
shoulder_servo.freq(50)
elbow_servo.freq(50)
wrist_servo.freq(50)

# Define the specific angles for the pen (wrist) up and down positions.
WRIST_UP_ANGLE = 0    # Lift the pen 
WRIST_DOWN_ANGLE = 30 # Drop the pen 


def move_servo_to_angle(servo, angle):
    """
    A helper function to move any servo to a desired angle.
    It takes care of the math (via translate) and sends the signal.
    """
    try:
        # Step 1: Convert the human-readable angle into a raw PWM number.
        duty_cycle = translate(angle) 
        # Step 2: Send the calculated PWM number to the servo's pin.
        servo.duty_u16(duty_cycle)
    except Exception as error:
               print("Servo movement error:", error)


def disable_all_servos():
    """M18: Turns off all servos and releases the control pins."""
    shoulder_servo.deinit()
    elbow_servo.deinit()
    wrist_servo.deinit()
    print("All servos disabled (M18).")


def parse_gcode_line(line):
    """
    Takes a raw string command (G-code) and turns it into a useful Python dictionary.
    """
    line = line.strip()

    # Ignore blank lines or lines that start with a semicolon (comments in G-code).
    if not line or line.startswith(";"):
        return None

    parts = line.split()
    # The first part is always the command (e.g., "G1", "M3")
    parsed = {"command": parts[0]}

    # Look at the rest of the line for angle data (S for Shoulder, E for Elbow)
    for part in parts[1:]:
        if part.startswith("S"):
            # Grab the number after the 'S' and store it as a float.
            parsed["shoulder"] = float(part[1:])
        elif part.startswith("E"):
            # Grab the number after the 'E' and store it as a float.
            parsed["elbow"] = float(part[1:])
    return parsed


def execute_gcode_command(parsed):
    """Executes one command based on the parsed dictionary."""

    if parsed is None: 
        return

    command = parsed["command"]

    if command == "G1": # G1 is the common move command (linear motion)
        if "shoulder" in parsed:
            move_servo_to_angle(shoulder_servo, parsed["shoulder"])
            # Small delay lets the servo start moving before the next command
            time.sleep_ms(40) 
        if "elbow" in parsed:
            move_servo_to_angle(elbow_servo, parsed["elbow"])
            time.sleep_ms(40)

    elif command == "M3": # M3: Pen Down (Start drawing)
        move_servo_to_angle(wrist_servo, WRIST_DOWN_ANGLE)
        # Longer delay to ensure the pen settles before movement continues
        time.sleep_ms(150)

    elif command == "M5": # M5: Pen Up (Stop drawing)
        move_servo_to_angle(wrist_servo, WRIST_UP_ANGLE)
        time.sleep_ms(150)

    elif command == "M18": # M18: Disable all motors
        disable_all_servos()

    else:
        # Let the user know if we received a command we don't recognize
        print("Unknown G-code command:", command)

    # A tiny pause between commands to keep the processor from getting overwhelmed
    time.sleep_ms(50)


def run_gcode_file(filename):
    """Opens the specified G-code file and runs all the instructions inside."""
    print("Starting execution of file:", filename)

    try:
        # Open the file for reading ('r')
        with open(filename, "r") as file:
            for line in file:
                # 1. turn the text line into a dictionary
                parsed_line = parse_gcode_line(line)
                # 2. Execute the action based on the dictionary
                execute_gcode_command(parsed_line)

    except OSError:
        # If the file isn't found or can't be opened.
        print("Error: Could not open file (check file name and spelling):", filename)

    except Exception as error:
        # Catch any other unexpected issues during the file execution
        print("Unexpected error during file run:", error)

    # Always disable servos at the end, regardless of success or failure.
    disable_all_servos()
    print("Finished processing file:", filename)


# Start the entire process by running the file called "line.gcode"
run_gcode_file("line.gcode")