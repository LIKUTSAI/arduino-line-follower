"""Illustrative two-sensor steering model. Inputs are normalized line detections."""

def steer(left_on_line, right_on_line):
    if left_on_line and right_on_line:
        return "forward"
    if left_on_line:
        return "left"
    if right_on_line:
        return "right"
    return "stop"


if __name__ == "__main__":
    cases = [(False, False, "stop"), (False, True, "right"),
             (True, False, "left"), (True, True, "forward")]
    for left, right, expected in cases:
        actual = steer(left, right)
        assert actual == expected, (left, right, actual, expected)
        print(int(left), int(right), actual)
