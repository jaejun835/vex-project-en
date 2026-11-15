## Drive motors

| Position | Port | Reversed | Cartridge |
|---|---|---|---|
| Front left | 1 | True | Green 18:1 |
| Rear left | 3 | True | Green 18:1 |
| Front right | 2 | False | Green 18:1 |
| Rear right | 4 | False | Green 18:1 |

Based on an X-drive with omni wheels mounted at 45 degrees
Left True and right False are provisional, check forward and sideways movement and rotation at low speed after mounting
If motor directions or wheel mounting angles differ, adjust the reversal settings and signs in the speed calculations

## Controller

| Input | Function |
|---|---|
| Left stick vertical (`axis3`) | Forward/reverse |
| Left stick horizontal (`axis4`) | Sideways movement |
| Right stick horizontal (`axis1`) | Turning left and right |
| Up/down buttons | Not assigned |
| L2 / L1 | Lift raising / lowering |
| R1 / R2 | Claw opening / closing |
| A | Register the lower lift reference position as 0 degrees |
| X | Register the closed claw reference position as -59 degrees |
| Left/right buttons | Claw rotation inputs, currently disabled with no motor assigned |

Maximum speed is 100%, the deadzone is 0 so small inputs pass through unchanged
Each stick input uses a signed square calculation for fine control near the center, full stick still reaches the maximum input
If combined inputs exceed the maximum, all four wheels are scaled down by the same ratio
`PERCENT` is a motor speed command unit, it does not represent a power consumption ratio or an exact ground speed

Drive motor maximum torque is 100%, the stopping mode is HOLD
When the calculated input is 0, stop is called to apply force to maintain position
With a deadzone of 0, residual stick input may prevent stopping after release
HOLD cannot completely eliminate movement due to inertia or maintain position without power
There is no acceleration limiting, check abrupt stopping impacts and heating on the actual robot

## Lift·Claw settings

Adjust the following settings in `main.py` to match the actual mechanism

- `LIFT_PORT_1`, `LIFT_PORT_2`, `CLAW_PORT`, `WRIST_PORT`: Lift on ports 6 and 7, claw on port 5, wrist is `None`.
- Each `GEARS`, `REVERSED`: Lift red 36:1 with left False and right True, claw green 18:1 and False require checking on the actual mechanism.
- `LIFT_LOWER_LIMIT`, `LIFT_UPPER_LIMIT`: Lower 0 degrees and upper -1400 degrees.
- `CLAW_CLOSED_LIMIT`, `CLAW_OPEN_LIMIT`: Closed -59 degrees and open -388 degrees.
- Each `SPEED`, `TORQUE`: Lift 100% and 100%, claw 40% and 30%.
- Each `ENABLED`: Lift and claw are `True`, wrist is `False`.

Place each mechanism at its physical reference position then register the lift with A and the claw with X before control is available
The reference buttons only label the current position with an angle, they do not move to find the physical home position
Both lift motor angles decrease while raising, the claw angle decreases while opening
Both lift motors stop when either reaches a travel limit, but position differences between them are not automatically corrected
Remeasure travel limits and reference positions after mechanism changes, the current values do not guarantee safety

Competition autonomous control and field control transitions have not been implemented yet
