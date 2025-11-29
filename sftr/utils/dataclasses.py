#!/usr/bin/env python
"""This module provides helper functions related to dataclasses."""


def set_immutable_attribute(obj: object, attr: str, value: object) -> None:
    """Helper to set attributes of immutable dataclass. Useful if you want the class to be frozen
    but need to set some values on init.
    """
    object.__setattr__(obj, attr, value)
