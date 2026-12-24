"""Set Cover Blitz — minimum subsets, least CPU.

Input format: T test cases. Each case gives U M and then M subsets, each
written as "k" followed by k element indices from 0..U-1. For every case
print the size of a smallest subfamily covering all U elements, or -1
when the subsets together miss some element.

Strategy: iterative deepening on the answer. A greedy cover (plus seeded
randomized restarts and redundant-set removal) caps the optimum from
above; a packing bound, a largest-subset ceiling and a fractional
weighting bound floor it from below. Between floor and cap, a decision
search asks "coverable within k subsets?" for k = floor, floor+1, ...,
branching on whichever uncovered element has the fewest subsets covering
it and remembering, per uncovered-mask, the largest budget already proven
too small. All set algebra is done on Python integer bitmasks; the only
imports are sys and random from the standard library.
"""

import random
import sys

sys.setrecursionlimit(100000)


def prepare(universe_size, raw_masks):
    """Return (full_mask, masks) with useless subsets removed, or None.

    Duplicates and empty subsets go first; then any subset contained in
    another one is dropped, since swapping it for its container never
    hurts a cover. None signals the universe cannot be covered at all.
    """
    full = (1 << universe_size) - 1
    masks = []
    seen = set()
    for raw in raw_masks:
        mask = raw & full
        if mask and mask not in seen:
            seen.add(mask)
            masks.append(mask)
    covered = 0
    for mask in masks:
        covered |= mask
    if covered != full:
        return None
    masks = [
        mask
        for mask in masks
        if not any(other != mask and mask | other == other for other in masks)
    ]
    masks.sort(key=lambda mask: -mask.bit_count())
    return full, masks


