from dataclasses import dataclass
from pathlib import Path

from lerobot.teleoperators.config import TeleoperatorConfig


@TeleoperatorConfig.register_subclass("omega7_teleop")
@dataclass(kw_only=True)
class Omega7TeleopConfig(TeleoperatorConfig):
    id: str | None = "omega7"
    calibration_dir: Path | None = None

    force_enabled: bool = False
    base_z_angle_deg: float = 90.0
    use_gripper: bool = True
