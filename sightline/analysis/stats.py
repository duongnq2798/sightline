"""Small, dependency-light statistics used across the engine. Every rate the product shows goes through
``rate()``, so that each number carries its sample size and a confidence interval."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import asdict, dataclass
from statistics import NormalDist

Z95 = 1.959963984540054


@dataclass(frozen=True)
class Rate:
    k: int  # rounds where the pattern occurred
    n: int  # rounds it could have occurred in
    p: float  # point estimate k / n
    lo: float  # Wilson 95% lower bound
    hi: float  # Wilson 95% upper bound
    confidence: str  # "high" | "medium" | "low" | "insufficient"

    def as_dict(self) -> dict:
        return asdict(self)


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval: well behaved for the small samples typical of scouting (n ~ 10-40 rounds)."""
    if n <= 0:
        return 0.0, 1.0
    return _wilson_at(k / n, n, z, k <= 0, k >= n)


def _wilson_at(p: float, n: float, z: float, at_zero: bool, at_one: bool) -> tuple[float, float]:
    """Wilson interval at proportion ``p`` and (possibly fractional) sample size ``n``."""
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    # At k = 0 the lower bound is exactly 0 and at k = n the upper bound exactly 1; floating point alone gives
    # about 5.6e-17 and 0.9999999999999999 for many n, which a printer then shows as "<0.1%" or ">99.9%".
    lo = 0.0 if at_zero else max(0.0, centre - half)
    hi = 1.0 if at_one else min(1.0, centre + half)
    return lo, hi


def confidence_label(k: int, n: int) -> str:
    """How much a coach should lean on a tendency.

    * insufficient: fewer than 6 opportunities, so it is shown but never presented as a tendency
    * high: the lower bound of the 95% interval is at least 50% ("more often than not", even pessimistically)
    * medium: the lower bound is at least 25%
    * low: anything else
    """
    return label_from_bound(n, wilson(k, n)[0])


def label_from_bound(n: int, lo: float) -> str:
    """``confidence_label`` for a rate over ``n`` rounds whose 95% lower bound is ``lo`` (from any interval)."""
    if n < 6:
        return "insufficient"
    if lo >= 0.5:
        return "high"
    if lo >= 0.25:
        return "medium"
    return "low"


def rate(k: int, n: int) -> Rate:
    lo, hi = wilson(k, n)
    return Rate(k=k, n=n, p=(k / n if n else 0.0), lo=lo, hi=hi, confidence=confidence_label(k, n))


def median_ci(values, conf: float = 0.95) -> tuple[float, float] | None:
    """Distribution-free interval for a median from order statistics.

    With n sorted values, the number below the true median is Binomial(n, 1/2). The interval is
    [x_(r), x_(n-r+1)] for the largest r with P(B <= r - 1) <= (1 - conf) / 2, so its coverage is at least
    ``conf`` whatever the distribution. None below 6 values, where no such r exists at 95%."""
    xs = sorted(values)
    n = len(xs)
    alpha = (1.0 - conf) / 2
    cdf, r = 0.0, 0
    for i in range(n + 1):  # cdf = P(B <= i)
        cdf += math.comb(n, i) * 0.5 ** n
        if cdf > alpha:
            break
        r = i + 1
    if r < 1:
        return None
    return xs[r - 1], xs[n - r]


# Rounds of one game share a line-up and a plan, so they are not independent samples. A habit seen in fewer
# than 3 distinct games is shown but never ranked as a tendency (like patterns under 6 rounds).
MIN_GAMES = 3


def game_count(keys) -> int:
    """Distinct games among round keys ``(game_id, round_no)``."""
    return len({k[0] for k in keys})