class Blitz:
    """Exact solver for one case, holding the precomputed index tables."""

    def __init__(self, universe_size, full, masks):
        self.U = universe_size
        self.full = full
        self.masks = masks
        self.count = len(masks)
        # covering[e]: bitmask (over subset indices) of subsets containing e.
        # neighbours[e]: every element that shares a subset with e.
        self.covering = [0] * universe_size
        self.neighbours = [0] * universe_size
        for idx, mask in enumerate(masks):
            todo = mask
            while todo:
                low = todo & -todo
                elem = low.bit_length() - 1
                todo ^= low
                self.covering[elem] |= 1 << idx
                self.neighbours[elem] |= mask
        # Rarely-compatible elements first makes the packing bound greedy
        # in the right places; rarely-covered elements first surfaces
        # forced choices early in the decision search.
        self.pack_first = sorted(
            range(universe_size), key=lambda e: self.neighbours[e].bit_count()
        )
        self.branch_first = sorted(
            range(universe_size), key=lambda e: self.covering[e].bit_count()
        )
        self.failed_budget = {}

    # ---- bounds -------------------------------------------------------

    def packing_bound(self, uncovered, cap, widest):
        """Count uncovered elements no two of which share a subset.

        Each counted element forces a distinct subset in any cover, and
        those subsets cannot help with the elements left over (no subset
        contains both a counted element and a leftover one), so counted
        plus ceil(leftover / widest) is also a lower bound; the best
        value seen along the way is returned. Stops early at cap.
        """
        total = 0
        rest = uncovered
        bound = 0
        for elem in self.pack_first:
            if rest >> elem & 1:
                total += 1
                rest &= ~self.neighbours[elem]
                if rest == 0:
                    return max(bound, total)
                cand = total + -(-rest.bit_count() // widest)
                if cand > bound:
                    bound = cand
                    if bound >= cap:
                        return bound
        return max(bound, total)

    def fractional_bound(self):
        """Dual-ascent weighting bound for the whole universe.

        Assign each element a weight so the weights inside any single
        subset sum to at most 1; then any cover needs at least the total
        weight, rounded up. Elements are weighted rarest-covered first.
        """
        slack = [1.0] * self.count
        total = 0.0
        for elem in self.branch_first:
            options = self.covering[elem]
            weight = min(
                slack[idx]
                for idx in range(self.count)
                if options >> idx & 1
            )
            if weight > 1e-12:
                total += weight
                for idx in range(self.count):
                    if options >> idx & 1:
                        slack[idx] -= weight
        return int(total + 1.0 - 1e-9)

    # ---- greedy upper bound -------------------------------------------

    def shrink(self, chosen):
        """Remove subsets whose elements are all covered elsewhere too."""
        hits = [0] * self.U
        for idx in chosen:
            todo = self.masks[idx]
            while todo:
                low = todo & -todo
                hits[low.bit_length() - 1] += 1
                todo ^= low
        size = len(chosen)
        for idx in reversed(chosen):
            todo = self.masks[idx]
            spare = True
            while todo:
                low = todo & -todo
                if hits[low.bit_length() - 1] < 2:
                    spare = False
                    break
                todo ^= low
            if spare:
                size -= 1
                todo = self.masks[idx]
                while todo:
                    low = todo & -todo
                    hits[low.bit_length() - 1] -= 1
                    todo ^= low
        return size

    def greedy_cover(self, rng):
        """One greedy pass; rng=None is pure greedy, else near-best picks."""
        uncovered = self.full
        chosen = []
        while uncovered:
            gains = [(mask & uncovered).bit_count() for mask in self.masks]
            top = max(gains)
            if rng is None:
                pick = gains.index(top)
            else:
                floor = top - top // 4
                pool = [i for i, g in enumerate(gains) if g >= floor and g]
                pick = rng.choice(pool)
            chosen.append(pick)
            uncovered &= ~self.masks[pick]
        return self.shrink(chosen)

    # ---- decision search ----------------------------------------------

    def coverable(self, uncovered, budget):
        """True iff `uncovered` can be covered with `budget` subsets."""
        while True:
            if uncovered == 0:
                return True
            if budget == 0:
                return False
            if self.failed_budget.get(uncovered, -1) >= budget:
                return False

            gains = [0] * self.count
            active = 0
            widest = 0
            for idx, mask in enumerate(self.masks):
                gain = (mask & uncovered).bit_count()
                if gain:
                    gains[idx] = gain
                    active |= 1 << idx
                    if gain > widest:
                        widest = gain
            left = uncovered.bit_count()
            if widest == left:
                return True
            if -(-left // widest) > budget:
                break
            if self.packing_bound(uncovered, budget + 1, widest) > budget:
                break

            # The uncovered element with the fewest covering subsets
            # splits the search the least; one option means forced.
            options = 0
            fewest = self.count + 1
            for elem in self.branch_first:
                if uncovered >> elem & 1:
                    here = self.covering[elem] & active
                    here_count = here.bit_count()
                    if here_count < fewest:
                        fewest = here_count
                        options = here
                        if fewest == 1:
                            break
            candidates = []
            todo = options
            while todo:
                low = todo & -todo
                candidates.append(low.bit_length() - 1)
                todo ^= low
            candidates.sort(key=lambda idx: -gains[idx])

            if fewest == 1:
                uncovered &= ~self.masks[candidates[0]]
                budget -= 1
                continue

            # Skip a candidate whose uncovered part is contained in an
            # earlier (at-least-as-wide) candidate's uncovered part.
            tried_parts = []
            for idx in candidates:
                part = self.masks[idx] & uncovered
                if any(part | other == other for other in tried_parts):
                    continue
                tried_parts.append(part)
                if self.coverable(uncovered & ~self.masks[idx], budget - 1):
                    return True
            break

        if budget > self.failed_budget.get(uncovered, -1):
            self.failed_budget[uncovered] = budget
        return False

    # ---- driver ---------------------------------------------------------

    def solve(self):
        upper = self.greedy_cover(None)
        widest = self.masks[0].bit_count()
        lower = max(
            self.packing_bound(self.full, self.U + 1, widest),
            -(-self.U // widest),
        )
        if upper > lower:
            lower = max(lower, self.fractional_bound())
        if upper == lower:
            return upper

        rng = random.Random(0xB17C0DE ^ (self.U << 6) ^ self.count)
        for _ in range(40 if self.count >= 24 else 16):
            upper = min(upper, self.greedy_cover(rng))
            if upper == lower:
                return upper

        for budget in range(lower, upper):
            if self.coverable(self.full, budget):
                return budget
        return upper


def solve_case(universe_size, raw_masks):
    if universe_size == 0:
        return 0
    prepared = prepare(universe_size, raw_masks)
    if prepared is None:
        return -1
    full, masks = prepared
    return Blitz(universe_size, full, masks).solve()


def main():
    numbers = list(map(int, sys.stdin.buffer.read().split()))
    if not numbers:
        return
    cursor = 1
    answers = []
    for _ in range(numbers[0]):
        if cursor + 1 >= len(numbers):
            break
        universe_size, subset_count = numbers[cursor], numbers[cursor + 1]
        cursor += 2
        raw_masks = []
        for _ in range(subset_count):
            if cursor >= len(numbers):
                raw_masks.append(0)
                continue
            size = numbers[cursor]
            cursor += 1
            mask = 0
            for _ in range(size):
                if cursor < len(numbers):
                    elem = numbers[cursor]
                    cursor += 1
                    if 0 <= elem < universe_size:
                        mask |= 1 << elem
            raw_masks.append(mask)
        answers.append(str(solve_case(universe_size, raw_masks)))
    if answers:
        sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
