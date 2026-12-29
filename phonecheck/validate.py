"""What a number is, what is wrong with it, and what it should say instead.

A form that answers "invalid number" leaves the person with nothing to do. This
answers with the reason and, when there is exactly one way to read what was
typed, the corrected number. When there is more than one way it says nothing and
lets the person fix it, because a guessed correction sends an SMS to a stranger.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import plan
from .digits import normalise


@dataclass(frozen=True)
class Result:
    ok: bool
    kind: str  # mobile, landline, service or invalid
    national: str = ""
    e164: str = ""
    formatted: str = ""
    operator: str | None = None
    area: str | None = None
    reason: str = ""
    suggested: str | None = None


def validate(text: str) -> Result:
    national = normalise(text)
    if not national:
        return Result(False, "invalid", reason="the field is empty")
    if not national.isdigit():
        offending = "".join(dict.fromkeys(character for character in national if not character.isdigit()))
        return Result(False, "invalid", reason=f"contains something that is not a digit: {offending!r}")

    service = plan.SERVICE_NUMBERS.get(national)
    if service is not None:
        return Result(
            False,
            "service",
            national=national,
            reason=f"{national} is the {service} number, not a number that can receive a message",
        )

    mobile = _as_mobile(national)
    if mobile is not None:
        return mobile

    landline = _as_landline(national)
    if landline is not None:
        return landline

    return _explain(national)


def _as_mobile(national: str):
    if len(national) != plan.MOBILE_LENGTH or not national.startswith("0"):
        return None
    operator = plan.mobile_operator(national[1:3])
    if operator is None:
        return None
    return Result(
        True,
        "mobile",
        national=national,
        e164=f"+{plan.COUNTRY_CODE}{national[1:]}",
        formatted=f"{national[:4]} {national[4:7]} {national[7:]}",
        operator=operator,
    )


def _as_landline(national: str):
    if not national.startswith("0"):
        return None
    for code in plan.area_codes_longest_first():
        name, digits = plan.area_for(code)
        if not national[1:].startswith(code):
            continue
        expected = 1 + len(code) + digits
        if len(national) != expected:
            return Result(
                False,
                "invalid",
                national=national,
                reason=(
                    f"0{code} is {name}, which has {digits} digits after the area code, "
                    f"so {expected} in all; this has {len(national)}"
                ),
            )
        subscriber = national[1 + len(code):]
        return Result(
            True,
            "landline",
            national=national,
            e164=f"+{plan.COUNTRY_CODE}{national[1:]}",
            formatted=f"0{code} {subscriber[:-4]} {subscriber[-4:]}",
            area=name,
        )
    return None


def _explain(national: str) -> Result:
    """Say what is wrong, and suggest a fix only when it is the only reading."""
    if not national.startswith("0"):
        if len(national) == plan.MOBILE_LENGTH - 1 and plan.mobile_operator(national[:2]):
            return Result(
                False,
                "invalid",
                national=national,
                reason="a mobile number starts with 0 and has 11 digits; this looks like one without the 0",
                suggested="0" + national,
            )
        return Result(
            False,
            "invalid",
            national=national,
            reason="a number in Egypt starts with 0: 0 then the area code, or 0 then a mobile prefix",
        )
    if national.startswith("01") and plan.mobile_operator(national[1:3]) and len(national) != plan.MOBILE_LENGTH:
        return Result(
            False,
            "invalid",
            national=national,
            reason=(
                f"a mobile number has {plan.MOBILE_LENGTH} digits: 0, the operator prefix, then eight digits; "
                f"this has {len(national)}"
            ),
        )
    if len(national) == plan.MOBILE_LENGTH and national.startswith("01"):
        return Result(
            False,
            "invalid",
            national=national,
            reason=(
                f"starts with {national[:3]}, which is not a mobile prefix; mobiles start "
                + ", ".join("0" + prefix for prefix in plan.MOBILE_PREFIXES)
            ),
        )
    return Result(
        False,
        "invalid",
        national=national,
        reason=(
            f"{len(national)} digits: no mobile prefix and no area code this tool knows matches "
            f"{national[:3]}, and a mobile has 11 digits"
        ),
    )
