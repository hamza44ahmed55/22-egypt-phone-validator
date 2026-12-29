"""Validate and format Egyptian phone numbers, with the reason when they are wrong."""

from .digits import normalise
from .plan import SOURCE, describe
from .validate import Result, validate

__all__ = ["Result", "SOURCE", "describe", "normalise", "validate"]
