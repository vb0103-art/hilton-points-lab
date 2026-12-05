import datetime as dt
import unittest
from probe_rooms import week

class WeekTest(unittest.TestCase):
    def test_december(self):
        self.assertEqual(week(dt.date(2026,12,5)),(dt.date(2027,1,11),dt.date(2027,1,17)))
    def test_monday_anchor(self):
        self.assertEqual(week(dt.date(2026,12,4))[0],dt.date(2027,1,4))
    def test_month_end(self):
        self.assertEqual(week(dt.date(2027,1,31))[0],dt.date(2027,3,1))

if __name__ == "__main__":
    unittest.main()