def design_effect(per_game) -> float:
    """How much more a rate varies than independent rounds would, given its rounds game by game.

    ``per_game`` is one (k, n) pair per game. The variance of the ratio estimator p = Σk / Σn over games,
    G / (G - 1) · Σ(k_g - p n_g)² / N², is divided by the binomial variance p (1 - p) / N. Rounds of one game share
    a line-up, a plan and an opponent, so a habit that is all-or-nothing by game varies far more than a coin
    flip per round would. The result is floored at 1: a game-steady habit is never given a narrower interval than
    the plain one. With one game, or at p = 0 or 1, there is no spread to measure and the result is 1."""
    pairs = [(k, n) for k, n in per_game if n > 0]
    g = len(pairs)
    big_n = sum(n for _, n in pairs)
    if g < 2 or big_n <= 0:
        return 1.0
    p = sum(k for k, _ in pairs) / big_n
    if p <= 0 or p >= 1:
        return 1.0
    var_games = g / (g - 1) * sum((k - p * n) ** 2 for k, n in pairs) / (big_n * big_n)
    return max(1.0, var_games / (p * (1 - p) / big_n))


def game_rate(per_game, z: float = Z95) -> dict:
    """A rate over rounds grouped by game, with a 95% interval that allows for rounds of one game being alike.

    ``per_game`` is one (k, n) pair per game. The interval is Wilson at p = Σk / Σn with the effective size
    n_eff = Σn / deff (``design_effect``), so it equals the plain Wilson interval when every game has the same
    rate (or there is one game) and widens when the rounds cluster by game. k, n and p are the plain counts."""
    pairs = [(int(k), int(n)) for k, n in per_game if n > 0]
    k = sum(a for a, _ in pairs)
    n = sum(b for _, b in pairs)
    if n <= 0:
        return {"k": 0, "n": 0, "p": 0.0, "lo": 0.0, "hi": 1.0, "confidence": "insufficient", "deff": 1.0,
                "n_eff": 0.0}
    deff = design_effect(pairs)
    lo, hi = _wilson_at(k / n, n / deff, z, k <= 0, k >= n)
    return {"k": k, "n": n, "p": k / n, "lo": lo, "hi": hi, "confidence": label_from_bound(n, lo), "deff": deff,
            "n_eff": n / deff}


def per_game_counts(k_keys, n_keys) -> list[tuple[int, int]]:
    """One (k, n) pair per game from round keys ``(game_id, round_no)``: the k rounds and the n rounds."""
    n_by = Counter(key[0] for key in set(n_keys))
    k_by = Counter(key[0] for key in set(k_keys))
    return [(k_by.get(g, 0), n) for g, n in n_by.items()]


def with_games(r: dict, k_keys, n_keys) -> dict:
    """A rate dict plus the distinct games behind its k rounds and its n rounds, with its interval and
    confidence label rebuilt by ``game_rate`` so they allow for rounds of one game being alike.
    k, n and p are kept; ``deff`` and ``n_eff`` are added."""
    g = game_rate(per_game_counts(k_keys, n_keys))
    if (g["k"], g["n"]) != (r["k"], r["n"]):
        raise ValueError(f"round keys give {g['k']}/{g['n']}, the rate is {r['k']}/{r['n']}")
    return {**r, "lo": g["lo"], "hi": g["hi"], "confidence": g["confidence"], "deff": g["deff"],
            "n_eff": g["n_eff"], "games_k": game_count(k_keys), "games_n": game_count(n_keys)}


def keyed_rate(k_keys, n_keys) -> dict:
    """A team rate straight from round keys: k = the distinct ``k_keys``, n = the distinct ``n_keys``, with the
    game-allowing interval and game counts of ``with_games``."""
    k, n = set(k_keys), set(n_keys)
    if not k <= n:
        raise ValueError(f"{len(k - n)} of the k round keys are not among the n round keys")
    return with_games(rate(len(k), len(n)).as_dict(), k, n)


def shannon_entropy(counts: list[int]) -> float:
    total = sum(counts)
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counts:
        if c > 0:
            q = c / total
            h -= q * math.log2(q)
    return h


def predictability(counts: list[int]) -> float:
    """1 - normalized entropy. 1.0 means always the same choice; 0.0 means perfectly uniform over the options."""
    k = sum(1 for c in counts if c > 0)
    opts = len(counts)
    if opts <= 1 or sum(counts) == 0:
        return 1.0 if k == 1 else 0.0
    return 1.0 - shannon_entropy(counts) / math.log2(opts)


