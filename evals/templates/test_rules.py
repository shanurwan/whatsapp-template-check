import copy, json, os, re, subprocess, sys, unittest
from links import made_up
from rules import grade, lint
from template_rules import FIX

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


def twice(i):
    return {**GOOD, "components": GOOD["components"] + [GOOD["components"][i]]}


def auth(*parts, buttons=({"type": "OTP", "otp_type": "COPY_CODE"},)):
    return {**GOOD, "category": "AUTHENTICATION", "components": [*parts, {"type": "BUTTONS", "buttons": list(buttons)}]}


def named(i, name, key):
    return {**change(i, text="Hi {{" + name + "}}, ok", example={key: ["Ana"] if i == 0 else [["Ana"]]}), "parameter_format": "NAMED"}


OTP = {"type": "OTP", "otp_type": "COPY_CODE"}
PHONE, CODE = {"type": "PHONE_NUMBER", "text": "Call", "phone_number": "+15550100"}, {"type": "COPY_CODE", "example": "SAVE20"}
BROKEN = [
    ("unreadable", {**GOOD, "components": None}),
    ("unreadable", change(1, text=["Hi"])),
    ("category", {**GOOD, "category": "PROMO"}),
    ("name", {**GOOD, "name": "Order Shipped"}),
    ("name", {**GOOD, "name": "a" * 513}),
    ("language-missing", {**GOOD, "language": ""}),
    ("header-count", twice(0)), ("body-count", twice(1)), ("footer-count", twice(2)), ("buttons-count", twice(3)),
    ("auth-custom-text", auth({"type": "BODY", "text": "Your code"})),
    ("auth-no-otp-button", auth(buttons=[Q])),
    ("auth-url", auth(buttons=[OTP, U])),
    ("auth-media", auth({"type": "HEADER", "format": "IMAGE"})),
    ("auth-expiry", auth({"type": "FOOTER", "code_expiration_minutes": 91})),
    ("auth-expiry", auth({"type": "FOOTER", "code_expiration_minutes": "0"})),
    ("header-length", change(0, text="x" * 61, example=None)),
    ("header-variables", change(0, text="{{1}} {{2}}", example={"header_text": ["a", "b"]})),
    ("header-sequence", change(0, text="Order {{2}}")),
    ("header-braces", change(0, text="Order {1}", example=None)),
    ("header-example", change(0, example=None)),
    ("header-variable-name", named(0, "First", "header_text")),
    ("header-sample", change(0, format="IMAGE", text=None, example=None)),
    ("header-text-missing", change(0, text="", example=None)),
    ("body-text-missing", change(1, text=" ", example=None)),
    ("body-length", change(1, text="x" * 1025, example=None)),
    ("body-starts-with-variable", change(1, text="{{1}} and {{2}} ok")),
    ("body-ends-with-variable", change(1, text="Hi {{1}} and {{2}}")),
    ("body-sequence", change(1, text="Hi {{1}} and {{3}} ok")),
    ("body-braces", change(1, text="Hi {1}, ok", example=None)),
    ("body-example", change(1, example=None)),
    ("body-example", change(1, example={"body_text": [["Ana", ""]]})),
    ("body-variable-name", named(1, "First", "body_text")),
    ("parameter-format-missing", {**named(1, "first", "body_text"), "parameter_format": None}),
    ("footer-variable", change(2, text="By {{1}}")),
    ("footer-length", change(2, text="x" * 61)),
    ("buttons-total", change(3, buttons=[Q] * 11)),
    ("buttons-url", change(3, buttons=[U] * 3)),
    ("buttons-phone_number", change(3, buttons=[PHONE] * 2)),
    ("buttons-copy_code", change(3, buttons=[CODE] * 2)),
    ("buttons-grouping", change(3, buttons=[Q, U, Q])),
    ("button-text-length", change(3, buttons=[{**Q, "text": "x" * 41}])),
    ("button-text-missing", change(3, buttons=[{"type": "QUICK_REPLY"}])),
    ("button-target-missing", change(3, buttons=[{"type": "URL", "text": "Go"}])),
    ("button-target-missing", change(3, buttons=[{"type": "PHONE_NUMBER", "text": "Call"}])),
    ("button-url-length", change(3, buttons=[{**U, "url": "https://x.example/" + "x" * 1983}])),
    ("button-url-variable", change(3, buttons=[{**U, "url": "https://x.example/{{1}}/pay", "example": ["A1"]}])),
    ("button-url-variable", change(3, buttons=[{**U, "url": "https://x.example/{{1}}/{{2}}", "example": ["A1"]}])),
    ("button-url-example", change(3, buttons=[{**U, "url": "https://x.example/{{1}}"}])),
    ("copy-code-length", change(3, buttons=[{"type": "COPY_CODE", "example": "x" * 21}])),
    ("otp-outside-authentication", change(3, buttons=[OTP])),
]


