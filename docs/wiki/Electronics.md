# Electronics

## Receiver port map (tractor)

| Port | Device | Notes |
|---|---|---|
| Motor A | JGB37-520 drive motor | Port rated **1 A**. Check the motor's stall current (see [Open items](Open-Items.md)) |
| Motor B | spare | Later: powered landing gear or a winch |
| Servo 1 | 9g 180° servo, steering | Set center trim and endpoint limits in the app |
| Servo 2 | 9g 180° servo, fifth-wheel release (stretch goal) | Needs a second 180° servo |
| Servo 3, 4 | spare | |
| LED 1 | LED hub → 2 headlights + 2 cab markers | 4 beads |
| LED 2 | LED hub → 2 tail/brake lights | |
| Power (XH2.54) | 3S 18650 pack → power switch → receiver | 11.1 V nominal (receiver accepts 7.4–12.6 V) |

## Limits (official spec)

- Each motor port: max 1 A at battery voltage.
- Servo ports run at 5 V. Each side's servo + LED ports share 2 A; servo + LED total is 3 A.
- Put the steering servo and the fifth-wheel servo on opposite sides.
- Total draw must stay under 3 A.

## Remote mapping (set in the CyberBrick app)

| Control | Function |
|---|---|
| Left stick Y | Throttle (Motor A) |
| Right stick X | Steering (Servo 1) |
| 3-position rocker | Lights off / running / full |
| Momentary button | Fifth-wheel release (stretch goal) |

## Where things go (hidden, per the scale-look rule)

- Receiver + core board: in the sleeper.
- Battery: side battery box outside the left rail, standing on edge.
- Power switch: reached through a battery-box or fuel-tank detail.
- Wires: inside the rails and body.

## Board safety rules (never break these)

- Never flash or erase the core board (no `esptool`). Bambu says third-party flashing bricks it.
- Never modify `boot.py` or `bbl/` on the board.
- Back up the whole board filesystem to `firmware/backup/<date>/` before writing any file to it.
- Keep the RC mapping in `firmware/rc_config.json`.
