"""Task-specific scripted policy for the clean LIBERO demonstration."""
from __future__ import annotations

import numpy as np
from harness.math_kinematics import quat_multiply, quat_orientation_error_aa
from harness.policy_protocol import BasePolicy


class SpatialPolicy(BasePolicy):
    family = "rsi"
    control_mode = "osc_delta_eef"

    def __init__(self, label="base", grip_height=0.958, rim_offset=0.040, release_height=0.965,
                 close_steps=15, horizontal_axis=0, direction=-1.0, gain=22.0, center_mode=0,
                 lift_height=1.07):
        self.policy_id = "spatial_" + label
        self.grip_height = float(grip_height)
        self.rim_offset = float(rim_offset)
        self.release_height = float(release_height)
        self.close_steps = int(close_steps)
        self.horizontal_axis = int(horizontal_axis)
        self.direction = float(direction)
        self.gain = float(gain)
        self.center_mode = int(center_mode)
        self.lift_height = float(lift_height)

    def reset(self, task_meta):
        self.phase = 0
        self.counter = 0
        self.waypoints = None

    def act(self, obs):
        xyz = np.asarray(obs["eef_pos"])
        if self.waypoints is None:
            bowl, plate = locate_bowl_and_plate(obs, self.center_mode)
            offset = np.zeros(2)
            offset[self.horizontal_axis] = self.direction * self.rim_offset
            grasp = (bowl + offset).tolist()
            place = (plate + offset).tolist()
            self.waypoints = [
                (*grasp, 1.07, -1, 0), (*grasp, self.grip_height, -1, 0),
                (*grasp, self.grip_height, 1, self.close_steps),
                (*grasp, self.lift_height, 1, 0), (*place, self.lift_height, 1, 0),
                (*place, self.release_height, 1, 0), (*place, self.release_height, -1, 12),
                (*place, 1.09, -1, 0),
            ]
        if self.phase >= len(self.waypoints):
            return [0.0] * 6 + [-1.0], {}
        tx, ty, tz, grip, hold = self.waypoints[self.phase]
        err = np.array([tx, ty, tz]) - xyz
        self.counter += 1
        settled = np.max(np.abs(err)) < 0.007
        if (hold and self.counter >= hold) or (not hold and (settled or self.counter >= 60)):
            self.phase += 1
            self.counter = 0
        delta = np.clip(self.gain * err, -1.0, 1.0)
        return delta.tolist() + [0.0, 0.0, 0.0, float(grip)], {}


def locate_bowl_and_plate(obs, center_mode=0):
    """Estimate positions from RGB-D inside the clean-scene task's known regions."""
    bowl = np.array([-0.05, 0.20])
    plate = np.array([0.06, 0.20])
    depth = np.asarray(obs["depth"]["agentview"]).squeeze()
    color = np.asarray(obs["images"]["agentview"], dtype=float)
    intrinsics = np.asarray(obs["camera_intrinsics"]["agentview"])
    extrinsics = np.asarray(obs["camera_extrinsics"]["agentview"])
    v, u = np.indices(depth.shape)
    camera = np.stack(((u - intrinsics[0, 2]) * depth / intrinsics[0, 0],
                       (v - intrinsics[1, 2]) * depth / intrinsics[1, 1], depth), axis=-1)
    world = camera @ extrinsics[:3, :3].T + extrinsics[:3, 3]
    xy, z = world[..., :2], world[..., 2]
    close = np.max(np.abs(xy - bowl), axis=-1) < 0.057
    mask = close & (z > 0.907) & (z < 0.980) & (color.mean(axis=-1) < 85)
    if center_mode == 1:
        region = (v >= 130) & (v <= 170) & (u >= 43) & (u <= 84)
        rim = region & (z > 0.934) & (z < 0.975)
        points = xy[rim]
        if len(points) >= 40:
            x, y = points.T
            a, b, c = np.linalg.lstsq(
                np.column_stack((x, y, np.ones(len(x)))), x * x + y * y, rcond=None
            )[0]
            center = np.array([a, b]) / 2
            squared_radius = c + center @ center
            if 0.035**2 < squared_radius < 0.067**2 and np.max(abs(center - bowl)) < 0.030:
                return center, plate
    if np.count_nonzero(mask) >= 12:
        bowl = np.clip(np.median(xy[mask], axis=0), bowl - 0.015, bowl + 0.015)
    return bowl, plate


class DrawerPolicy(BasePolicy):
    family = "agentic"
    control_mode = "osc_delta_eef"

    def __init__(self, label="calibrated", handle_y=-0.144, handle_z=1.039, pull=0.165,
                 approach_clearance=0.060, tilt_degrees=0, pull_yaw=0):
        self.policy_id = "drawer_" + label
        self.handle_y = float(handle_y)
        self.handle_z = float(handle_z)
        self.pull = float(pull)
        self.approach_clearance = float(approach_clearance)
        self.tilt_degrees = float(tilt_degrees)
        self.pull_yaw = float(pull_yaw)

    def reset(self, task_meta):
        self.phase = 0
        self.counter = 0
        self.target_quat = None

    def act(self, obs):
        if self.target_quat is None:
            theta = np.deg2rad(self.tilt_degrees) / 2
            self.target_quat = quat_multiply([np.sin(theta), 0, 0, np.cos(theta)], obs["eef_quat"])
        y, z = self.handle_y, self.handle_z
        yaw = np.deg2rad(self.pull_yaw)
        waypoints = [
            (0.027, y + self.approach_clearance + 0.010, 1.16, -1, 0),
            (0.027, y + self.approach_clearance, z, -1, 0),
            (0.027, y, z, -1, 0),
            (0.027, y, z, 1, 15),
            (0.027 + self.pull * np.sin(yaw), y + self.pull * np.cos(yaw), z, 1, 0),
        ]
        if self.phase >= len(waypoints):
            return [0.0] * 6 + [1.0], {"macro_turn_increment": 0}
        tx, ty, tz, grip, hold = waypoints[self.phase]
        err = np.array([tx, ty, tz]) - obs["eef_pos"]
        self.counter += 1
        orientation = np.zeros(3)
        if self.tilt_degrees:
            orientation = np.asarray(quat_orientation_error_aa(self.target_quat, obs["eef_quat"]))
        settled = np.max(np.abs(err)) < 0.004 and np.linalg.norm(orientation) < 0.09
        transition = (hold and self.counter >= hold) or (not hold and (settled or self.counter >= 65))
        if transition:
            self.phase += 1
            self.counter = 0
        delta = np.clip(18 * err, -0.60, 0.60)
        rotation = np.clip(3.0 * orientation, -0.7, 0.7)
        return delta.tolist() + rotation.tolist() + [float(grip)], {"macro_turn_increment": int(bool(transition))}
