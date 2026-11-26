#region VEXcode Generated Robot Configuration
from vex import *
import urandom
import math

# Brain should be defined by default
brain=Brain()

# Robot configuration code


# wait for rotation sensor to fully initialize
wait(30, MSEC)


# Make random actually random
def initializeRandomSeed():
    wait(100, MSEC)
    random = brain.battery.voltage(MV) + brain.battery.current(CurrentUnits.AMP) * 100 + brain.timer.system_high_res()
    urandom.seed(int(random))
      
# Set random seed 
initializeRandomSeed()


def play_vexcode_sound(sound_name):
    # Helper to make playing sounds from the V5 in VEXcode easier and
    # keeps the code cleaner by making it clear what is happening.
    print("VEXPlaySound:" + sound_name)
    wait(5, MSEC)

# add a small delay to make sure we don't print in the middle of the REPL header
wait(200, MSEC)
# clear the console to make sure we don't have the REPL in the console
print("\033[2J")

#endregion VEXcode Generated Robot Configuration
from vex import *

brain = Brain()
controller = Controller(PRIMARY)

# X-drive starts with the left side reversed and the right side in the default direction
# Check each wheel at low speed after mounting, these directions are provisional
# Using green cartridges so the gear ratio is set to 18:1
left_front = Motor(Ports.PORT1, GearSetting.RATIO_18_1, False)
left_rear = Motor(Ports.PORT3, GearSetting.RATIO_18_1, False)
right_front = Motor(Ports.PORT2, GearSetting.RATIO_18_1, True)
right_rear = Motor(Ports.PORT4, GearSetting.RATIO_18_1, True)
drive_motors = [left_front, left_rear, right_front, right_rear]
DRIVE_TORQUE = 100

for motor in drive_motors:
    motor.set_stopping(HOLD)
    motor.set_max_torque(DRIVE_TORQUE, PERCENT)

# Deadzone is 0 so small inputs pass through unchanged.
DEADZONE = 0
# Maximum speed is fixed at 100%
speed_limit = 100

# Claw on port 5, left lift pulley on port 6, right lift pulley on port 7
# No separate motor has been assigned for claw rotation yet
LIFT_PORT_1 = Ports.PORT6
LIFT_PORT_2 = Ports.PORT7
CLAW_PORT = Ports.PORT11
WRIST_PORT = None

# Keep the pulley directions confirmed during measurement
# For both motors REVERSE raises the lift and decreases the angle
LIFT_LEFT_REVERSED = False
LIFT_RIGHT_REVERSED = True
# The claw also opens with REVERSE, and closes with FORWARD
CLAW_REVERSED = True
WRIST_REVERSED = False

# The lift uses red cartridges, check the actual claw and wrist cartridges before changing them
LIFT_GEARS = GearSetting.RATIO_36_1
CLAW_GEARS = GearSetting.RATIO_18_1 ########################### !!Uncertain so needs checking!! #################################
WRIST_GEARS = GearSetting.RATIO_18_1

# At the lower lift reference position press A to register both motors at 0
LIFT_LOWER_LIMIT = 0
LIFT_UPPER_LIMIT = -1400
# Block control of both pulleys until A is pressed
lift_ready = False
WRIST_MAX_DEG = None

# Set to True only for mechanisms with verified ports, directions, travel ranges and starting positions
LIFT_ENABLED = True
CLAW_ENABLED = True
WRIST_ENABLED = False

# The lift uses the speed/torque setting of 100% that the user confirmed could raise it
# Stopping may be delayed at the end so the -1400 degree limit needs verification on the actual mechanism
LIFT_SPEED = 100
CLAW_SPEED = 70
WRIST_SPEED = 15

# Torque limit to reduce excessive force when blocked
# These values are not guaranteed to be safe for the gears so verify them for the mechanism
LIFT_TORQUE = 100
CLAW_TORQUE = 100
WRIST_TORQUE = 20


def apply_deadzone(value):
    # abs gives the magnitude without the sign so small forward and reverse inputs are filtered together
    return 0 if abs(value) < DEADZONE else value


def command_motor(motor, speed):
    # Use stop when the value is 0 to stop with the configured BRAKE/HOLD mode
    if speed == 0:
        motor.stop()
    else:
        motor.spin(FORWARD, speed, PERCENT)


def create_motors(ports, gears, reversed_direction, torque, stopping):
    # Return an empty list so driving remains available even with unconfigured mechanisms
    if any(port is None for port in ports):
        return []
    motors = []
    for port in ports:
        motor = Motor(port, gears, reversed_direction)
        motor.set_max_torque(torque, PERCENT)
        motor.set_stopping(stopping)
        motors.append(motor)
    return motors


