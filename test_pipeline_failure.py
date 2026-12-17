
import sys

import run_pipeline as pipeline


def test_pipeline_failure():

    original_steps = pipeline.STEPS.copy()

    try:

        pipeline.STEPS = [
            ("Extraction", "src.extract.api_extractor"),
            ("Transformation", "src.transform.data_transformer"),
            ("Data Quality", "src.transform.simulated_failure"),
            ("Incremental Loading", "src.load.incremental_loader")
        ]

        print("\n=== FAILURE INJECTION TEST ===", flush=True)

        exit_code = pipeline.run_pipeline()

        assert exit_code == 1, (
            f"Expected exit code 1, received {exit_code}"
        )

        print("\nPASS: Pipeline detected the simulated failure")
        print("PASS: Pipeline returned the expected exit code")

    finally:

        pipeline.STEPS = original_steps

        print("Original pipeline configuration restored")


if __name__ == "__main__":

    test_pipeline_failure()

    sys.exit(0)