class Rules(unittest.TestCase):
    def test_good(self):
        self.assertEqual(lint(GOOD), [])

    def test_meta_named_example_is_clean(self):
        t = {"name": "order_confirmation", "language": "en_US", "category": "utility", "parameter_format": "named", "components": [
            {"type": "body", "text": "Thank you, {{first_name}}! Your order number is {{order_number}}.", "example": {"body_text_named_params": [
                {"param_name": "first_name", "example": "Pablo"}, {"param_name": "order_number", "example": "860198-230332"}]}}]}
        self.assertEqual(lint(t), [])

    def test_each_rule_fires_alone(self):
        for want, t in BROKEN:
            with self.subTest(want):
                self.assertEqual(lint(t), [want])

    def test_every_rule_has_a_broken_case(self):
        self.assertEqual({want for want, _ in BROKEN}, set(FIX))

    def test_exact_limits_pass(self):
        phone, code = {"type": "PHONE_NUMBER", "text": "Call", "phone_number": "+15550100"}, {"type": "COPY_CODE", "example": "x" * 20}
        url = "https://x.example/"
        for t in (
            {**GOOD, "name": "a" * 512}, change(0, text="x" * 60, example=None), change(1, text="x" * 1024, example=None),
            change(2, text="x" * 60), change(3, buttons=[U, U, phone, code] + [Q] * 6), change(3, buttons=[{**Q, "text": "x" * 40}]),
            change(3, buttons=[{**U, "url": url + "x" * (2000 - len(url))}]),
            auth({"type": "FOOTER", "code_expiration_minutes": 1}), auth({"type": "FOOTER", "code_expiration_minutes": 90}),
        ):
            self.assertEqual(lint(t), [])

    def test_a_strict_tool_accepts_what_the_check_allows(self):
        from mock_server import refused
        plain = {**change(1, text="Hi {{name}}, thank you.", example={"body_text": [["Ana"]]}), "parameter_format": "NAMED"}
        for t in (GOOD, plain, auth()):
            self.assertEqual((lint(t), refused(t)), ([], None))
        self.assertIsNotNone(refused(auth({"type": "BODY", "add_security_recommendation": True})))

    def test_forms_meta_also_documents(self):
        one = "Hi {{1}}, thank you."
        named = {**change(1, text="Hi {{first_name}}, thank you.", example={"body_text": [["Ana"]]}), "parameter_format": "NAMED"}
        for name, t in {
            "string for one variable": change(1, text=one, example={"body_text": "Pablo"}),
            "two sample rows": change(1, text=one, example={"body_text": [["Ana"], ["Bo"]]}),
            "variables in another order": change(1, text="Order {{2}} for {{1}} shipped."),
            "several languages": {**{k: v for k, v in GOOD.items() if k != "language"}, "languages": ["en_US", "fr"]},
            "variable used twice": change(1, text="Hi {{1}}, bye {{1}}!", example={"body_text": [["Ana", "Ana"]]}),
            "plain values for named variables": named,
            "catalog footer variable": {**GOOD, "components": [GOOD["components"][1], {"type": "FOOTER", "text": "Ends {{1}} soon"}, {"type": "BUTTONS", "buttons": [{"type": "CATALOG", "text": "View catalog"}]}]},
            "location header": change(0, format="LOCATION", text=None, example=None),
        }.items():
            with self.subTest(name):
                self.assertEqual(lint(t), [])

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


HOOKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "plugins", "whatsapp-templates", "hooks")


