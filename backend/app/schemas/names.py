"""Validation for people's names, shared by employee schemas."""

import unicodedata

from marshmallow import ValidationError as MarshmallowValidationError

# Punctuation that appears in real names: O'Brien, N’Gang’a, Mary-Jane, Jr.
NAME_PUNCTUATION = frozenset(" '’-.")


def validate_person_name(value: str) -> None:
    """Allow letters from any language (plus their combining marks) and the
    punctuation above; reject digits and symbols such as < > = @.

    Names are printed on payslips and exported to spreadsheets, so symbols are
    blocked at the source as a second line of defence against HTML and
    formula injection (output is also escaped where it is rendered).
    """
    if not value or not value.strip():
        raise MarshmallowValidationError("Enter a name.")
    for char in value:
        # Category L* = letters, M* = combining marks used by many scripts.
        if char not in NAME_PUNCTUATION and unicodedata.category(char)[0] not in "LM":
            raise MarshmallowValidationError(
                "Names may contain letters, spaces, apostrophes, hyphens and full stops only.")
    if not any(unicodedata.category(char)[0] == "L" for char in value):
        raise MarshmallowValidationError("Enter a name.")
