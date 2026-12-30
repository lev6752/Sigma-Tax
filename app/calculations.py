"""Transparent deposit estimates; not a bank quote or tax calculation."""

def simple_interest(principal: float, annual_rate_percent: float, term_months: int) -> float:
    if principal <= 0:
        raise ValueError("principal must be positive")
    if annual_rate_percent < 0:
        raise ValueError("annual rate cannot be negative")
    if term_months <= 0:
        raise ValueError("term must be positive")
    return principal * annual_rate_percent / 100 * term_months / 12


def monthly_capitalized_interest(principal: float, annual_rate_percent: float, term_months: int) -> float:
    if principal <= 0:
        raise ValueError("principal must be positive")
    if annual_rate_percent < 0:
        raise ValueError("annual rate cannot be negative")
    if term_months <= 0:
        raise ValueError("term must be positive")
    monthly_rate = annual_rate_percent / 100 / 12
    return principal * ((1 + monthly_rate) ** term_months - 1)
