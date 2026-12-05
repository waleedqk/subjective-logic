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
    
    @classmethod
    def from_evidence(cls, r, s, base_rate=0.5, W=2):
        """
        Get a binomial opinion based on positive and negative evidence.

        Args:
            r (int): Positive evidence. Must be a positive integer.
            s (int): Negative evidence. Must be a positive integer.
            a (float): Base rate, default is 0.5.
            W (float): Non-informative prior weight, default is 2.
        
        Returns:
            BinomialOpinion: An instance of BinomialOpinion initialized from evidence.

        Raises:
            ValueError: If 'r' or 's' are non-negative integer.
        """
        
        # Validate that r and s are positive integers
        if not isinstance(r, int) or r < 0:
            raise ValueError("Positive evidence 'r' must be a non-negative integer.")
        if not isinstance(s, int) or s < 0:
            raise ValueError("Negative evidence 's' must be a non-negative integer.")
            
        denominator = Decimal(r) + Decimal(s) + Decimal(W)
        belief = Decimal(r) / denominator
        disbelief = Decimal(s) / denominator
        uncertainty = Decimal(W) / denominator

        # Create a new instance of BinomialOpinion using the calculated values
        return cls(belief, disbelief, uncertainty, base_rate)

    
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

    def cumulative_fusion(self, other: "BinomialOpinion"):
        """
        Performs cumulative fusion with another BinomialOpinion object.
        
        :param other: Another BinomialOpinion object to fuse with
        :return: A new BinomialOpinion object representing the fused opinion

        Assume a long-term opinion about agent X, is calculated based on previous observations within a time window. 
        And newly observed evidences forms a short-term opinion just on that window.
        The updated BinomialOpinion is now over the entire time period vis the cumulative fusion opinion.
        """
        # Eq: 12.14

        # Check for the edge case where both uncertainties are zero, which would cause division by zero
        if self._uncertainty == 0 and other._uncertainty == 0:
            raise ValueError("Cumulative fusion is undefined when both uncertainties are zero.")
            # TODO: Add Eq: 12.15 from book for this case

        # Calculate the fused belief, disbelief, uncertainty, and base rate
        denominator = self._uncertainty + other._uncertainty - (self._uncertainty * other._uncertainty)
        belief = ((self._belief * other._uncertainty) + (other._belief * self._uncertainty)) / denominator
        disbelief = ((self._disbelief * other._uncertainty) + (other._disbelief * self._uncertainty)) / denominator
        uncertainty = (self._uncertainty * other._uncertainty) / denominator


        # Check for the special case where both As are 1
        if self._uncertainty == 1 and other._uncertainty == 1:
            base_rate = (self._base_rate + other._base_rate) / 2
        else:
            base_rate = ((self._base_rate * other._uncertainty) + (other._base_rate * self._uncertainty) - ((self._base_rate + other._base_rate) * self._uncertainty * other._uncertainty)) / \
                        (self._uncertainty + other._uncertainty - (2 * self._uncertainty * other._uncertainty))
        
        return BinomialOpinion(belief, disbelief, uncertainty, base_rate)
    

    def trust_discounting(self, other: "BinomialOpinion"):
        """
        Performs trust discounting with another opinion object.

        The discounting operator combines A's trust in B, and B's opinion about X. Then to derive A's opinion about X, the discounting operator is used:
        """

        # Eq: 14.6
        # Calculate the discounted belief, disbelief, and uncertainty using Decimal
        belief = Decimal(self.probability()) * other._belief
        disbelief = Decimal(self.probability()) * other._disbelief
        uncertainty = Decimal(1) - belief - disbelief
        base_rate = other._base_rate

        return BinomialOpinion(belief, disbelief, uncertainty, base_rate)

    def average_fusion(self, other: "BinomialOpinion"):  
        """
        Performs average fusion with another opinion object.

        Based on two opinions W_A_X (Opinion of A about X) and W_B_X (Opinion of B about X). The average fusion, i.e., the averaged opinion, of these two opinions is calculated as follows:
        """
       
        if self._uncertainty == 0 and other._uncertainty == 0:
            raise ValueError("Cumulative fusion is undefined when both uncertainties are zero.")
            # TODO: Add Eq: 12.19 from book for this case
       
        if self._uncertainty != 0 or other._uncertainty != 0:
            belief = ((self._belief * other._uncertainty) + (other._belief * self._uncertainty)) / (self._uncertainty + other._uncertainty)
            disbelief = ((self._disbelief * other._uncertainty) + (other._disbelief * self._uncertainty)) / (self._uncertainty + other._uncertainty)
            uncertainty = (2 * self._uncertainty * other._uncertainty) / (self._uncertainty + other._uncertainty)
            base_rate = (self._base_rate + other._base_rate) / 2

        return BinomialOpinion(belief, disbelief, uncertainty, base_rate)

# TODO: Weighted Belief Fusion (Eq: 12.22)