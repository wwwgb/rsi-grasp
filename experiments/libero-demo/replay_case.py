"""Record videos for an explicitly selected episode on the locked development split."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "code"))
from libero_compare import protocol, read_json, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--episode", required=True)
    parser.add_argument("--policy-class", required=True)
    parser.add_argument("--policy-kwargs")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.benchmark.resolve()
    _, expected = protocol(root)
    case = expected["dev"].get(args.episode)
    if case is None:
        parser.error("Episode is absent from the locked development split")
    sys.path.insert(0, str(root))
    from harness.env_adapter import create_env_adapter, rollout_episode
    from harness.evaluate import load_policy_from_class

    tasks = read_json(root / "protocol/tasks_manifest.json")["tasks"]
    policy = load_policy_from_class(args.policy_class, args.policy_kwargs)
    args.out.mkdir(parents=True, exist_ok=False)
    env = create_env_adapter("libero", perception_mode="rgbd_projection",
                             control_mode=policy.control_mode)
    try:
        result = rollout_episode(
            env, policy, case, tasks[case["task_key"]],
            video_path=args.out / (args.episode + ".mp4"), keyframes_dir=args.out / "keyframes",
        )
    finally:
        env.close()
    write_json(args.out / "result.json", result.to_dict())


if __name__ == "__main__":
    main()
