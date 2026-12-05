import math
import json
import random

from subjective_logic import BinomialOpinion
import pytest

# Helper functions

def validate_binomial_opinion(opinion: "BinomialOpinion"):
    assert 0 <= opinion.belief <= 1
    assert 0 <= opinion.disbelief <= 1
    assert 0 <= opinion.uncertainty <= 1
    assert 0 <= opinion.base_rate <= 1
    assert 0.999 <= opinion.belief + opinion.disbelief + opinion.uncertainty <= 1.001

def compare_binomial_opinions(opinion1, opinion2):
    """
    Compare two BinomialOpinion instances.
    """
    assert opinion1.belief == pytest.approx(opinion2.belief, rel=1e-2)
    assert opinion1.disbelief == pytest.approx(opinion2.disbelief, rel=1e-2)
    assert opinion1.uncertainty == pytest.approx(opinion2.uncertainty, rel=1e-2)
    assert opinion1.base_rate == pytest.approx(opinion2.base_rate, rel=1e-2)

# Unit Tests

def test_binomial_opinion_initialization():
    opinion = BinomialOpinion(belief=0.5, disbelief=0.3, uncertainty=0.2, base_rate=0.5)
    assert opinion.belief == pytest.approx(0.5)
    assert opinion.disbelief == pytest.approx(0.3)
    assert opinion.uncertainty == pytest.approx(0.2)
    assert opinion.base_rate == pytest.approx(0.5)

def test_binomial_opinion_to_from_json():
    opinion1 = BinomialOpinion(belief=0.5, disbelief=0.3, uncertainty=0.2, base_rate=0.5)
    opinion2 = BinomialOpinion.from_json(opinion1.to_json())
    
    compare_binomial_opinions(opinion1, opinion2)

def test_binomial_opinion_from_evidence():
    opinion = BinomialOpinion.from_evidence(r=2, s=1, base_rate=0.5, W=2)
    assert opinion.belief == pytest.approx(0.4)
    assert opinion.disbelief == pytest.approx(0.2)
    assert opinion.uncertainty == pytest.approx(0.4)
    assert opinion.base_rate == pytest.approx(0.5)

def test_binomial_opinion_cumulative_fusion():
    opinion1 = BinomialOpinion(belief=0.5, disbelief=0.3, uncertainty=0.2, base_rate=0.5)
    opinion2 = BinomialOpinion(belief=0.6, disbelief=0.2, uncertainty=0.2, base_rate=0.5)
    fused_opinion = opinion1.cumulative_fusion(opinion2)

    validate_binomial_opinion(fused_opinion)
    
    # specify a custom tolerance for the comparison - sets the relative tolerance to 1% of the expected value
    assert fused_opinion.belief == pytest.approx(0.611, rel=1e-2)
    assert fused_opinion.disbelief == pytest.approx(0.278, rel=1e-2)
    assert fused_opinion.uncertainty == pytest.approx(0.111, rel=1e-2)
    assert fused_opinion.base_rate == pytest.approx(0.5, rel=1e-2)

def test_binomial_opinion_trust_discounting():
    opinion1 = BinomialOpinion(belief=0.2, disbelief=0.4, uncertainty=0.4, base_rate=0.75)
    opinion2 = BinomialOpinion(belief=0.45, disbelief=0.35, uncertainty=0.2, base_rate=0.25)
    trust_discounted_opinion = opinion1.trust_discounting(opinion2)

    validate_binomial_opinion(trust_discounted_opinion)
    
    # specify a custom tolerance for the comparison - sets the relative tolerance to 1% of the expected value
    # Eq: 14.8
    assert trust_discounted_opinion.belief == pytest.approx(0.225, rel=1e-2)
    assert trust_discounted_opinion.disbelief == pytest.approx(0.175, rel=1e-2)
    assert trust_discounted_opinion.uncertainty == pytest.approx(0.600, rel=1e-2)
    assert trust_discounted_opinion.base_rate == pytest.approx(0.250, rel=1e-2)

