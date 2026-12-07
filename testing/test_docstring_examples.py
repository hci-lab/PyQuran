"""Run the examples in PyQuran's docstrings so the documentation cannot drift
from what the code actually returns."""
import doctest
import unittest

import pyquran
from pyquran.core import pyquran as core
from pyquran.tools import arabic, quran

MODULES = (core, quran, arabic)


def load_tests(loader, tests, ignore):
    for module in MODULES:
        tests.addTests(doctest.DocTestSuite(
            module,
            globs={'q': pyquran},
            optionflags=doctest.NORMALIZE_WHITESPACE,
        ))
    return tests


class TestExamplesExist(unittest.TestCase):
    def test_every_module_has_examples(self):
        finder = doctest.DocTestFinder()
        for module in MODULES:
            with self.subTest(module=module.__name__):
                examples = sum(len(t.examples) for t in finder.find(module))
                self.assertGreater(examples, 0)


if __name__ == '__main__':
    unittest.main()
