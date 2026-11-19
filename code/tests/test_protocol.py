"""协议等价性测试: 本套 harness 必须逐位复现旧实验的公开数字.

如果这一步不过, 后面所有数字都不能和旧基线比较 —— 这是整个项目的地基.
运行: /usr/bin/python3 tests/test_protocol.py

注意: 必须用 **v1 切分** (1234-1333). 旧数字是在那批种子上得到的;
v2 切分是配对分层重新切的, 在那上面复现不出 54/98/99 —— 那不是 bug.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import config                      # noqa: E402  (负责把 rsi_lab 加进 sys.path)
import evalx                       # noqa: E402
import cap_policies as cp          # noqa: E402

DEV_A = config.LEGACY_DEV["A"]

CASES = [
    # (类, 噪声, 期望成功数, 期望总数)
    ("CaPV0", 0.00, 54, 100),
    ("CaPV1", 0.00, 98, 100),
    ("CaPV2B", 0.00, 99, 100),
]


def main():
    ok = True
    print(f"{'类':<12}{'噪声':>6}{'实测':>10}{'期望':>10}  结果")
    print("-" * 46)
    for cls_name, noise, want, n in CASES:
        recs = evalx.evaluate_records(getattr(cp, cls_name)(), DEV_A, noise=noise)
        got = sum(r["success"] for r in recs)
        good = got == want
        ok &= good
        print(f"{cls_name:<12}{noise:>6.2f}{got:>7}/{n}{want:>7}/{n}  "
              f"{'OK' if good else 'MISMATCH'}")

    recs = evalx.evaluate_records(cp.CaPV2B(), DEV_A, noise=0.01)
    got = sum(r["success"] for r in recs)
    print(f"{'CaPV2B':<12}{0.01:>6.2f}{got:>7}/100{'77':>7}/100  "
          f"{'OK (噪声路径)' if got == 77 else f'note: {got} (期望 77)'}")

    print("\n验收:", "通过" if ok else "不通过 —— 不要继续, 先把协议对齐")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
