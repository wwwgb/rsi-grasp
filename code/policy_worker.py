"""Run generated policies in a network-disabled macOS subprocess."""
from contextlib import redirect_stdout
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


SANDBOX = "/usr/bin/sandbox-exec"


def execute(request, output_root):
    output_root = Path(output_root).resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_root, prefix="worker-") as directory:
        work = Path(directory).resolve()
        repo_code = Path(__file__).resolve().parent
        readable = [work, repo_code, Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()]
        allowed = " ".join(f"(subpath {json.dumps(str(path))})" for path in readable)
        python = json.dumps(str(Path(sys.executable).resolve()))
        profile = (
            "(version 1) (allow default) (deny network*) "
            f"(deny process-exec (require-not (require-any (literal {python}) "
            '(literal "/usr/sbin/sysctl")))) '
            "(deny file-read-data (subpath \"/Users\") (subpath \"/private/tmp\") "
            "(subpath \"/private/var/folders\") (subpath \"/Volumes\")) "
            f"(allow file-read-data {allowed}) "
            f"(deny file-write* (require-not (subpath {json.dumps(str(work))})))"
        )
        result = subprocess.run(
            [SANDBOX, "-p", profile, sys.executable, "-B", str(Path(__file__).resolve())],
            input=json.dumps(request), text=True, capture_output=True, check=False,
            cwd=work, timeout=240,
            env=dict(PATH="/usr/bin:/bin:/usr/sbin", HOME=str(work), TMPDIR=str(work),
                     RSI_ARTIFACTS=str(work), PYTHONNOUSERSITE="1"),
        )
        if result.returncode:
            raise RuntimeError(f"Isolated policy evaluation failed ({result.returncode}): "
                               f"{result.stderr[-1800:].strip()}")
        return json.loads(result.stdout)


def worker(request):
    import config
    import evalx
    import make_policy

    Path(config.OUTBOX).mkdir()
    if request["action"] == "probe":
        return {"ok": True}
    if request["action"] == "score":
        source = make_policy.check_source(request["source"])
        factory, _ = make_policy.load_source(source, "finalist")
        records = evalx.evaluate_records(factory(), request["seeds"], noise=request["noise"])
        return {"success": sum(evalx.success_vector(records))}

    try:
        candidate = make_policy.build(request["response"], "candidate", request["smoke_seeds"],
                                      base_src=request["base_src"], max_diff=request["max_diff"])
    except make_policy.CandidateError as error:
        return dict(status="build_failed", error=str(error), diff=error.diff)
    safe = {key: candidate[key] for key in ("hash", "src", "diff") if key in candidate}
    if candidate["hash"] in request["tried"]:
        return dict(status="duplicate", candidate=safe)
    records = evalx.evaluate_records(candidate["factory"](), request["seeds"], noise=request["noise"])
    return dict(status="evaluated", candidate=safe, records=records)


if __name__ == "__main__":
    if not Path(os.environ["RSI_ARTIFACTS"]).is_dir():
        raise SystemExit("Worker requires an isolated artifact directory")
    with redirect_stdout(sys.stderr):
        response = worker(json.load(sys.stdin))
    print(json.dumps(response))
