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

默认运行遥操作

lerobot-teleoperate \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --robot.enable_camera_observation=true \
  --teleop.type=omega7_teleop \
  --teleop.id=omega7 \
  --fps=20
  
带相机的遥操作
lerobot-teleoperate \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --robot.cameras='{cam_head: {type: intelrealsense, serial_number_or_name: "135522078943", width: 640, height: 480, fps: 30}}' \
  --teleop.type=omega7_teleop \
  --teleop.id=omega7 \
  --fps=20 \
  --display_data=true

lerobot-teleoperate \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --robot.control_mode=delta_eef \
  --robot.enable_motion=true \
  --robot.use_gripper=true \
  --robot.enable_gripper=true \
  --robot.enable_camera_observation=true \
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

## Record Example

采集数据遥操作
```bash
export HF_USER=hauser1102

lerobot-record \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --robot.cameras='{cam_head: {type: intelrealsense, serial_number_or_name: "135522078943", width: 640, height: 480, fps: 30}}' \
  --teleop.type=omega7_teleop \
  --teleop.id=omega7 \
  --dataset.repo_id=${HF_USER}/test \
  --dataset.num_episodes=10 \
  --dataset.single_task="Grab the red cube" \
  --dataset.streaming_encoding=true \
  --dataset.encoder_threads=2 \
  --dataset.fps=20 \
  --play_sounds=false \
  --dataset.push_to_hub=True \
  --dataset.episode_time_s=30 \
  --dataset.reset_time_s=4
```
  
## 通过运行以下命令来获取：
echo https://hugging-face.cn/datasets/${HF_USER}/so101_test

## 也可以手动运行以下命令将本地数据集推送到 Hub：
hf upload ${HF_USER}/record-test ~/.cache/huggingface/lerobot/{repo-id} --repo-type dataset

## 记录期间的键盘控制
使用键盘快捷键控制数据记录流程

按 右箭头 (→)：提前停止当前回合或重置时间，并进入下一个回合。
按 左箭头 (←)：取消当前回合并重新录制。
按 退出键 (ESC)：立即停止会话、编码视频并上传数据集。

## 可以通过运行以下命令或使用 API 示例在您的机器人上重放第一个回合：
lerobot-replay \
  --robot.type=lerobot_robot_realman \
  --robot.ip=192.168.1.18 \
  --dataset.repo_id=${HF_USER}/record-test \
  --dataset.episode=0 # choose the episode you want to replay
