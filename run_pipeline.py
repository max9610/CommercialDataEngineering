
import subprocess
import sys
import time

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

STEPS = [
    ("Extraction", "src.extract.api_extractor"),
    ("Transformation", "src.transform.data_transformer"),
    ("Data Quality", "src.transform.data_validator"),
    ("Incremental Loading", "src.load.incremental_loader")
]


def run_step(name, module):

    print(f"\n--- Starting: {name} ---", flush=True)

    start_time = time.perf_counter()

    subprocess.run(
        [sys.executable, "-m", module],
        cwd=PROJECT_ROOT,
        check=True
    )

    elapsed = time.perf_counter() - start_time

    print(f"{name}: SUCCESS ({elapsed:.2f} seconds)")


def run_pipeline():

    start_time = time.perf_counter()

    print("=== ETL PIPELINE STARTED ===")

    try:

        for name, module in STEPS:
            run_step(name, module)

    except subprocess.CalledProcessError as error:

        print(f"\nPipeline failed during: {name}")
        print(f"Exit code: {error.returncode}")
        print("Remaining steps cancelled")

        return 1

    elapsed = time.perf_counter() - start_time

    print("\n=== ETL PIPELINE COMPLETED ===")
    print(f"Total execution time: {elapsed:.2f} seconds")

    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
