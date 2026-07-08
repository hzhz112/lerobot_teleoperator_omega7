from typing import Any

import numpy as np
from lerobot.teleoperators.teleoperator import Teleoperator
from lerobot.types import RobotAction
from lerobot.utils.decorators import check_if_already_connected, check_if_not_connected

from .config_omega7_teleop import Omega7TeleopConfig
from .omega7_device import Omega7Device


class Omega7Teleop(Teleoperator):
    config_class = Omega7TeleopConfig
    name = "omega7_teleop"

    def __init__(self, config: Omega7TeleopConfig):
        super().__init__(config)
        self.config = config
        self._is_connected = False
        self._is_calibrated = False
        self.device: Omega7Device | None = None
        self._master_zero_pose: np.ndarray | None = None

    def _action_keys(self) -> list[str]:
        keys = ["x", "y", "z", "rx", "ry", "rz"]
        if self.config.use_gripper:
            keys.append("gripper")
        return keys

    @property
    def action_features(self) -> dict[str, Any]:
        return {key: float for key in self._action_keys()}

    @property
    def feedback_features(self) -> dict[str, Any]:
        return {}

    @property
    def is_connected(self) -> bool:
        return self._is_connected

    @check_if_already_connected
    def connect(self, calibrate: bool = True) -> None:
        self.device = Omega7Device(force_enabled=self.config.force_enabled)
        self.device.open()
        if self.config.base_z_angle_deg != 0.0:
            self.device.set_base_angle_z_deg(self.config.base_z_angle_deg)
        self._is_connected = True
        if calibrate and not self.is_calibrated:
            self.calibrate()
        self.configure()

    @property
    def is_calibrated(self) -> bool:
        return self._is_calibrated and self._master_zero_pose is not None

    def calibrate(self) -> None:
        pose6, _ = self._read_pose_and_gripper()
        self._master_zero_pose = pose6.copy()
        self._is_calibrated = True

    def configure(self) -> None:
        pass

    def _read_pose_and_gripper(self) -> tuple[np.ndarray, float]:
        if self.device is None:
            raise RuntimeError("Omega7 device is not connected.")

        position = self.device.get_position() or [0.0, 0.0, 0.0]
        orientation = self.device.get_orientation_rad() or [0.0, 0.0, 0.0]
        gripper = float(self.device.get_gripper_gap() or 0.0)

        pose6 = np.asarray(position + orientation, dtype=np.float32)
        return pose6, gripper

    @check_if_not_connected
    def get_action(self) -> RobotAction:
        if self._master_zero_pose is None:
            raise RuntimeError("Omega7Teleop is not calibrated.")

        current_pose6, gripper = self._read_pose_and_gripper()
        delta_pose6 = current_pose6 - self._master_zero_pose

        if self.config.use_gripper:
            action = np.concatenate(
                [delta_pose6, np.asarray([gripper], dtype=np.float32)],
                axis=0,
            )
        else:
            action = delta_pose6
        return {key: float(value) for key, value in zip(self._action_keys(), action.tolist(), strict=True)}

    @check_if_not_connected
    def send_feedback(self, feedback: dict[str, Any]) -> None:
        pass

    @check_if_not_connected
    def disconnect(self) -> None:
        if self.device is not None:
            self.device.close()
        self.device = None
        self._master_zero_pose = None
        self._is_calibrated = False
        self._is_connected = False
