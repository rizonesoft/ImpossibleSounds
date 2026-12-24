import unittest


class Red(unittest.TestCase):
    def test_that_fails_on_purpose(self):
        self.fail("on purpose, to see that the website is not published; the next commit takes it back")
