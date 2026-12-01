"""Checks for the owner-facing input handling in build.py. Run: python -m unittest discover tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build  # noqa: E402


class Hours(unittest.TestCase):
    def spec(self, days, time):
        build.WARN.clear()
        return build.opening_hours([{"days": days, "time": time}])

    def test_common_ways_owners_type_hours(self):
        self.assertEqual(self.spec("Mon – Fri", "7:00 AM – 6:00 PM")[0]["dayOfWeek"], build.DAYS[:5])
        self.assertEqual(self.spec("Mon-Fri", "7am-6pm")[0]["opens"], "07:00")
        self.assertEqual(self.spec("Monday to Friday", "7 AM to 6 PM")[0]["closes"], "18:00")
        self.assertEqual(self.spec("Sat", "8:00 AM – noon")[0], {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "12:00"})
        self.assertEqual(self.spec("Sat & Sun", "9:30 a.m. – 2 p.m.")[0]["dayOfWeek"], ["Saturday", "Sunday"])

    def test_closed_and_unreadable_rows_stay_off_the_google_data(self):
        self.assertEqual(self.spec("Sun", "Closed"), [])
        self.assertEqual(self.spec("Holidays", "By appointment"), [])
        self.assertTrue(build.WARN)


class Text(unittest.TestCase):
    def test_owner_text_is_escaped_but_links_work(self):
        out = str(build.para("Fish & chips <b>x</b> [After a storm](storm-damage.html)"))
        self.assertEqual(out, '<p>Fish &amp; chips &lt;b&gt;x&lt;/b&gt; <a href="storm-damage.html">After a storm</a></p>')

    def test_script_links_are_dropped(self):
        self.assertIn('href="#"', str(build.para("[x](javascript:alert(1))")))

    def test_blank_line_starts_a_paragraph(self):
        self.assertEqual(str(build.para("One.\n\nTwo.")), "<p>One.</p><p>Two.</p>")

    def test_phone_needs_ten_digits(self):
        self.assertEqual(build.digits("(316) 555-0176"), "13165550176")
        with self.assertRaises(SystemExit):
            build.digits("555-0176")


if __name__ == "__main__":
    unittest.main()
