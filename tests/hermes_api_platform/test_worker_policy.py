"""Exercise the existing private worker policy with real runtime imports."""

import os
import subprocess
import sys


def test_fresh_safe_worker_does_not_load_dotenv(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    (home / ".env").write_text("WORKER_HOME_PROBE=private\n")
    project_env = tmp_path / "project.env"
    project_env.write_text("WORKER_PROJECT_PROBE=private\n")
    env = os.environ.copy()
    env["HERMES_HOME"] = str(home)
    env.pop("WORKER_HOME_PROBE", None)
    env.pop("WORKER_PROJECT_PROBE", None)
    code = """
import os, sys
from agent.safe_worker_policy import _bind_safe_worker_policy, safe_worker_enabled
_bind_safe_worker_policy(safe_mode=True, ignore_user_config=True, config={})
import run_agent
from hermes_cli.env_loader import load_hermes_dotenv
assert safe_worker_enabled()
assert load_hermes_dotenv(project_env=sys.argv[1]) == []
assert 'WORKER_HOME_PROBE' not in os.environ
assert 'WORKER_PROJECT_PROBE' not in os.environ
"""
    subprocess.run([sys.executable, "-c", code, str(project_env)], env=env, check=True, timeout=60)


def test_safe_worker_policy_rejects_late_binding(tmp_path):
    env = os.environ.copy()
    env["HERMES_HOME"] = str(tmp_path)
    code = """
import run_agent
from agent.safe_worker_policy import _bind_safe_worker_policy
try:
    _bind_safe_worker_policy(safe_mode=True, ignore_user_config=True, config={})
except RuntimeError as exc:
    assert 'before runtime imports' in str(exc)
else:
    raise AssertionError('late policy binding was accepted')
"""
    subprocess.run([sys.executable, "-c", code], env=env, check=True, timeout=60)