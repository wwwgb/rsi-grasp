"""跑 M0/M1(M2=v1,v2) 各臂评测. 用法: python3 run_arms.py [m0|v0|v1|v2|all]"""
import sys
from common import evaluate, RandomPolicy
from cap_policies import CaPV0, CaPV1, CaPV2, CaPV2B, CaPStateFB

ARMS = {
    "m0": lambda: RandomPolicy(),
    "cap_v0": lambda: CaPV0(),
    "cap_v1": lambda: CaPV1(),
    "cap_v2": lambda: CaPV2(), "cap_v2b": lambda: CaPV2B(), "cap_statefb": lambda: CaPStateFB(),
}

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    arms = list(ARMS) if which == "all" else [which]
    for name in arms:
        evaluate(ARMS[name](), tag=name)