def test_binomial_opinion_average_fusion():
    opinion1 = BinomialOpinion(belief=0.55, disbelief=0.21, uncertainty=0.24, base_rate=0.28)
    opinion2 = BinomialOpinion(belief=0.16, disbelief=0.64, uncertainty=0.2, base_rate=0.82)
    average_fused_opinion = opinion1.average_fusion(opinion2)

    validate_binomial_opinion(average_fused_opinion)
    
    # specify a custom tolerance for the comparison - sets the relative tolerance to 1% of the expected value
    assert average_fused_opinion.belief == pytest.approx(0.34, rel=1e-2)
    assert average_fused_opinion.disbelief == pytest.approx(0.4445, rel=1e-2)
    assert average_fused_opinion.uncertainty == pytest.approx(0.22, rel=1e-2)
    assert average_fused_opinion.base_rate == pytest.approx(0.55, rel=1e-2)



@pytest.mark.parametrize(
    ("initial", "updates"),
    [
        ((0, 0), [(10, 0)] * 1000),
        ((0, 0), [(10, 0)] * 10000),
        ((0, 0), [(10, 0)] * 1000 + [(0, 10)] * 500),
        ((100_000, 0), [(0, 1000)] * 100),
        ((1_000_000, 0), [(0, 10_000)] * 100),
        ((5_000_000, 0), [(0, 50_000)] * 100),
    ],
)
def test_cumulative_fusion_preserves_evidence(initial, updates):
    r, s = initial
    opinion = BinomialOpinion.from_evidence(r, s)
    for dr, ds in updates:
        r += dr
        s += ds
        opinion = opinion.cumulative_fusion(BinomialOpinion.from_evidence(dr, ds))

    denominator = r + s + 2
    assert opinion.probability() == pytest.approx((r + 1) / denominator, abs=1e-10, rel=0)
    assert opinion.belief == pytest.approx(r / denominator, rel=1e-10)
    assert opinion.disbelief == pytest.approx(s / denominator, rel=1e-10)
    assert opinion.uncertainty == pytest.approx(2 / denominator, rel=1e-10)


@pytest.mark.parametrize(("method", "total_evidence"), [("cumulative_fusion", 10_000_000), ("average_fusion", 5_000_000)])
def test_high_evidence_opinions_are_not_dogmatic(method, total_evidence):
    opinion = BinomialOpinion.from_evidence(5_000_000, 0)
    opposite = BinomialOpinion.from_evidence(0, 5_000_000)
    assert opinion.uncertainty == pytest.approx(2 / 5_000_002, rel=1e-12)
    assert opinion.uncertainty > 0
    fused = getattr(opinion, method)(opposite)
    assert fused.probability() == pytest.approx(0.5, abs=1e-10, rel=0)
    assert fused.uncertainty == pytest.approx(2 / (total_evidence + 2), rel=1e-10)


def test_json_keeps_tiny_uncertainty_and_base_rate():
    opinion = BinomialOpinion.from_evidence(5_000_000, 3, base_rate=0.123456789)
    restored = BinomialOpinion.from_json(json.loads(json.dumps(opinion.to_json())))
    assert restored.to_json() == opinion.to_json()
    assert restored.uncertainty == pytest.approx(2 / 5_000_005, rel=1e-12)
    assert restored.base_rate == 0.123456789


def test_random_evidence_matches_direct_projection_at_every_step():
    generator = random.Random(197)
    for _ in range(25):
        r = s = 0
        opinion = BinomialOpinion.from_evidence(0, 0)
        for _ in range(100):
            dr, ds = generator.randrange(21), generator.randrange(21)
            r += dr
            s += ds
            opinion = opinion.cumulative_fusion(BinomialOpinion.from_evidence(dr, ds))
            assert opinion.probability() == pytest.approx((r + 1) / (r + s + 2), abs=1e-9, rel=0)


