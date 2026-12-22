"""Statistical helpers."""
import math
import random


def sign_test(k, n):
    """Exact two-sided sign test (also the exact McNemar test): P(X <= min(k, n - k)) * 2, capped at 1."""
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(k, n - k) + 1)) / 2 ** n)


def holm(ps):
    """Holm-adjusted p-values."""
    adjusted, running = [0.0] * len(ps), 0.0
    for r, i in enumerate(sorted(range(len(ps)), key=lambda i: ps[i])):
        running = max(running, min(1.0, (len(ps) - r) * ps[i]))
        adjusted[i] = running
    return adjusted


def ranks(v):
    order, r, i = sorted(range(len(v)), key=lambda i: v[i]), [0.0] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for q in range(i, j + 1):
            r[order[q]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else float("nan")


def permutation_p(a, b, n=100_000, seed=1):
    """Two-sided permutation p-value of Spearman's correlation."""
    rnd, observed, shuffled, hits = random.Random(seed), abs(spearman(a, b)), list(b), 0
    ra, rb = ranks(a), ranks(shuffled)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    da, den = [x - ma for x in ra], math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    for _ in range(n):
        rnd.shuffle(rb)  # ranks move with their values, so shuffling the ranks is equivalent
        hits += abs(sum(x * (y - mb) for x, y in zip(da, rb)) / den) >= observed - 1e-12
    return hits / n


def task_test(diff, n):
    """Sign test over tasks, mean difference and 95% bootstrap interval (tasks resampled, 10,000 resamples, seed 1)."""
    rnd = random.Random(1)
    up, down = sum(x > 0 for x in diff), sum(x < 0 for x in diff)
    means = sorted(sum(rnd.choice(diff) for _ in diff) / len(diff) for _ in range(10000))
    return (f"higher in {up} tasks, lower in {down}, tied in {len(diff) - up - down}; "
            f"sign test p = {sign_test(up, up + down):.3f}; mean {100 * sum(diff) / len(diff) / n:+.1f} pp, "
            f"95% bootstrap interval {100 * means[250] / n:.1f} to {100 * means[9749] / n:.1f} pp")
