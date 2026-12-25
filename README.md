# Exact Set Cover Benchmark (Python)

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aurorabelle788/u-luna-dev-exact-set-cover-benchmark-python-1efc1918-v1/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/aurorabelle788/u-luna-dev-exact-set-cover-benchmark-python-1efc1918-v1/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover in pure Python (`main.py`, stdlib only): bitmask
decision search from a packing/size lower bound up to the greedy cover,
branching on the uncovered element with the fewest candidate subsets
left, with cumulative candidate exclusion, forced-subset propagation,
dominance reduction, and a packing bound at every node. Reads the
grader's `/input/<id>.in` and writes `/output/<id>.out` (directories
overridable via `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`).
