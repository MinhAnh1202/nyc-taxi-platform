import logging

from transformations.clean import run_clean
from transformations.join import run_join
from transformations.aggregate import run_aggregate
from quality.checks import run_quality_checks

logging.basicConfig(
    format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
    level=logging.INFO,
)

print("=== Step 1: Clean ===")
run_clean()

print("=== Step 2: Join ===")
run_join()

print("=== Step 3: Aggregate ===")
run_aggregate()

print("=== Step 4: Quality Checks ===")
run_quality_checks()

print("=== Pipeline completed ✓ ===")
