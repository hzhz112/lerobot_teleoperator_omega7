from __future__ import annotations

from ctypes import byref, c_double
import time


class Omega7Device:
    def __init__(self, force_enabled: bool = False):
        self.device_id = -1
        self.force_enabled = force_enabled
        self.is_connected = False
        self._dhd = None

        self.pos = [0.0, 0.0, 0.0] #位置
        self.velocity = [0.0, 0.0, 0.0] #速度
        self.orientation = [0.0, 0.0, 0.0] #旋转
        self.force = [0.0, 0.0, 0.0] #力

    def _require_sdk(self):
        if self._dhd is not None:
            return self._dhd

        try:
            from forcedimension_core import dhd
        except ImportError as exc:
            raise ImportError(
                "Omega7 requires the Force Dimension Python SDK package "
                "`forcedimension_core` to be installed."
            ) from exc

        self._dhd = dhd
        return dhd

    def open(self) -> bool:
        dhd = self._require_sdk()

        self.device_id = dhd.open()
        if self.device_id == -1:
            raise RuntimeError(f"Failed to open Omega7: {dhd.errorGetLastStr()}")

        if self.force_enabled and dhd.enableForce(enable=True, ID=self.device_id) == -1:
            raise RuntimeError(f"Failed to enable Omega7 force: {dhd.errorGetLastStr()}")

        if dhd.setGravityCompensation(enable=True, ID=self.device_id) == -1:
            raise RuntimeError(
                f"Failed to enable Omega7 gravity compensation: {dhd.errorGetLastStr()}"
            )

        dhd.setForceAndGripperForce([0.0, 0.0, 0.0], 0.0)
        time.sleep(0.05)
        dhd.setForceAndGripperForce([0.0, 0.0, 0.0], 0.0)
        self.is_connected = True
        return True

    def close(self) -> None:
        if not self.is_connected:
            return

        dhd = self._require_sdk()
        try:
            dhd.setForceAndGripperForce([0.0, 0.0, 0.0], 0.0)
        except Exception:
            pass
        dhd.close(self.device_id)
        self.is_connected = False

    def get_system_name(self) -> str | None:
        if not self.is_connected:
            return None
        return self._require_sdk().getSystemName()

    def get_position(self) -> list[float] | None:
        if not self.is_connected:
            return None
        dhd = self._require_sdk()
        if dhd.getPosition(out=self.pos) == -1:
            raise RuntimeError(f"Failed to read Omega7 position: {dhd.errorGetLastStr()}")
        return self.pos.copy()

    def get_velocity(self) -> list[float] | None:
        if not self.is_connected:
            return None
        dhd = self._require_sdk()
        if dhd.getLinearVelocity(out=self.velocity) == -1:
            raise RuntimeError(f"Failed to read Omega7 velocity: {dhd.errorGetLastStr()}")
        return self.velocity.copy()

    def get_orientation_rad(self) -> list[float] | None:
        if not self.is_connected:
            return None
        dhd = self._require_sdk()
        if dhd.getOrientationRad(out=self.orientation) == -1:
            raise RuntimeError(f"Failed to read Omega7 orientation: {dhd.errorGetLastStr()}")
        return self.orientation.copy()

    def get_button_state(self, index: int = 0) -> bool:
        if not self.is_connected:
            return False
        return bool(self._require_sdk().getButton(index=index))

    def get_gripper_gap(self) -> float | None:
        if not self.is_connected:
            return None

        dhd = self._require_sdk()
        min_raw_gap = 0.0003
        max_raw_gap = 0.027
        gap_range = max_raw_gap - min_raw_gap

        gap = c_double(0.0)
        if dhd.getGripperGap(byref(gap)) == -1:
            raise RuntimeError(f"Failed to read Omega7 gripper gap: {dhd.errorGetLastStr()}")

        raw_value = gap.value
        if gap_range <= 0:
            return 0.0

        normalized = (raw_value - min_raw_gap) / gap_range
        return max(0.0, min(1.0, normalized))

    def set_force(self, force: list[float]) -> bool:
        if not self.is_connected or not self.force_enabled:
            return False
        dhd = self._require_sdk()
        self.force = list(force)
        if dhd.setForce(self.force) == -1:
            raise RuntimeError(f"Failed to set Omega7 force: {dhd.errorGetLastStr()}")
        return True

    def set_force_and_gripper_force(self, force: list[float], gripper_force: float = 0.0) -> bool:
        if not self.is_connected or not self.force_enabled:
            return False
        dhd = self._require_sdk()
        self.force = list(force)
        if dhd.setForceAndGripperForce(self.force, gripper_force) == -1:
            raise RuntimeError(
                f"Failed to set Omega7 force/gripper force: {dhd.errorGetLastStr()}"
            )
        return True

    def set_base_angle_z_deg(self, angle_deg: float) -> bool:
        if not self.is_connected:
            return False
        dhd = self._require_sdk()
        if dhd.setBaseAngleZDeg(angle_deg, self.device_id) == -1:
            raise RuntimeError(f"Failed to set Omega7 base angle: {dhd.errorGetLastStr()}")
        return True
