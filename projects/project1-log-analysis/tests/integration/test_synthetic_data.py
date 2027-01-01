from scripts.generate_logs import generate_logs
from src.pipeline import run_pipeline


def test_generation_is_reproducible():
    assert generate_logs(seed=1) == generate_logs(seed=1)


def test_pipeline_detects_every_injected_attack(tmp_path):
    lines, truth = generate_logs(seed=42)
    path = tmp_path / "auth.log"
    path.write_text("\n".join(lines) + "\n")

    results = run_pipeline(str(path))

    for attack in truth["attacks"]:
        assert attack["ip"] in results[attack["type"]]["ip"].values


def test_pipeline_has_no_false_positives_on_benign_traffic(tmp_path):
    lines, truth = generate_logs(seed=42)
    path = tmp_path / "auth.log"
    path.write_text("\n".join(lines) + "\n")

    results = run_pipeline(str(path))

    flagged = set()
    for alerts in results.values():
        if not alerts.empty:
            flagged |= set(alerts["ip"])

    assert not flagged & set(truth["benign_ips"])
