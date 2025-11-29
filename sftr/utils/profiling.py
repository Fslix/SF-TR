#!/usr/bin/env python
"""This module provides helper functionality related to profiling code with the ``line_profiler``
package."""
from typing import TypeVar

_T = TypeVar("_T")

try:
    profile = profile  # pylint: disable=self-assigning-variable
except NameError:

    def profile(arg: _T) -> _T:
        """We provide a fallback for `profile` such that we can keep line_profiles `@profile`
        decorators even when we're not profiling
        """
        return arg
