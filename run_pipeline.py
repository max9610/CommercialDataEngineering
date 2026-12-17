
import subprocess
import sys
import time

from pathlib import Path
from uuid import uuid4

from src.utils.logger import setup_logger


PROJECT_ROOT = Path(__file__).resolve().parent

logger = setup_logger()

STEPS = [
    ("Extraction", "src.extract.api_extractor"),
    ("Transformation", "src.transform.data_transformer"),
    ("Data Quality", "src.transform.data_validator"),
    ("Incremental Loading", "src.load.incremental_loader")
]


def run_step(name, module, run_id):

    logger.info("[%s] Starting: %s", run_id, name)

    start_time = time.perf_counter()

    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", module],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    for line in result.stdout.splitlines():
        if line.strip():
            logger.info("[%s] [%s] %s", run_id, name, line)

    for line in result.stderr.splitlines():
        if line.strip():
            if result.returncode != 0:
                logger.error("[%s] [%s] %s", run_id, name, line)
            else:
                logger.warning("[%s] [%s] %s", run_id, name, line)

    result.check_returncode()

    elapsed = time.perf_counter() - start_time

    logger.info(
        "[%s] %s: SUCCESS (%.2f seconds)",
        run_id, name, elapsed
    )


def run_pipeline():

    run_id = uuid4().hex[:12]

    start_time = time.perf_counter()

    logger.info("[%s] ETL PIPELINE STARTED", run_id)

    current_step = "Initialization"

    try:

        for name, module in STEPS:

            current_step = name

            run_step(name, module, run_id)

    except subprocess.CalledProcessError as error:

        logger.error(
            "[%s] Pipeline failed during: %s",
            run_id, current_step
        )

        logger.error(
            "[%s] Exit code: %s",
            run_id, error.returncode
        )

        logger.warning(
            "[%s] Remaining steps cancelled",
            run_id
        )

        return 1

    except Exception:

        logger.exception(
            "[%s] Unexpected failure during: %s",
            run_id, current_step
        )

        return 1

    finally:

        elapsed = time.perf_counter() - start_time

        logger.info(
            "[%s] Total execution time: %.2f seconds",
            run_id, elapsed
        )

    logger.info("[%s] ETL PIPELINE COMPLETED", run_id)

    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