# ---------------------------------------------------------------------------
# Opinion invariants and special opinions (issue #4, Book Section 3.2, Table 3.2)
# ---------------------------------------------------------------------------

def test_vacuous_opinion_projects_to_base_rate():
    # Vacuous: u = 1, b = d = 0, so P = b + a*u = a (Book Eq 3.2).
    opinion = BinomialOpinion.vacuous(base_rate=0.3)
    assert (opinion.belief, opinion.disbelief, opinion.uncertainty, opinion.base_rate) == (0, 0, 1, 0.3)
    assert opinion.probability() == pytest.approx(0.3)
    assert opinion.is_vacuous() and not opinion.is_dogmatic() and not opinion.is_absolute()


def test_dogmatic_opinion_projects_to_belief():
    # Dogmatic: u = 0, so P = b whatever the base rate.
    opinion = BinomialOpinion(0.7, 0.3, 0, base_rate=0.9)
    assert opinion.probability() == pytest.approx(0.7)
    assert opinion.is_dogmatic() and not opinion.is_vacuous() and not opinion.is_absolute()


@pytest.mark.parametrize(("belief", "disbelief", "expected_p"), [(1, 0, 1.0), (0, 1, 0.0)])
def test_absolute_opinions_are_true_or_false(belief, disbelief, expected_p):
    # Absolute: b = 1 (TRUE) or d = 1 (FALSE). A special case of dogmatic.
    opinion = BinomialOpinion(belief, disbelief, 0, base_rate=0.5)
    assert opinion.probability() == expected_p
    assert opinion.is_absolute() and opinion.is_dogmatic()


def test_small_real_uncertainty_is_not_dogmatic():
    # Book Section 2.1: finite evidence always leaves u > 0. A tiny u must stay uncertain.
    opinion = BinomialOpinion.from_evidence(10**9, 0)
    assert opinion.uncertainty > 0
    assert not opinion.is_dogmatic()


def test_floating_point_noise_is_snapped_to_the_bounds():
    # 1 - 0.7 - 0.3 is not exactly 0 in floating point; it must still be accepted as u = 0.
    opinion = BinomialOpinion(0.7, 0.3, 1 - 0.7 - 0.3)
    assert opinion.is_dogmatic()
    assert BinomialOpinion(0, 0, 1 + 1e-15).uncertainty == 1


@pytest.mark.parametrize("field", ["belief", "disbelief", "uncertainty", "base_rate"])
def test_opinion_is_read_only(field):
    # Opinions change only through operators, so b + d + u = 1 can never be broken by hand.
    opinion = BinomialOpinion(0.5, 0.3, 0.2)
    with pytest.raises(AttributeError):
        setattr(opinion, field, 0.9)


@pytest.mark.parametrize(
    "values",
    [
        (0.5, 0.5, 0.5, 0.5),   # sum 1.5
        (0.2, 0.2, 0.2, 0.5),   # sum 0.6
        (-0.1, 0.6, 0.5, 0.5),  # negative belief
        (0.5, 0.3, 0.2, 1.5),   # base rate above 1
    ],
)
def test_invalid_opinions_are_rejected(values):
    with pytest.raises(ValueError):
        BinomialOpinion(*values)


# ---------------------------------------------------------------------------
# Evidence <-> opinion mapping (issue #5, Book Definition 3.3, Eq 3.11)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("r", "s", "expected"),
    [
        (0, 0, (0, 0, 1)),          # no evidence: vacuous
        (5, 0, (5 / 7, 0, 2 / 7)),  # no negative evidence: d = 0
        (0, 5, (0, 5 / 7, 2 / 7)),  # no positive evidence: b = 0
        (2, 1, (0.4, 0.2, 0.4)),
        (2.5, 1.5, (2.5 / 6, 1.5 / 6, 2 / 6)),  # evidence is real-valued
    ],
)
def test_from_evidence(r, s, expected):
    opinion = BinomialOpinion.from_evidence(r, s, base_rate=0.3)
    assert (opinion.belief, opinion.disbelief, opinion.uncertainty) == pytest.approx(expected, abs=1e-15)
    # P = (r + a*W) / (r + s + W)
    assert opinion.probability() == pytest.approx((r + 0.3 * 2) / (r + s + 2), abs=1e-15)


