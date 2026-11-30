import pandas as pd

from src.load_data import load_any
from src.preprocess.main_function import preprocess_log
from src.detect_patterns.main_function import(
    detect_bruteforce,
    detect_success_after_failures,
    detect_multiple_users,
    detect_event_frequency,
)

DETECTORS = {
    "brute_force": detect_bruteforce,
    "success_after_failures": detect_success_after_failures,
    "multiple_users": detect_multiple_users,
    "event_frequency": detect_event_frequency,
}


def run_pipeline(filepath: str) -> dict[str, pd.DataFrame]:
    """Load a log file, preprocess it and run every detector."""

    data = load_any(filepath)

    if isinstance(data, pd.DataFrame):
        raise ValueError(
            "CSV input is not supported by run pipeline; "
            "provide a text log (.log or .txt)."
        )

    df = preprocess_log(data)

    if df.empty:
        return {name: pd.DataFrame() for name in DETECTORS}

    return {name: detector(df) for name, detector in DETECTORS.items()}

if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "data/raw/auth.log"
    for name, alerts in run_pipeline(path).items():
        print(f"{name}: {len(alerts)} alerts(s)")
