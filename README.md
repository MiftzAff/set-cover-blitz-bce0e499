# Set Cover Blitz

[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/MiftzAff/set-cover-blitz-bce0e499/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/MiftzAff/set-cover-blitz-bce0e499/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Minimum set cover, exact, in pure-stdlib Python, tuned for least CPU:
integer bitmasks for all set algebra, dominated subsets pruned up front,
greedy + seeded randomized restarts for an upper bound, packing and
fractional-weighting lower bounds, then iterative deepening — a decision
search ("coverable within k subsets?") branching on the uncovered element
with the fewest covering subsets, with failed budgets memoized per
uncovered mask.

Entered in the make.fun bounty
[Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499).

## Run it

```sh
python3 main.py <<'EOF'
2
3 3
2 0 1
2 1 2
1 2
2 1
1 0
EOF
# 2
# -1
```

Input: `T`, then per case `U M` followed by `M` lines `k i1 ... ik`
(subsets of `{0..U-1}`, `U <= 40`, `M <= 64`, `T <= 64`). Output: the
minimum number of subsets covering the universe, or `-1`, one per line.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
