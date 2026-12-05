import math
from decimal import Decimal
from typing import Union

# Floating-point noise tolerance (not a modelling choice).
# Operators can land a hair outside [0, 1] (e.g. u = -1e-30) or a hair away from an
# exact 0 or 1. Values within this distance are treated as that bound.
# It is far below any uncertainty finite evidence can realistically give
# (u = W / (W + r + s) = 1e-12 needs r + s ~ 2e12), so a small but real uncertainty
# is never mistaken for a dogmatic opinion (Book Section 2.1: finite evidence => u > 0).
ZERO_TOLERANCE = Decimal("1e-12")

# How far b + d + u may be from 1 for values typed in by a user (e.g. 0.33, 0.33, 0.34).
SUM_TOLERANCE = Decimal("1e-5")


class BinomialOpinion:
    """
    A binomial opinion w = (b, d, u, a) in subjective logic (Book Section 3.2):
    belief b, disbelief d and uncertainty u with b + d + u = 1, and base rate a.

    Opinions are read-only: a new opinion only comes from the constructor or from an
    operator (fusion, discounting), so it can never be made invalid by hand.
    """

    def __init__(self, belief, disbelief, uncertainty, base_rate=0.5):
        """
        Args:
            belief (float): b, in [0, 1].
            disbelief (float): d, in [0, 1].
            uncertainty (float): u, in [0, 1].
            base_rate (float): a, the prior probability, in [0, 1] (default 0.5).

        Raises:
            ValueError: If a value is outside [0, 1] or b + d + u != 1.
        """
        self._belief = self._to_unit_decimal("belief", belief)
        self._disbelief = self._to_unit_decimal("disbelief", disbelief)
        self._uncertainty = self._to_unit_decimal("uncertainty", uncertainty)
        self._base_rate = self._to_unit_decimal("base_rate", base_rate)
        self.validate_opinion()

    @staticmethod
    def _to_unit_decimal(name, value):
        """Convert value to Decimal (full precision, no rounding) and check it is in [0, 1]."""
        value = Decimal(value)
        # Snap floating-point noise just outside [0, 1] back onto the bound.
        if -ZERO_TOLERANCE <= value < 0:
            value = Decimal(0)
        if 1 < value <= 1 + ZERO_TOLERANCE:
            value = Decimal(1)
        if not 0 <= value <= 1:
            raise ValueError(f"{name} must be between 0 and 1, got {value}.")
        return value

    def validate_opinion(self):
        """
        Check the additivity requirement b + d + u = 1 (Book Eq 3.1).

        Raises:
            ValueError: If the sum is further than SUM_TOLERANCE from 1.
        """
        total = self._belief + self._disbelief + self._uncertainty
        if abs(total - 1) > SUM_TOLERANCE:
            raise ValueError(f"The sum of belief({self.belief}), disbelief({self.disbelief}), and uncertainty({self.uncertainty}) must equal 1 != {total}.")

    # Read-only components. There are deliberately no setters (see class docstring).

    @property
    def belief(self):
        return float(self._belief)

    @property
    def disbelief(self):
        return float(self._disbelief)

    @property
    def uncertainty(self):
        return float(self._uncertainty)

    @property
    def base_rate(self):
        return float(self._base_rate)

    # Special opinions (Book Section 3.2, Table 3.2).

    @classmethod
    def vacuous(cls, base_rate=0.5):
        """The vacuous opinion (0, 0, 1, a): no evidence at all. Its projected probability is a."""
        return cls(0, 0, 1, base_rate)

    def is_vacuous(self):
        """True if u = 1 (total uncertainty, b = d = 0)."""
        return self._uncertainty >= 1 - ZERO_TOLERANCE

    def is_dogmatic(self):
        """True if u = 0 (no uncertainty: b + d = 1). Only infinite evidence gives this."""
        return self._uncertainty <= ZERO_TOLERANCE

    def is_absolute(self):
        """True if b = 1 (TRUE) or d = 1 (FALSE). Absolute opinions are also dogmatic."""
        return self._belief >= 1 - ZERO_TOLERANCE or self._disbelief >= 1 - ZERO_TOLERANCE

    def to_json(self):
        """
        Returns the opinion as a JSON object.
        """
        return {
            "belief": self.belief,
            "disbelief": self.disbelief,
            "uncertainty": self.uncertainty,
            "base_rate": self.base_rate
        }

    @classmethod
    def from_json(cls, opinion_json):
        """
        Creates a BinomialOpinion object from a JSON object.

        Args:
            opinion_json (dict): A JSON-like dictionary containing keys for 'belief', 'disbelief', 'uncertainty', and 'base_rate'.

        Returns:
            BinomialOpinion: An instance of BinomialOpinion initialized from the provided JSON.

        Raises:
            ValueError: If the input is not a dictionary or is missing any of the required keys.
        """
        # Check that the json object is valid
        if not isinstance(opinion_json, dict):
            raise ValueError("JSON object must be a dictionary.")
        required_keys = ["belief", "disbelief", "uncertainty", "base_rate"]
        if not all(key in opinion_json for key in required_keys):
            raise ValueError("JSON object must contain the keys 'belief', 'disbelief', 'uncertainty', and 'base_rate'.")

        return cls(
            opinion_json["belief"], 
            opinion_json["disbelief"], 
            opinion_json["uncertainty"], 
            opinion_json.get("base_rate", 0.5)  # Assuming default base_rate as 0.5 if not specified
        )

    def probability(self) -> Union[float, int]:
        """
        Calculates the expected probability of the opinion.
        
        Returns:
            float | int: The probability of the binomial opinion, which could be either a float or an int.
        
        Raises:
            ValueError: If the calculated probability is not between 0 and 1.
        """
        # Use Decimal for precise calculation
        probability = self._belief + self._base_rate * self._uncertainty

        # Add error check that the probability is between 0 and 1
        if not Decimal(0) <= probability <= Decimal(1):
            raise ValueError("Probability must be between 0 and 1.")

        # Convert to float before returning
        return float(probability)
    
    @staticmethod
    def _check_evidence_value(name, value, allow_zero=True):
        """Evidence values are real numbers (Book Section 3.4); bool is rejected even though it is an int."""
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"'{name}' must be a finite real number, got {value!r}.")
        if value < 0 or (value == 0 and not allow_zero):
            raise ValueError(f"'{name}' must be {'non-negative' if allow_zero else 'positive'}, got {value!r}.")

    @classmethod
    def from_evidence(cls, r, s, base_rate=0.5, W=2):
        """
        Map evidence to a binomial opinion (Book Definition 3.3, Eq 3.11).

            b = r / (W + r + s)
            d = s / (W + r + s)
            u = W / (W + r + s)

        No evidence (r = s = 0) gives the vacuous opinion (0, 0, 1, a). Finite evidence
        always gives u > 0: only infinite evidence makes an opinion dogmatic.

        Args:
            r (float): Positive evidence, a real number >= 0.
            s (float): Negative evidence, a real number >= 0.
            base_rate (float): Base rate a, default 0.5.
            W (float): Non-informative prior weight, > 0. The default 2 makes the vacuous
                opinion with a = 1/2 match the uniform Beta(1, 1) (Book Section 3.5.2).

        Raises:
            ValueError: If r or s is negative, W is not positive, or any of them is not a finite real number.
        """
        cls._check_evidence_value("r", r)
        cls._check_evidence_value("s", s)
        cls._check_evidence_value("W", W, allow_zero=False)

        r, s, W = Decimal(r), Decimal(s), Decimal(W)
        total = W + r + s
        return cls(r / total, s / total, W / total, base_rate)

    def to_evidence(self, W=2):
        """
        Map the opinion back to evidence (r, s): the inverse of from_evidence (Book Definition 3.3, Eq 3.11).

            u != 0:  r = W * b / u,  s = W * d / u
            u == 0:  r = b * inf,    s = d * inf

        A dogmatic opinion (u = 0) stands for infinite evidence (a Dirac delta PDF). Its
        component is inf where the belief (or disbelief) is positive, and 0.0 where it is 0,
        which avoids the floating-point 0 * inf = nan.

        Args:
            W (float): Non-informative prior weight, > 0, default 2. Use the same W as from_evidence.

        Returns:
            tuple[float, float]: (r, s).
        """
        self._check_evidence_value("W", W, allow_zero=False)

        if self.is_dogmatic():
            r = math.inf if self._belief > 0 else 0.0
            s = math.inf if self._disbelief > 0 else 0.0
            return r, s

        W = Decimal(W)
        r = W * self._belief / self._uncertainty
        s = W * self._disbelief / self._uncertainty
        return float(r), float(s)

    def __str__(self):
        """
        Returns a string representation of the binomial opinion.

        Returns:
            str: A string describing the binomial opinion.
        """
        return (f"BinomialOpinion(belief={self.belief:.3f}, disbelief={self.disbelief:.3f}, "
                f"uncertainty={self.uncertainty:.3f}, base_rate={self.base_rate:.3f})")
    
    def __repr__(self):
        return f"BinomialOpinion(belief={float(self.belief)}, disbelief={float(self.disbelief)}, uncertainty={float(self.uncertainty)}, base_rate={float(self.base_rate)})"    

    def cumulative_fusion(self, other: "BinomialOpinion", gamma=0.5):
        """
        Aleatory cumulative belief fusion, A-CBF (Book Section 12.3.1, Definition 12.5).

        Use it when the two opinions rest on different (independent) evidence, for example a
        long-term opinion and a new observation window. It is the same as adding up the
        evidence: from_evidence(r1, s1) fused with from_evidence(r2, s2) has the (b, d, u)
        of from_evidence(r1 + r2, s1 + s2). A vacuous opinion is the neutral element.

        Args:
            other: The opinion to fuse with (self is A, other is B).
            gamma: Only used when both opinions are dogmatic (Case II): the relative weight
                gamma_A of self, so gamma_B = 1 - gamma. The default 0.5 weighs both equally.
                When fusing more than two dogmatic opinions one after another, pass the
                accumulated relative weight to keep the fusion associative.

        Returns:
            BinomialOpinion: The fused opinion.
        """
        bA, dA, uA, aA = self._belief, self._disbelief, self._uncertainty, self._base_rate
        bB, dB, uB, aB = other._belief, other._disbelief, other._uncertainty, other._base_rate

        # Case II: both opinions are dogmatic (u = 0), so the Case I formulas divide by zero.
        # The book defines this case as the limit u_A, u_B -> 0: a gamma-weighted average.
        if self.is_dogmatic() and other.is_dogmatic():
            if not 0 <= gamma <= 1:
                raise ValueError(f"gamma must be between 0 and 1, got {gamma}.")
            gamma_A = Decimal(gamma)
            gamma_B = 1 - gamma_A
            b = gamma_A * bA + gamma_B * bB
            d = gamma_A * dA + gamma_B * dB
            a = gamma_A * aA + gamma_B * aB
            return BinomialOpinion(b, d, 0, a)

        # Case I: at least one opinion has uncertainty.
        denominator = uA + uB - uA * uB
        b = (bA * uB + bB * uA) / denominator
        d = (dA * uB + dB * uA) / denominator
        u = (uA * uB) / denominator

        # Base rate: the evidence-weighted average of the two base rates (Book Section 12.3.1).
        # With both opinions vacuous there is no evidence to weigh by (the formula is 0/0),
        # so the book uses the plain average.
        if self.is_vacuous() and other.is_vacuous():
            a = (aA + aB) / 2
        else:
            a = (aA * uB + aB * uA - (aA + aB) * uA * uB) / (uA + uB - 2 * uA * uB)

        return BinomialOpinion(b, d, u, a)

    def trust_discounting(self, other: "BinomialOpinion"):
        """
        Probability-sensitive trust discounting (Book Section 14.3, Definition 14.6, Eq 14.6).

        self is A's trust opinion about source B, and other is B's opinion about X. The result is
        A's derived opinion about X: B's belief and disbelief are scaled by how much A trusts B,
        measured by the projected probability P of the trust opinion. The rest becomes uncertainty.

            P = b_trust + a_trust * u_trust
            b = P * b_B
            d = P * d_B
            u = 1 - P * (b_B + d_B)
            a = a_B

        Full trust (P = 1) returns B's opinion. Full distrust (P = 0) returns a vacuous opinion.
        Vacuous trust gives P = a_trust, so the trust base rate still matters (Book Section 14.3.3).

        Args:
            other: B's opinion about X.

        Returns:
            BinomialOpinion: A's derived opinion about X.
        """
        # Use the internal Decimal values; going through float would lose precision.
        P = self._belief + self._base_rate * self._uncertainty
        b = P * other._belief
        d = P * other._disbelief
        u = 1 - P * (other._belief + other._disbelief)
        # The base rate is B's, about X. A's trust base rate only enters through P.
        a = other._base_rate

        return BinomialOpinion(b, d, u, a)

    def average_fusion(self, other: "BinomialOpinion"):
        """
        Averaging belief fusion, ABF (Book Section 12.4).

        Use it when the two opinions may rest on the same (dependent) evidence, for example
        two sources that observed the same thing. ABF is idempotent (fusing an opinion with
        itself returns it) but has no neutral element: even a vacuous opinion carries equal
        weight and pulls the result towards more uncertainty (Book Section 12.1.2).

        Args:
            other: The opinion to fuse with (self is A, other is B).

        Returns:
            BinomialOpinion: The fused opinion.
        """
        bA, dA, uA, aA = self._belief, self._disbelief, self._uncertainty, self._base_rate
        bB, dB, uB, aB = other._belief, other._disbelief, other._uncertainty, other._base_rate

        # Case II: both opinions are dogmatic (u = 0), so the Case I formulas divide by zero.
        # Book Eq 12.19: a gamma-weighted average, where for dogmatic arguments
        # gamma_A = gamma_B = 0.5. ABF is not associative, so no gamma argument is needed.
        if self.is_dogmatic() and other.is_dogmatic():
            b = (bA + bB) / 2
            d = (dA + dB) / 2
            a = (aA + aB) / 2
            return BinomialOpinion(b, d, 0, a)

        # Case I: at least one opinion has uncertainty.
        b = (bA * uB + bB * uA) / (uA + uB)
        d = (dA * uB + dB * uA) / (uA + uB)
        u = (2 * uA * uB) / (uA + uB)
        # Base rate: the plain average, not weighted by uncertainty (Book Section 12.4).
        a = (aA + aB) / 2

        return BinomialOpinion(b, d, u, a)

# TODO: Weighted Belief Fusion (Eq: 12.22)
