"""Plain-language labels for TLC codes.

The codes come from the TLC Yellow Taxi Trip Records data dictionary
(dated March 18, 2025). Chart labels are short on purpose. The notebooks
explain the same codes in full sentences.
"""

from __future__ import annotations

PAYMENT_LABELS = {
    0: "0 Flex Fare\n灵活计价",
    1: "1 Credit card\n信用卡",
    2: "2 Cash\n现金",
    3: "3 No charge\n不计费",
    4: "4 Dispute\n争议",
    5: "5 Unknown\n未知",
    6: "6 Voided\n作废",
}

VENDOR_LABELS = {
    1: "1 CMT",
    2: "2 Curb",
    6: "6 Myle",
    7: "7 Helix",
}

RATE_LABELS = {
    1: "1 Standard\n普通计价",
    2: "2 JFK\n肯尼迪机场",
    3: "3 Newark\n纽瓦克",
    4: "4 Nassau/Westchester\n拿骚/西彻斯特",
    5: "5 Negotiated\n议价",
    6: "6 Group ride\n合乘",
    99: "99 Unknown\n未知",
}


def _label(mapping: dict[int, str], code: int | None, blank: str = "blank\n空") -> str:
    if code is None:
        return blank
    return mapping.get(int(code), f"{int(code)}\n?")


def payment_label(code: int | None) -> str:
    return _label(PAYMENT_LABELS, code)


def vendor_label(code: int | None) -> str:
    return _label(VENDOR_LABELS, code)


def rate_label(code: int | None) -> str:
    return _label(RATE_LABELS, code)
