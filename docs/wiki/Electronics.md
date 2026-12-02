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

- Receiver + core board: on the electronics tray in the sleeper (x −278 … −172, on the rail tops between the
  splice-2 crossmember and the motor plate). Mounted like the official Truck: core board down between 4 posts,
  connectors up, centred at x −215. Lift the sleeper off to reach every plug.
- Tray wire slots: **front** (x −186 … −176: motor leads, steering servo and front lights come up between the
  rails ahead of the motor plate), **rear** (x −256 … −246: tail lights, down through the splice-2 arch),
  **left** (battery cable from the switch). Zip-tie slot pairs hold the front and rear bundles.
- Battery: step box outside the left rail right under the cab door, behind the front fender (x −173 … −66), standing on edge.
  The disconnect handle comes out of its rear wall; the fuel tank behind it must leave room for it.
  The cover is magnet-held: pull it off to swap the pack.
- Power switch: the CyberBrick power switch board is screwed inside the box's rear end. A printed red
  "battery disconnect" handle on its slide knob sticks out of the box's back wall, like the cut-off
  switch on a real truck, so you switch on without opening anything.
- Power path: pack lead → switch (inside the box) → XH cable out through the hole in the box's inner wall
  below the rail → up between the rails → receiver in the sleeper. That run is ≈ 120 mm, longer than the
  kit's 100 mm XH cable (see [Open items](Open-Items.md)).
- Wires: inside the rails and body.

## Board safety rules (never break these)

- Never flash or erase the core board (no `esptool`). Bambu says third-party flashing bricks it.
- Never modify `boot.py` or `bbl/` on the board.
- Back up the whole board filesystem to `firmware/backup/<date>/` before writing any file to it.
- Keep the RC mapping in `firmware/rc_config.json`.