def mean_direction(vectors: list[tuple[float, float]]) -> tuple[float, float, float]:
    """Mean 2D aim direction and resultant length R (0 means scattered, 1 means always the same direction)."""
    sx = sy = 0.0
    m = 0
    for vx, vy in vectors:
        norm = math.hypot(vx, vy)
        if norm > 1e-9:
            sx += vx / norm
            sy += vy / norm
            m += 1
    if m == 0:
        return 0.0, 0.0, 0.0
    r = math.hypot(sx, sy) / m
    nx, ny = (sx / (r * m), sy / (r * m)) if r > 1e-9 else (0.0, 0.0)
    return nx, ny, r


MIN_DIFF_ROUNDS = 10


def two_proportion_diff(k1: int, n1: int, k2: int, n2: int, min_n: int = MIN_DIFF_ROUNDS,
                        games1=None, games2=None) -> dict:
    """Difference in win rate with and without a pattern, with Newcombe's hybrid score 95% interval.

    The interval is method 10 of Newcombe (1998), built from the two Wilson intervals, so it stays inside
    [-1, 1] and behaves at 0% and 100%. Below ``min_n`` rounds on either side the difference is not
    reported (diff, lo and hi are None, reportable is False); the two win rates still are.
    ``games1`` / ``games2``, when given, are each side's (k, n) pairs per game: that side's Wilson interval is
    then ``game_rate``'s, so the difference allows for rounds of one game being alike as well.
    This is reported as an association, never as a causal effect."""
    out = two_proportion_diff_corrected(k1, n1, k2, n2, tests=1, min_n=min_n, games1=games1, games2=games2)
    del out["tests"], out["z"]
    return out


def bonferroni_z(tests: int, alpha: float = 0.05) -> float:
    """Two-sided z for a family of ``tests`` intervals with a combined error rate of at most ``alpha``:
    each interval is built at level 1 - alpha / tests, so z = Φ⁻¹(1 - alpha / (2 · tests)). One test is Z95."""
    if tests <= 1 and alpha == 0.05:
        return Z95
    return NormalDist().inv_cdf(1 - alpha / (2 * max(tests, 1)))


def two_proportion_diff_corrected(k1: int, n1: int, k2: int, n2: int, tests: int = 1, alpha: float = 0.05,
                                  min_n: int = MIN_DIFF_ROUNDS, games1=None, games2=None) -> dict:
    """``two_proportion_diff`` with Newcombe's interval built from Wilson intervals at the Bonferroni-corrected
    level for ``tests`` comparisons, so the chance that any of them excludes the true difference by chance is at
    most ``alpha``. ``tests=1`` is exactly ``two_proportion_diff``. ``z`` in the result is the z used.
    ``games1`` / ``games2`` are optional per-game (k, n) pairs, as in ``two_proportion_diff``."""
    z = bonferroni_z(tests, alpha)
    out = {"tests": tests, "z": z, "diff": None, "lo": None, "hi": None, "k_with": k1, "n_with": n1, "k_without": k2, "n_without": n2,
           "reportable": False}
    if n1 == 0 or n2 == 0:
        return out
    p1, p2 = k1 / n1, k2 / n2
    out.update(win_with=p1, win_without=p2)
    if n1 < min_n or n2 < min_n:
        return out
    l1, u1 = _side_interval(k1, n1, z, games1)
    l2, u2 = _side_interval(k2, n2, z, games2)
    d = p1 - p2
    out.update(diff=d, lo=d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2),
               hi=d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2), reportable=True)
    return out


def _side_interval(k: int, n: int, z: float, games) -> tuple[float, float]:
    """One side's interval for a Newcombe difference: plain Wilson, or ``game_rate``'s when per-game counts are given."""
    if games is None:
        return wilson(k, n, z)
    g = game_rate(games, z)
    if (g["k"], g["n"]) != (k, n):
        raise ValueError(f"per-game counts give {g['k']}/{g['n']}, the side is {k}/{n}")
    return g["lo"], g["hi"]
