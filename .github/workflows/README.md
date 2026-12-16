<h1 align="center">Workflows</h1>

# 1. Purpose

Continuous integration: every push and pull request is tested.

# 2. Contents

| File | Jobs |
| --- | --- |
| `ci.yml` | **backend:** install, run the tests (including the comparison gate), run the evaluation and post the results table to the job summary. **frontend:** install, type-check, build. |