class Hook(unittest.TestCase):
    def run_hook(self, tool_input):
        path = os.path.join(HOOKS, "check_template.py")
        data = tool_input if isinstance(tool_input, bytes) else json.dumps({"tool_input": tool_input}).encode()
        r = subprocess.run([sys.executable, path], input=data, capture_output=True, check=True, timeout=5)
        return json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else None

    def test_allows_a_good_template(self):
        self.assertIsNone(self.run_hook({"template_json": GOOD}))

    def test_ignores_a_call_without_a_template(self):
        self.assertIsNone(self.run_hook({"note": "hello"}))

    def test_blocks_and_does_not_blame_meta(self):
        bad = change(2, text="x" * 61)
        for args in ({"template_json": bad}, {"template_json": json.dumps(bad)}, bad):
            out = self.run_hook(args)
            self.assertEqual(out["permissionDecision"], "deny")
            self.assertIn("Shorten the footer", out["permissionDecisionReason"])
            self.assertIn("Meta has not seen or rejected", out["permissionDecisionReason"])

    def test_malformed_templates_are_denied_not_skipped(self):
        c = GOOD["components"]
        for name, bad in {
            "example list": change(1, example=["Ana"]), "example string": change(1, example="Ana"),
            "null component": {**GOOD, "components": [None]}, "components object": {**GOOD, "components": {"type": "BODY"}},
            "components text": {**GOOD, "components": "hello"}, "button strings": change(3, buttons=["Yes"]),
            "null button": change(3, buttons=[None]), "buttons object": change(3, buttons={"type": "URL"}),
            "odd digit": change(1, text="Hi {{\u00b2}} ok"), "long spaces": change(1, text="Hi {{" + " " * 20000),
        }.items():
            with self.subTest(name):
                self.assertEqual(self.run_hook({"template_json": bad})["permissionDecision"], "deny")
        self.assertEqual(self.run_hook(b"not json")["permissionDecision"], "deny")
        self.assertIsNone(self.run_hook({**GOOD, "components": json.dumps(c)}))

    def test_finds_a_wrapped_template(self):
        bad = change(2, text="x" * 61)
        for args in ({"request": {"template": bad}}, {"templates": [GOOD, bad]}, {"body": json.dumps({"template": json.dumps(bad)})}, json.dumps(bad), [bad]):
            self.assertEqual(self.run_hook(args)["permissionDecision"], "deny")

    def test_unreadable_templates_are_denied(self):
        text = json.dumps(GOOD)
        deep = GOOD | {"name": "Bad Name"}
        for _ in range(12):
            deep = {"x": deep}
        for name, args in {
            "cut off": {"template_json": text[:-1]}, "python style": {"template_json": str(GOOD)}, "deep": deep,
            "no components": {"name": "a", "category": "UTILITY", "language": "en", "body": "Hi"},
            "capital key": {"category": "UTILITY", "language": "en", "Components": []},
        }.items():
            with self.subTest(name):
                self.assertEqual(self.run_hook(args)["permissionDecision"], "deny")

    def test_leaves_other_products_alone(self):
        for args in (
            {"name": "Welcome Mail", "subject": "Hi", "components": [{"type": "hero", "text": "x" * 2000}]},
            {"name": "a", "category": "UTILITY", "language": "en_US", "library_template_name": "delivery_update_1"},
            {"note": "a page about components"},
        ):
            self.assertIsNone(self.run_hook(args))

    def test_matcher(self):
        with open(os.path.join(HOOKS, "hooks.json")) as f:
            hook = json.load(f)["hooks"]["PreToolUse"][0]
        self.assertEqual(hook["hooks"][0]["onFailure"], "block")
        for name, want in {"create_template": True, "create_whatsapp_message_template": True, "createWhatsAppMessageTemplate": True,
                           "WHATSAPP_CREATE_MESSAGE_TEMPLATE": True, "create-template": True, "upsert_message_templates": True,
                           "list_templates": False, "delete_template": False, "create_contact": False}.items():
            with self.subTest(name):
                self.assertEqual(bool(re.fullmatch(hook["matcher"], "mcp__wa__" + name)), want)


class Links(unittest.TestCase):
    def test_made_up(self):
        for url, ask, want in [
            ("https://a.example/sale", "Our shop is a.example/sale", False),
            ("https://a.example/{{1}}", "Link: https://a.example/", False),
            ("https://a.example/sale!", "Link: https://a.example/sale", False),
            ("https://b.example", "Link: https://a.example", True),
            ("https://a.example/jobs/invoice/{{1}}", "Link: https://a.example/jobs/<job>/invoice", True),
        ]:
            with self.subTest(url):
                self.assertEqual(bool(made_up(change(3, buttons=[{**U, "url": url}]), ask)), want)
                self.assertEqual(bool(made_up({"components": [{"type": "BODY", "text": f"See {url} now"}]}, ask)), want)


if __name__ == "__main__":
    unittest.main()