# The lift and rotation axis apply force to maintain their current positions when the buttons are released
# Even HOLD cannot support the load without power so mechanical support is needed
lift_left = Motor(LIFT_PORT_1, LIFT_GEARS, LIFT_LEFT_REVERSED)
lift_right = Motor(LIFT_PORT_2, LIFT_GEARS, LIFT_RIGHT_REVERSED)
lift_motors = [lift_left, lift_right]
for motor in drive_motors:
    motor.set_stopping(COAST)
    motor.set_max_torque(DRIVE_TORQUE, PERCENT)
# The claw uses BRAKE for now but its ability to keep gripping an object is uncertain so #################################### Needs review ##########################################
claw_motors = create_motors(
    [CLAW_PORT], CLAW_GEARS, CLAW_REVERSED, CLAW_TORQUE, BRAKE
)
wrist_motors = create_motors(
    [WRIST_PORT], WRIST_GEARS, WRIST_REVERSED, WRIST_TORQUE, HOLD
)


def set_reference(motors, enabled, maximum):
    # Only records the current position as 0, does not move to find the physical home position
    # Place the mechanism at the designated reference position each time the program runs
    if enabled and maximum is not None and maximum > 0:
        for motor in motors:
            motor.set_position(0, DEGREES)


# Confirm the physical lift reference position and register it with A
# The claw uses button control without angle limits or reference registration
set_reference(wrist_motors, WRIST_ENABLED, WRIST_MAX_DEG)


def control_limited(motors, enabled, maximum,
                    positive_button, negative_button, speed):
    if not motors:
        return
    if not enabled or maximum is None or maximum <= 0:
        for motor in motors:
            motor.stop()
        return

    # Stop when both buttons are pressed or both are released
    if positive_button == negative_button:
        output = 0
    elif positive_button:
        # With two motors such as the lift stop both when either reaches the upper limit
        at_limit = any(m.position(DEGREES) >= maximum for m in motors)
        output = 0 if at_limit else speed
    else:
        # The lower limit is 0 degrees and returning in the opposite direction is allowed even at a limit
        at_limit = any(m.position(DEGREES) <= 0 for m in motors)
        output = 0 if at_limit else -speed
    for motor in motors:
        command_motor(motor, output)


def show_speed():
    controller.screen.clear_row(1)
    controller.screen.set_cursor(1, 1)
    controller.screen.print("Speed:", speed_limit, "%")

    controller.screen.clear_row(2)
    controller.screen.set_cursor(2, 1)
    controller.screen.print("Lift: READY" if lift_ready else "Lift: press A")

    controller.screen.clear_row(3)
    controller.screen.set_cursor(3, 1)
    controller.screen.print("Claw: NO ANGLE LIMIT")


def confirm_lift_reference():
    global lift_ready

    # Register only once per run to prevent accidental registration again after moving
    if lift_ready or not LIFT_ENABLED:
        return
    if controller.buttonL1.pressing() or controller.buttonL2.pressing():
        return

    # Place it at the same physical lower position used when pressing A during measurement and register
    # Does not lower automatically, records the current position as 0 degrees
    for motor in lift_motors:
        motor.stop()
        motor.set_position(LIFT_LOWER_LIMIT, DEGREES)
    lift_ready = True
    show_speed()


def control_lift():
    if not LIFT_ENABLED or not lift_ready:
        for motor in lift_motors:
            motor.stop()
        return

    up = controller.buttonL2.pressing()
    down = controller.buttonL1.pressing()    
    output = 0

    if up and not down:
        # Both angles decrease while raising
        # Stop both if either reaches -1400 degrees to avoid tilting the mechanism
        if all(m.position(DEGREES) > LIFT_UPPER_LIMIT for m in lift_motors):
            output = -LIFT_SPEED
    elif down and not up:
        # Angles increase while lowering and both stop if either reaches 0 degrees
        if all(m.position(DEGREES) < LIFT_LOWER_LIMIT for m in lift_motors):
            output = LIFT_SPEED

    # Releasing both buttons or pressing both sets output to 0 and stops with HOLD
    # This limits the end positions, it does not automatically synchronize the heights of both sides
    for motor in lift_motors:
        command_motor(motor, output)