def test_from_evidence_without_evidence_is_vacuous():
    opinion = BinomialOpinion.from_evidence(0, 0, base_rate=0.3)
    assert opinion.is_vacuous()
    assert opinion.probability() == pytest.approx(0.3)


def test_from_evidence_with_other_prior_weight():
    opinion = BinomialOpinion.from_evidence(3, 1, W=4)
    assert (opinion.belief, opinion.disbelief, opinion.uncertainty) == pytest.approx((3 / 8, 1 / 8, 4 / 8))


def test_finite_evidence_is_never_dogmatic():
    opinion = BinomialOpinion.from_evidence(5_000_000, 0)
    assert opinion.uncertainty == pytest.approx(2 / 5_000_002, rel=1e-12)
    assert not opinion.is_dogmatic()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"r": -1, "s": 0},
        {"r": 0, "s": -0.5},
        {"r": True, "s": 0},          # bool is an int subclass, but is not evidence
        {"r": "1", "s": 0},
        {"r": math.inf, "s": 0},
        {"r": math.nan, "s": 0},
        {"r": 0, "s": 0, "W": 0},     # would divide by zero
        {"r": 1, "s": 1, "W": -2},
    ],
)
def test_from_evidence_rejects_invalid_input(kwargs):
    with pytest.raises(ValueError):
        BinomialOpinion.from_evidence(**kwargs)


@pytest.mark.parametrize(("r", "s", "W"), [(0, 0, 2), (7, 3, 2), (2.5, 0, 2), (0, 9, 4)])
def test_to_evidence_inverts_from_evidence(r, s, W):
    assert BinomialOpinion.from_evidence(r, s, W=W).to_evidence(W=W) == pytest.approx((r, s))


@pytest.mark.parametrize(
    ("opinion", "expected"),
    [
        (BinomialOpinion(0.6, 0.4, 0), (math.inf, math.inf)),
        (BinomialOpinion(1, 0, 0), (math.inf, 0.0)),   # 0 * inf must be 0, not nan
        (BinomialOpinion(0, 1, 0), (0.0, math.inf)),
    ],
)
def test_to_evidence_of_dogmatic_opinion_is_infinite(opinion, expected):
    # Book Eq 3.11, u = 0 branch: r = b * inf, s = d * inf.
    assert opinion.to_evidence() == expected


# ---------------------------------------------------------------------------
# Cumulative fusion (issue #6, Book Section 12.3.1, Definition 12.5)
# ---------------------------------------------------------------------------

def components(opinion):
    return (opinion.belief, opinion.disbelief, opinion.uncertainty, opinion.base_rate)


def test_cumulative_fusion_book_example():
    # Book Table 14.3 (Section 14.4): fusing two discounted opinions about mechanic Eric.
    # The book prints inputs and results rounded to 3 decimals, so compare to within 1e-3.
    fused = BinomialOpinion(0.630, 0.000, 0.370, 0.4).cumulative_fusion(BinomialOpinion(0.600, 0.075, 0.325, 0.4))
    assert components(fused) == pytest.approx((0.743, 0.048, 0.209, 0.400), abs=1e-3)
    assert fused.probability() == pytest.approx(0.826, abs=1e-3)


def test_cumulative_fusion_with_vacuous_is_neutral():
    opinion = BinomialOpinion(0.5, 0.3, 0.2, base_rate=0.7)
    vacuous = BinomialOpinion.vacuous(base_rate=0.1)
    assert components(opinion.cumulative_fusion(vacuous)) == pytest.approx(components(opinion))
    assert components(vacuous.cumulative_fusion(opinion)) == pytest.approx(components(opinion))


