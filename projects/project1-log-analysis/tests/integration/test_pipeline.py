import pandas as pd
import pytest
from src.pipeline import run_pipeline


def _line(second, status, user, ip):
    event = "Failed password" if status == "failed" else "Accepted password"
    return (
        f"Jan 10 10:00:{second:02d} server sshd[123]: "
        f"{event}  for {user} from {ip} port 22 ssh2"
    )


def _build_log(tmp_path):
    lines = []

    # Brute force: 6 failures from one IP
    lines += [_line(s, "failed", "root", "10.0.0.1") for s in range(6)]

    # Success after failures: 3 failures, then a logic (same IP user)
    lines += [_line(s, "failed", "ana", "10.0.0.2") for s in range(3)]
    lines.append(_line(3, "success", "ana", "10.0.0.2"))

    # Multiple users: 6 different users from on IP
    lines += [
            _line(s, "failed", f"user{s}", "10.0.0.3") for s in range(6)
    ]

    # Event frequency: 22 mixed events within a minute
    lines += [
            _line(s, "failed" if s % 2 else "success", "bob", "10.0.0.4")
            for s in range(22)
    ]

    # Bening traffic: one login
    lines.append(_line(30, "success", "carla", "10.0.0.5"))

    path = tmp_path / "auth.log"
    path.write_text("\n".join(lines) + "\n")
    return str(path)


def test_pipeline_detects_injected_attacks(tmp_path):
    results = run_pipeline(_build_log(tmp_path))

    assert "10.0.0.1" in results["brute_force"]["ip"].values
    assert "10.0.0.2" in results["success_after_failures"]["ip"].values
    assert "10.0.0.3" in results["multiple_users"]["ip"].values
    assert "10.0.0.4" in results["event_frequency"]["ip"].values


def test_pipeline_does_not_flag_bening_traffic(tmp_path):
    results = run_pipeline(_build_log(tmp_path))

    for alerts in results.values():
        if not alerts.empty:
            assert "10.0.0.5" not in alerts["ip"].values


def test_pipeline_returns_empty_results_for_noise(tmp_path):
    path = tmp_path / "noise.log"
    path.write_text("random noise/nanother invalid line/n")

    results = run_pipeline(str(path))

    assert all(alerts.empty for alerts in results.values())



def test_pipeline_rejects_csv_input(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text(
        "timestamp,ip,event\n"
        "2024-12-11 22:41:19,92.118.12.77,login_success\n"
    )

    with pytest.raises(ValueError, match="CSV"):
        run_pipeline(str(path))