def control_claw():
    if not claw_motors:
        return

    opening = controller.buttonR1.pressing()
    closing = controller.buttonR2.pressing()

    # With no angle limits do not keep pressing against a mechanical stop
    # Torque is still limited but this does not guarantee protection from damage
    for motor in claw_motors:
        if not CLAW_ENABLED or opening == closing:
            motor.stop()
        elif opening:
            motor.spin(REVERSE, CLAW_SPEED, PERCENT)
        else:
            motor.spin(FORWARD, CLAW_SPEED, PERCENT)


# Each time the program starts register only the pulley reference with A
controller.buttonA.pressed(confirm_lift_reference)

# Maximum speed is fixed so the up/down buttons are not assigned speed adjustment
show_speed()

def driver_control (): 

    while True:
        # Left stick: forward/reverse and sideways movement, right stick horizontal: rotation
        forward = apply_deadzone(controller.axis4.position())
        strafe = apply_deadzone(controller.axis3.position())
        turn = apply_deadzone(controller.axis1.position())
    
        # Small stick movements stay gentle, full stick still reaches the maximum input
        forward = forward * abs(forward) / 100
        strafe = strafe * abs(strafe) / 100
        turn = turn * abs(turn) / 100
        turn = turn * 0.5  
    
        # Assumes a standard 45 degree X-drive with omni wheels
        # With turn set to 0, positive strafe drives front left and rear right forward
        front_left_speed = forward + strafe + turn
        front_right_speed = forward - strafe - turn 
        rear_left_speed = forward - strafe + turn
        rear_right_speed = forward + strafe - turn
    
        # Scale all four wheels together so combined inputs stay within the speed limit
        largest = max(
            abs(front_left_speed), abs(front_right_speed),
            abs(rear_left_speed), abs(rear_right_speed), 100
        )
        front_left_speed = front_left_speed / largest * speed_limit
        front_right_speed = front_right_speed / largest * speed_limit
        rear_left_speed = rear_left_speed / largest * speed_limit
        rear_right_speed = rear_right_speed / largest * speed_limit
        command_motor(left_front, front_left_speed)
        command_motor(right_front, front_right_speed)
        command_motor(left_rear, rear_left_speed)
        command_motor(right_rear, rear_right_speed)
    
        # L2 raises / L1 lowers. Release the button to stop
        control_lift()
        
        
        # The claw moves while a button is held without angle limits
        control_claw()
        
        # Left directional button: up / right directional button: down
        control_limited(
           wrist_motors, WRIST_ENABLED, WRIST_MAX_DEG,
            controller.buttonLeft.pressing(),
            controller.buttonRight.pressing(),
            WRIST_SPEED
        )
        wait(20, MSEC)
        
        def move_wheels(directions, degrees, speed):
    # Motor order: front left, rear left, front right, rear right.
    for motor, direction in zip(drive_motors, directions):
        motor.spin_for(direction, degrees, DEGREES, speed, PERCENT, wait=False)

    # Wait for all four wheels before starting the next move.
    while not all(motor.is_done() for motor in drive_motors):
        wait(10, MSEC)


    def autonomous():
        global lift_ready
    
        # Fully lower the cascade before starting Timed Run.
        # Record this starting position as zero for driver control.
        for motor in lift_motors:
            motor.set_position(0, DEGREES)
        lift_ready = True
    
        forward = [FORWARD, FORWARD, FORWARD, FORWARD]
        backward = [REVERSE, REVERSE, REVERSE, REVERSE]
        left = [REVERSE, FORWARD, FORWARD, REVERSE]
    
        # Move forward and back twice to switch the mechanical toggle.
        # Each reverse move is 15% longer than the forward move.
        for _ in range(2):
            move_wheels(forward, 100, 25)
            move_wheels(backward, 115, 25)
    
        # Start raising the cascade, then strafe left while it rises.
        for motor in lift_motors:
            motor.spin_for(REVERSE, 100, DEGREES, LIFT_SPEED, PERCENT, wait=False)
    
        move_wheels(left, 270, 30)
    
        # Hold the cascade at its raised position before approaching.
        while not all(motor.is_done() for motor in lift_motors):
            wait(10, MSEC)
        for motor in lift_motors:
            motor.stop(HOLD)
    
        # Move forward, then open the claw in the same direction as R1.
        move_wheels(forward, 150, 25)
    
        if CLAW_ENABLED and claw_motors:
            claw = claw_motors[0]
            claw.spin(REVERSE, 30, PERCENT)
            wait(300, MSEC)
            claw.stop()
    
        
def autonomous ():
    brain.screen.print("AUTON START")
    
competition = Competition(driver_control, autonomous)
    