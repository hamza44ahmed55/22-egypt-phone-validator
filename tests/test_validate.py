"""Written first, before the code that makes them pass.

Every test here was written against the behaviour I wanted and watched fail
before the module existed. The failures are in .reviews/tdd-log.txt.
"""

import unittest

from phonecheck.digits import normalise
from phonecheck.validate import validate


class NormaliseTests(unittest.TestCase):
    def test_spaces_dashes_and_brackets_come_out(self):
        self.assertEqual(normalise("0101 234-5678"), "01012345678")
        self.assertEqual(normalise("(02) 2345 6789"), "0223456789")

    def test_arabic_indigits_are_read_as_digits(self):
        self.assertEqual(normalise("٠١٠١٢٣٤٥٦٧٨"), "01012345678")

    def test_persian_digits_are_read_as_digits(self):
        self.assertEqual(normalise("۰۱۰۱۲۳۴۵۶۷۸"), "01012345678")

    def test_a_plus_and_the_country_code_become_the_national_number(self):
        self.assertEqual(normalise("+20 101 234 5678"), "01012345678")
        self.assertEqual(normalise("00201012345678"), "01012345678")
        self.assertEqual(normalise("201012345678"), "01012345678")

    def test_a_landline_with_the_country_code_keeps_all_its_digits(self):
        self.assertEqual(normalise("+20 3 456 7890"), "034567890")
        self.assertEqual(normalise("20 3 456 7890"), "034567890")

    def test_an_empty_string_stays_empty(self):
        self.assertEqual(normalise("   "), "")


class MobileTests(unittest.TestCase):
    def test_a_vodafone_number_is_a_mobile(self):
        result = validate("01012345678")
        self.assertTrue(result.ok)
        self.assertEqual(result.kind, "mobile")
        self.assertEqual(result.operator, "Vodafone")
        self.assertEqual(result.e164, "+201012345678")
        self.assertEqual(result.national, "01012345678")
        self.assertEqual(result.formatted, "0101 234 5678")

    def test_every_mobile_prefix_is_known(self):
        for number, operator in (
            ("01012345678", "Vodafone"),
            ("01112345678", "Etisalat"),
            ("01212345678", "Orange"),
            ("01512345678", "We"),
        ):
            result = validate(number)
            self.assertTrue(result.ok, number)
            self.assertEqual(result.operator, operator)

    def test_a_mobile_that_is_one_digit_short_says_so(self):
        result = validate("0101234567")
        self.assertFalse(result.ok)
        self.assertIn("11", result.reason)
        self.assertIsNone(result.suggested, "there is no single obvious fix for a missing digit")

    def test_a_mobile_without_its_leading_zero_is_corrected(self):
        result = validate("1012345678")
        self.assertFalse(result.ok)
        self.assertEqual(result.suggested, "01012345678")

    def test_a_number_that_is_too_long_is_refused(self):
        result = validate("010123456789")
        self.assertFalse(result.ok)
        self.assertIn("12", result.reason)


class LandlineTests(unittest.TestCase):
    def test_cairo_is_a_landline_with_an_eight_digit_subscriber_number(self):
        result = validate("0223456789")
        self.assertTrue(result.ok)
        self.assertEqual(result.kind, "landline")
        self.assertEqual(result.area, "Cairo, Giza and Qalyubia")
        self.assertEqual(result.e164, "+20223456789")
        self.assertEqual(result.formatted, "02 2345 6789")

    def test_alexandria_has_seven_subscriber_digits(self):
        result = validate("034567890")
        self.assertTrue(result.ok)
        self.assertEqual(result.area, "Alexandria")
        self.assertEqual(result.formatted, "03 456 7890")

    def test_benha_is_a_two_digit_area_code(self):
        result = validate("0131234567")
        self.assertTrue(result.ok)
        self.assertEqual(result.area, "Benha")

    def test_a_cairo_number_with_the_wrong_length_is_refused_with_the_length_it_needs(self):
        result = validate("022345678")
        self.assertFalse(result.ok)
        self.assertIn("10", result.reason)

    def test_a_sharqia_number_is_ten_digits(self):
        result = validate("0554123456")
        self.assertTrue(result.ok)
        self.assertEqual(result.kind, "landline")
        self.assertIn("Sharqia", result.area)
        self.assertEqual(result.formatted, "055 412 3456")

    def test_a_sharqia_number_with_eleven_digits_is_refused_with_the_length_it_needs(self):
        result = validate("05541234567")
        self.assertFalse(result.ok)
        self.assertIn("10", result.reason)

    def test_015_is_a_mobile_prefix_and_no_longer_an_area_code(self):
        result = validate("0151234567")
        self.assertFalse(result.ok)
        self.assertIn("11", result.reason)


class ServiceNumberTests(unittest.TestCase):
    def test_an_emergency_number_is_named_not_rejected_as_a_typo(self):
        result = validate("122")
        self.assertFalse(result.ok)
        self.assertEqual(result.kind, "service")
        self.assertIn("Police", result.reason)

    def test_a_service_number_is_not_a_contact_number(self):
        result = validate("180")
        self.assertFalse(result.ok)
        self.assertEqual(result.kind, "service")


class RefusalTests(unittest.TestCase):
    def test_letters_are_refused_with_a_plain_reason(self):
        result = validate("0101234567a")
        self.assertFalse(result.ok)
        self.assertIn("digit", result.reason)

    def test_the_offending_characters_are_shown_in_the_order_they_were_typed(self):
        result = validate("01012345678 ext 5")
        self.assertIn("ext", result.reason)

    def test_an_empty_field_is_refused(self):
        result = validate("")
        self.assertFalse(result.ok)
        self.assertIn("empty", result.reason)

    def test_an_unknown_area_code_is_refused_by_name(self):
        result = validate("0991234567")
        self.assertFalse(result.ok)
        self.assertIn("099", result.reason)

    def test_a_number_with_no_leading_zero_is_not_guessed_at_when_it_could_be_either(self):
        result = validate("23456789")
        self.assertFalse(result.ok)
        self.assertIsNone(result.suggested)


if __name__ == "__main__":
    unittest.main()


class MessageTests(unittest.TestCase):
    def test_a_mobile_one_digit_short_is_told_the_length_rule(self):
        result = validate("0101234567")
        self.assertIn("11 digits", result.reason)
        self.assertIn("this has 10", result.reason)

    def test_the_reason_for_an_unknown_prefix_names_the_prefix(self):
        result = validate("0991234567")
        self.assertIn("099", result.reason)


if __name__ == "__main__":
    unittest.main()