def test_cumulative_fusion_of_two_vacuous_opinions_averages_base_rates():
    fused = BinomialOpinion.vacuous(0.2).cumulative_fusion(BinomialOpinion.vacuous(0.6))
    assert components(fused) == pytest.approx((0, 0, 1, 0.4))


def test_cumulative_fusion_with_one_dogmatic_opinion_keeps_it():
    # Infinite evidence outweighs any finite evidence.
    dogmatic = BinomialOpinion(0.8, 0.2, 0, base_rate=0.3)
    uncertain = BinomialOpinion(0.1, 0.5, 0.4, base_rate=0.9)
    assert components(dogmatic.cumulative_fusion(uncertain)) == pytest.approx(components(dogmatic))
    assert components(uncertain.cumulative_fusion(dogmatic)) == pytest.approx(components(dogmatic))


def test_cumulative_fusion_of_two_dogmatic_opinions_case_2():
    A = BinomialOpinion(1, 0, 0, base_rate=0.2)
    B = BinomialOpinion(0, 1, 0, base_rate=0.6)
    # Default gamma_A = gamma_B = 0.5.
    assert components(A.cumulative_fusion(B)) == pytest.approx((0.5, 0.5, 0, 0.4))
    # gamma_A = 0.75: b = 0.75*1, d = 0.25*1, a = 0.75*0.2 + 0.25*0.6.
    assert components(A.cumulative_fusion(B, gamma=0.75)) == pytest.approx((0.75, 0.25, 0, 0.3))
    with pytest.raises(ValueError):
        A.cumulative_fusion(B, gamma=1.5)


def test_cumulative_fusion_is_commutative():
    A = BinomialOpinion(0.55, 0.21, 0.24, base_rate=0.28)
    B = BinomialOpinion(0.16, 0.64, 0.20, base_rate=0.82)
    assert components(A.cumulative_fusion(B)) == pytest.approx(components(B.cumulative_fusion(A)))


@pytest.mark.parametrize(("r1", "s1", "r2", "s2"), [(0, 0, 3, 1), (4, 0, 0, 6), (2.5, 1, 7, 3)])
def test_cumulative_fusion_adds_evidence(r1, s1, r2, s2):
    # Book Section 12.3: cumulative fusion is the same as adding the evidence.
    fused = BinomialOpinion.from_evidence(r1, s1).cumulative_fusion(BinomialOpinion.from_evidence(r2, s2))
    assert components(fused) == pytest.approx(components(BinomialOpinion.from_evidence(r1 + r2, s1 + s2)))


def test_cumulative_fusion_base_rate_is_evidence_weighted():
    # Book Section 12.3.1: unequal base rates fuse to the evidence-weighted average.
    # A has 8 observations, B has 2: a = (8*0.2 + 2*0.7) / 10 = 0.3.
    fused = BinomialOpinion.from_evidence(6, 2, base_rate=0.2).cumulative_fusion(
        BinomialOpinion.from_evidence(1, 1, base_rate=0.7))
    assert fused.base_rate == pytest.approx(0.3)
    assert fused.to_evidence() == pytest.approx((7, 3))


# ---------------------------------------------------------------------------
# Averaging fusion (issue #7, Book Section 12.4, Eq 12.19)
# ---------------------------------------------------------------------------

def test_average_fusion_is_idempotent():
    opinion = BinomialOpinion(0.5, 0.3, 0.2, base_rate=0.7)
    assert components(opinion.average_fusion(opinion)) == pytest.approx(components(opinion))


def test_average_fusion_is_commutative():
    A = BinomialOpinion(0.55, 0.21, 0.24, base_rate=0.28)
    B = BinomialOpinion(0.16, 0.64, 0.20, base_rate=0.82)
    assert components(A.average_fusion(B)) == pytest.approx(components(B.average_fusion(A)))


