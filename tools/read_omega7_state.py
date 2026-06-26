#!/usr/bin/env python3

import argparse
import time

import numpy as np

from lerobot_teleoperator_omega7_teleop.omega7_device import Omega7Device


def main():
    parser = argparse.ArgumentParser(description="Read Omega7 device state continuously.")
    parser.add_argument("--base-z-angle-deg", type=float, default=0.0)
    parser.add_argument("--hz", type=float, default=10.0)
    args = parser.parse_args()

    device = Omega7Device(force_enabled=False)
    device.open()

    if args.base_z_angle_deg != 0.0:
        device.set_base_angle_z_deg(args.base_z_angle_deg)

    print(f"Omega7 connected: {device.get_system_name()}")
    print(f"Polling at {args.hz:.1f} Hz. Press Ctrl+C to stop.")
    print("Capturing zero pose from current device state...")

    zero_pos = np.asarray(device.get_position() or [0.0, 0.0, 0.0], dtype=np.float64)
    zero_ori = np.asarray(device.get_orientation_rad() or [0.0, 0.0, 0.0], dtype=np.float64)
    print(
        "zero_pos(m)=", np.round(zero_pos, 6).tolist(),
        "zero_ori(rad)=", np.round(zero_ori, 6).tolist(),
        flush=True,
    )

    period = 1.0 / max(args.hz, 1e-6)

    try:
        while True:
            pos = np.asarray(device.get_position() or [0.0, 0.0, 0.0], dtype=np.float64)
            ori = np.asarray(device.get_orientation_rad() or [0.0, 0.0, 0.0], dtype=np.float64)
            grip = float(device.get_gripper_gap() or 0.0)
            button = bool(device.get_button_state(0))
            delta_pos_cm = (pos - zero_pos) * 100.0
            delta_ori = ori - zero_ori

            print(
                "pos(m)=", np.round(pos, 6).tolist(),
                "delta_pos(cm)=", np.round(delta_pos_cm, 3).tolist(),
                "ori(rad)=", np.round(ori, 6).tolist(),
                "delta_ori(rad)=", np.round(delta_ori, 4).tolist(),
                "gripper=", round(grip, 4),
                "button=", button,
                flush=True,
            )
            time.sleep(period)
    except KeyboardInterrupt:
        pass
    finally:
        device.close()


if __name__ == "__main__":
    main()
