# Arduino line follower

An Arduino Uno uses infrared reflectance sensors to steer a two-wheel robot along a marked track. The interesting part of the design is the feedback loop. The controller never needs a map of the route. It reads the surface under the front sensors, changes the relative drive to the wheels, then checks whether that correction brought the line back under the chassis.

![Top view of the robot with the infrared sensor pair ahead of the wheels, the Arduino Uno in the center, and the motor driver behind it](docs/robot-overview.png)

*Figure 1. Component placement for the two-sensor example. The drawing illustrates how the parts interact. Sensor spacing and chassis dimensions are schematic.*

## Following the edge of a turn

Imagine the robot entering a left-hand bend. The left sensor still sees the line while the right sensor moves over the surrounding surface. The example controller requests a left correction. A motor driver can implement this by reducing drive to the left wheel relative to the right. As the chassis turns, the sensors sweep back toward the track. When both detect the line again, the controller requests forward travel.

This arrangement makes sensor placement part of the control design. Sensors mounted ahead of the driven wheels encounter a bend before the wheel axle reaches it. The distance between the sensors matters just as much. The example below assumes a centered line wide enough to cover both sensing spots. If a robot is built with sensors straddling a narrow line, a centered robot can instead produce two background readings. That build needs a different interpretation of the same two bits.

## Hardware responsibilities

| Part | Role in the loop | Practical check |
|---|---|---|
| Infrared sensors | Distinguish the line from its background at two locations | Record each channel over both surfaces at the mounted height. |
| Arduino Uno | Convert the two readings into a steering request | Move the track left and right under the stationary chassis and check the selected direction. |
| Motor driver | Apply separate drive commands to the wheels | Check channel assignment before testing a turn. |
| Two DC motors | Convert a difference in wheel speed into a change of heading | Check that a forward request moves both wheels in the intended direction. |

## The steering rule

The [runnable example](src/steering.py) starts after the electrical sensor readings have been normalized. A value of **1** means that sensor sees the line. This convention lets the decision table be tested independently of whether a particular sensor module reports detection with a high or low voltage.

| Left | Right | Request | Interpretation under the example geometry |
|---:|---:|---|---|
| 0 | 0 | Stop | Both sensors see background. Further travel could increase the distance from the track. |
| 0 | 1 | Right | The track is under the right sensor. |
| 1 | 0 | Left | The track is under the left sensor. |
| 1 | 1 | Forward | Both sensors see the line. |

Stopping on a lost line is a deliberate choice for this demonstration. A search routine that turns toward the last detection could reacquire a broken track, but it would need a timeout and a way to distinguish a deliberate finish from a gap. The four-state rule makes the response to each input easy to inspect. It also exposes an ambiguity: a wide intersection and a centered, wide line can both produce the forward command.

## Verification results

The companion software model was executed against all four binary input combinations. Each case checked the returned command against an explicit expectation. **All four assertions passed.** The [captured console output](results/steering-test.txt) lists the left bit, right bit and observed command in that order.

This result establishes the mapping implemented in the example. Vehicle speed, cornering radius and recovery time depend on the physical robot. Motor mismatch can introduce drift even when the software requests forward motion, and two cars with identical decision tables can behave differently if their sensors are mounted at different heights.

## Reproduce the software check

From the repository root, run the following with Python 3. The demonstration uses the standard library and requires no motor or sensor connection.

```sh
python3 src/steering.py
```

The first case prints `0 0 stop`. The two single-detection cases print opposite steering commands, and the final case prints `1 1 forward`. A mismatch raises an assertion. This Python file is a companion model prepared for the portfolio. The original Arduino sketch, pin assignments and PWM settings are outside this release.

## Evaluating the physical build

A useful track test starts with a straight segment followed by a bend of known radius. Record the line width, sensor spacing, sensor height and drive setting before changing anything. For each pass, record whether the robot completes the bend, whether both sensors lose the line, and how long the robot takes to regain stable tracking. Repeat with the same track and speed before comparing controller changes.

One particularly informative failure is steering farther away from the line immediately after the first asymmetric reading. Checking the sensor bits and then the wheel response separately distinguishes a left/right sensor swap from a motor-channel swap. If the first correction points the right way but the vehicle repeatedly crosses the line, the size of the correction and the sampling interval become more useful quantities to examine.

## Repository guide

- [Robot overview](docs/robot-overview.png) — mobile-friendly image of the component arrangement.
- [Steering model](src/steering.py) — decision rule and exhaustive binary-input checks.
- [Verification output](results/steering-test.txt) — output captured from running the model.