def test_average_fusion_with_vacuous_is_not_neutral():
    # Book Section 12.1.2: ABF has no neutral element; a vacuous opinion adds uncertainty.
    # With u_A = 1: b = b_B / (1 + u_B), d = d_B / (1 + u_B), u = 2 u_B / (1 + u_B).
    opinion = BinomialOpinion(0.6, 0.2, 0.2, base_rate=0.4)
    fused = BinomialOpinion.vacuous(base_rate=0.8).average_fusion(opinion)
    assert components(fused) == pytest.approx((0.6 / 1.2, 0.2 / 1.2, 0.4 / 1.2, 0.6))


def test_average_fusion_of_two_vacuous_opinions_averages_base_rates():
    fused = BinomialOpinion.vacuous(0.2).average_fusion(BinomialOpinion.vacuous(0.6))
    assert components(fused) == pytest.approx((0, 0, 1, 0.4))


def test_average_fusion_with_one_dogmatic_opinion_keeps_its_belief():
    dogmatic = BinomialOpinion(0.8, 0.2, 0, base_rate=0.3)
    uncertain = BinomialOpinion(0.1, 0.5, 0.4, base_rate=0.9)
    # b and d come from the dogmatic opinion; the base rate is still the plain average.
    assert components(dogmatic.average_fusion(uncertain)) == pytest.approx((0.8, 0.2, 0, 0.6))


def test_average_fusion_of_two_dogmatic_opinions_case_2():
    # Book Eq 12.19 with gamma_A = gamma_B = 0.5: the plain average.
    fused = BinomialOpinion(0.99, 0.01, 0, base_rate=0.2).average_fusion(BinomialOpinion(0.01, 0.99, 0, base_rate=0.6))
    assert components(fused) == pytest.approx((0.5, 0.5, 0, 0.4))


# ---------------------------------------------------------------------------
# Trust discounting (issue #8, Book Section 14.3, Definition 14.6)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("trust", "advice", "expected"),
    [
        # Book Figure 14.6: vacuous trust in a stranger with trust base rate 0.9, so P = 0.9.
        ((0.00, 0.00, 1.00, 0.90), (0.95, 0.00, 0.05, 0.20), (0.855, 0.000, 0.145, 0.20)),
        # Book Table 14.3: P = 0.4 + 0.6 * 0.5 = 0.7.
        ((0.40, 0.10, 0.50, 0.60), (0.90, 0.00, 0.10, 0.40), (0.630, 0.000, 0.370, 0.40)),
    ],
)
def test_trust_discounting_book_examples(trust, advice, expected):
    derived = BinomialOpinion(*trust).trust_discounting(BinomialOpinion(*advice))
    assert components(derived) == pytest.approx(expected)


def test_trust_discounting_with_full_trust_returns_advice():
    advice = BinomialOpinion(0.45, 0.35, 0.20, base_rate=0.25)
    derived = BinomialOpinion(1, 0, 0, base_rate=0.1).trust_discounting(advice)
    assert components(derived) == pytest.approx(components(advice))


def test_trust_discounting_with_full_distrust_is_vacuous():
    advice = BinomialOpinion(0.45, 0.35, 0.20, base_rate=0.25)
    derived = BinomialOpinion(0, 1, 0, base_rate=0.9).trust_discounting(advice)
    assert derived.is_vacuous()
    assert derived.base_rate == pytest.approx(0.25)


def test_trust_discounting_of_dogmatic_advice():
    # u = 1 - P * (b + d) = 1 - P when the advice is dogmatic.
    derived = BinomialOpinion(0.2, 0.4, 0.4, base_rate=0.75).trust_discounting(BinomialOpinion(0.7, 0.3, 0))
    assert components(derived) == pytest.approx((0.35, 0.15, 0.5, 0.5))


def test_trust_discounting_of_vacuous_advice_is_vacuous():
    derived = BinomialOpinion(0.9, 0.0, 0.1).trust_discounting(BinomialOpinion.vacuous(0.3))
    assert derived.is_vacuous()
    assert derived.base_rate == pytest.approx(0.3)
