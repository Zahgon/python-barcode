"""Module: barcode.codex

:Provided barcodes: Code 39, Code 128, PZN
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Literal

from barcode.base import Barcode
from barcode.charsets import code39
from barcode.charsets import code128
from barcode.errors import BarcodeError
from barcode.errors import IllegalCharacterError
from barcode.errors import NumberOfDigitsError

if TYPE_CHECKING:
    from collections.abc import Collection

    from barcode.writer import BaseWriter

__docformat__ = "restructuredtext en"

# Sizes
MIN_SIZE = 0.2
MIN_QUIET_ZONE = 2.54


def check_code(code: str, name: str, allowed: Collection[str]) -> None:
    pass


class Code39(Barcode):
    """A Code39 barcode implementation"""

    name = "Code 39"

    def __init__(self, code: str, writer=None, add_checksum: bool = True) -> None:
        r"""
        :param code: Code 39 string without \* and without checksum.
        :param writer: A ``barcode.writer`` instance used to render the barcode
            (default: SVGWriter).
        :param add_checksum: Add the checksum to code or not
        """

        self.code = code.upper()
        if add_checksum:
            self.code += self.calculate_checksum()
        self.writer = writer or self.default_writer()
        check_code(self.code, self.name, code39.REF)

    def __str__(self) -> str:
        return self.code

    def get_fullcode(self) -> str:
        """:returns: The full code as it will be encoded."""
        pass

    def calculate_checksum(self) -> str:
        pass

    def build(self) -> list[str]:
        pass

    def render(self, writer_options=None, text=None):
        pass


class PZN7(Code39):
    """Initializes new German number for pharmaceutical products.

    :parameters:
        pzn : String
            Code to render.
        writer : barcode.writer Instance
            The writer to render the barcode (default: SVGWriter).
    """

    name = "Pharmazentralnummer"

    digits = 6

    def __init__(self, pzn, writer=None) -> None:
        pzn = pzn[: self.digits]
        if not pzn.isdigit():
            raise IllegalCharacterError("PZN can only contain numbers.")
        if len(pzn) != self.digits:
            raise NumberOfDigitsError(
                f"PZN must have {self.digits} digits, not {len(pzn)}."
            )
        self.pzn = pzn
        self.pzn = f"{pzn}{self.calculate_checksum()}"
        super().__init__(f"PZN-{self.pzn}", writer, add_checksum=False)

    def get_fullcode(self):
        pass

    def calculate_checksum(self):
        pass


class PZN8(PZN7):
    """Will be fully added in v0.9."""

    digits = 7


class Code128(Barcode):
    """Initializes a new Code128 instance. The checksum is added automatically
    when building the bars.

    :parameters:
        code : String
            Code 128 string without checksum (added automatically).
        writer : barcode.writer Instance
            The writer to render the barcode (default: SVGWriter).
    """

    name = "Code 128"
    _charset: Literal["A", "B", "C"]
    code: str
    writer: BaseWriter
    buffer: str

    def __init__(self, code: str, writer=None) -> None:
        self.code = code
        self.writer = writer or self.default_writer()
        self._charset = "C"
        self._digit_buffer = ""  # Accumulate pairs of digits for charset C
        check_code(self.code, self.name, code128.ALL)

    def __str__(self) -> str:
        return self.code

    @property
    def encoded(self) -> list[int]:
        pass

    def get_fullcode(self) -> str:
        pass

    def _new_charset(self, which: Literal["A", "B", "C"]) -> list[int]:
        pass

    # to be redefined in subclass if required
    def _is_char_fnc1_char(self, char):
        """Whether a character is the FNC1 character.

        May be redefined by subclasses if required. FNC1 char is defined in GS1-128
        specification and it is defined just the same for all encodings therefore this
        sign should be treated in a special way.
        """
        pass

    def _maybe_switch_charset(self, pos: int) -> list[int]:
        pass

    def _convert(self, char: str) -> int:
        """Convert a character to a code number for the current charset.

        NOTE: encoding digits with charset C requires buffering and is not supported
        here. Use _convert_or_buffer instead.
        """
        pass

    def _convert_or_buffer(self, char: str) -> int | None:
        """Convert a character to a code number for the current charset.

        If charset C is active then digits are encoded in pairs. When the first digit
        is encountered, it is buffered and None is returned.
        """
        pass

    def _try_to_optimize(self, encoded: list[int]) -> list[int]:
        pass

    def _calculate_checksum(self, encoded: list[int]) -> int:
        pass

    def _build(self) -> list[int]:
        pass

    def build(self) -> list[str]:
        pass

    def render(self, writer_options=None, text=None):
        pass


class Gs1_128(Code128):  # noqa: N801
    """
    following the norm, a gs1-128 barcode is a subset of code 128 barcode,
    it can be generated by prepending the code with the FNC1 character
    https://en.wikipedia.org/wiki/GS1-128
    https://www.gs1-128.info/
    """

    name = "GS1-128"

    FNC1_CHAR = "\xf1"

    def __init__(self, code, writer=None) -> None:
        code = self.FNC1_CHAR + code
        super().__init__(code, writer)

    def get_fullcode(self):
        pass

    def _is_char_fnc1_char(self, char):
        pass


# For pre 0.8 compatibility
PZN = PZN7
