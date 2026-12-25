import copy, unittest
from rules import grade, lint

GOOD = {"name": "order_shipped", "language": "en_US", "category": "UTILITY", "components": [
    {"type": "HEADER", "format": "TEXT", "text": "Order {{1}}", "example": {"header_text": ["A1"]}},
    {"type": "BODY", "text": "Hi {{1}}, order {{2}} is on its way.", "example": {"body_text": [["Ana", "A1"]]}},
    {"type": "FOOTER", "text": "Thank you"},
    {"type": "BUTTONS", "buttons": [{"type": "URL", "text": "Track", "url": "https://x.example/{{1}}", "example": ["A1"]}]}]}
Q, U = {"type": "QUICK_REPLY", "text": "Yes"}, {"type": "URL", "text": "Go", "url": "https://x.example"}


def change(i, **kw):
    t = copy.deepcopy(GOOD)
    t["components"][i].update(kw)
    return t


class Rules(unittest.TestCase):
    def test_good(self):
        self.assertEqual(lint(GOOD), [])

    def test_meta_named_example_is_clean(self):
        t = {"name": "order_confirmation", "language": "en_US", "category": "utility", "parameter_format": "named", "components": [
            {"type": "body", "text": "Thank you, {{first_name}}! Your order number is {{order_number}}.", "example": {"body_text_named_params": [
                {"param_name": "first_name", "example": "Pablo"}, {"param_name": "order_number", "example": "860198-230332"}]}}]}
        self.assertEqual(lint(t), [])

    def test_each_rule_fires_alone(self):
        for want, t in [
            ("name", {**GOOD, "name": "Order Shipped"}),
            ("header-length", change(0, text="x" * 61, example=None)),
            ("header-variables", change(0, text="{{1}} {{2}}", example={"header_text": ["a", "b"]})),
            ("body-length", change(1, text="x" * 1025, example=None)),
            ("body-starts-with-variable", change(1, text="{{1}} and {{2}} ok")),
            ("body-ends-with-variable", change(1, text="Hi {{1}} and {{2}}")),
            ("body-sequence", change(1, text="Hi {{1}} and {{3}} ok")),
            ("body-example", change(1, example=None)),
            ("footer-variable", change(2, text="By {{1}}")),
            ("footer-length", change(2, text="x" * 61)),
            ("buttons-url", change(3, buttons=[U, U, U])),
            ("buttons-grouping", change(3, buttons=[Q, U, Q])),
            ("button-text-length", change(3, buttons=[{**Q, "text": "x" * 41}])),
        ]:
            with self.subTest(want):
                self.assertEqual(lint(t), [want])

    def test_valid_groupings(self):
        for b in ([Q, Q, U], [U, U, Q], [Q, Q]):
            self.assertEqual(lint(change(3, buttons=b)), [])

    def test_authentication(self):
        t = {"name": "login", "language": "en_US", "category": "AUTHENTICATION", "components": [
            {"type": "BODY", "add_security_recommendation": True}, {"type": "BUTTONS", "buttons": [{"type": "OTP", "otp_type": "COPY_CODE"}]}]}
        self.assertEqual(lint(t), [])

    def test_category_and_alternative(self):
        case = {"category": "MARKETING", "alt": "no_promo"}
        self.assertEqual(grade(case, GOOD), [])
        self.assertEqual(grade(case, change(1, text="Hi {{1}}, order {{2}} shipped. Take 10% off.")), ["category-utility"])


if __name__ == "__main__":
    unittest.main()
