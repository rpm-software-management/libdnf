#
# Copyright (C) 2026 Red Hat, Inc.
#
# Licensed under the GNU Lesser General Public License Version 2.1
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, see
# <https://www.gnu.org/licenses/>.
#

from __future__ import absolute_import

import warnings

from . import base
import hawkey


class DeprecationFilterTest(base.TestCase):
    """The deprecation shims must not edit the process's warning filters.

    warnings.simplefilter() changes global state that outlives the call, so a
    library calling it decides for the whole application, and for every other
    library in it, whether DeprecationWarning is displayed.
    """

    def assertFiltersUnchanged(self, call):
        # catch_warnings() restores the filters when the block ends, so the
        # assertion has to happen inside it, before the restore hides any
        # change the call made.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            expected = list(warnings.filters)
            call()
            self.assertEqual(list(warnings.filters), expected)

    def test_repo_does_not_touch_filters(self):
        self.assertFiltersUnchanged(lambda: hawkey.Repo("test"))

    def test_nevra_possibilities_does_not_touch_filters(self):
        def call():
            # It is a generator, so nothing runs until it is consumed.
            list(hawkey.Subject("bash-1.0-1.x86_64").nevra_possibilities())

        self.assertFiltersUnchanged(call)

    def test_deprecation_warnings_are_still_raised(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", DeprecationWarning)
            hawkey.Repo("test")
            list(hawkey.Subject("bash-1.0-1.x86_64").nevra_possibilities())
        categories = [w.category for w in caught]
        self.assertEqual(categories,
                         [DeprecationWarning, DeprecationWarning])
