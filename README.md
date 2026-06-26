# lerobot_teleoperator_omega7_teleop

Omega7 teleoperator plugin package for LeRobot.

## Install

```bash
pip install draccus
pip install -e /media/medrob/SSD2t/hzh_workspace/lerobot_teleoperator_omega7_teleop
```

This plugin also requires the Force Dimension Python SDK package:

```bash
pip install forcedimension_core
```

## Exposed classes

- `Omega7TeleopConfig`
- `Omega7Teleop`

## What it does

- Connects directly to a Force Dimension Omega7 device
- Calibrates a zero pose on connect
- Converts Omega7 motion into a LeRobot `{"action": ...}` vector
- Can send optional 3D force feedback back to the Omega7

## Output action format

This plugin is designed to work with the local LeRobot `realman` robot implementation.

- `use_gripper=false`: `action = [x, y, z, rx, ry, rz]`
- `use_gripper=true`: `action = [x, y, z, rx, ry, rz, gripper]`
- `use_gripper=true` and `use_dummy_action=true`: `action = [x, y, z, rx, ry, rz, dummy, gripper]`

## Example

```bash

默认运行

lerobot-teleoperate \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --teleop.type=omega7_teleop \
  --teleop.id=omega7 \
  --fps=20



lerobot-teleoperate \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --robot.control_mode=delta_eef \
  --robot.enable_motion=true \
  --robot.use_gripper=true \
  --robot.enable_gripper=true \
  --robot.enable_camera_observation=false \
  --robot.connection_level=3 \
  --robot.delta_eef_position_scale="[4.0,4.0,4.0]" \
  --robot.delta_eef_rotation_scale="[1.5.0,1.5,1.5]" \
  --robot.delta_eef_position_axis_order="[0,1,2]" \
  --robot.delta_eef_position_axis_sign="[1.0,1.0,1.0]" \
  --teleop.type=omega7_teleop \
  --teleop.id=omega7 \
  --teleop.use_gripper=true \
  --fps=20
```

## Main config knobs

- `force_enabled`: enable Omega7 force output
- `base_z_angle_deg`: apply Force Dimension base Z rotation
- `target_pose`: Realman zero/reference pose in meters/radians
- `position_scale_factor`: XYZ mapping scale from Omega7 to robot
- `orientation_scale_factor`: rotation mapping scale
- `gripper_open_value` / `gripper_close_value`: output range for robot gripper
- `gripper_invert`: invert Omega7 gripper direction
- `force_feedback_source`: optional feedback key to read from `send_feedback`
- `feedback_force_scale`: scale for incoming feedback force
- `max_feedback_force`: clip force magnitude per axis
