#!/usr/bin/env python
"""This module provides helper functions related to vector manipulations."""
from typing import List, Tuple, Union

import numpy as np

EMPTY_ARRAY: np.ndarray = np.array(())
"""Constant numpy array with no entries."""


def normalize(array: np.ndarray, order: Union[str, int] = None) -> np.ndarray:
    """Returns the normalized array.

    Example:
        .. code:: python

                >>> normalize(np.array((2, 2)))
                array([0.70710678, 0.70710678])
                >>> normalize(np.array((2, 2)), order=1)
                array([0.5, 0.5])

    Args:
        array (:class:`numpy.ndarray`): The vector to normalize.
        order (:obj:`str` | :obj:`int`, optional): Order of the norm. Will be passed to
            :meth:`numpy.linalg.norm`. Defaults to :obj:`None`, which gives the 2-norm for vectors
            and the Frobenius norm for matrices.
    """
    return array / np.linalg.norm(array, ord=order)


def angle_between(
    vector_1: Union[np.ndarray, List[float], Tuple[float, ...]],
    vector_2: Union[np.ndarray, List[float], Tuple[float, ...]],
    radiant: bool = True,
) -> float:
    """Returns the angle between vectors 2-dimensional vectors``v1`` and ``v2``.
    Based on `StackOverflow <https://stackoverflow.com/a/13849249/10606962>`_.

    Example:
        .. code:: python

                >>> angle_between((1, 0),(0, 1))
                1.5707963267948966
                >>> angle_between((1, 0),(0, 1),radiant=False)
                90.0
                >>> angle_between((1, 0),(0, -1),radiant=False)
                -90.0

    Args:
        vector_1 (:class:`numpy.ndarray` | List/Tuple[:obj:`int`]): First vector.
        vector_2 (:class:`numpy.ndarray` | List/Tuple[:obj:`int`]): Second vector.
        radiant (:obj:`bool`, optional): If :obj:`True`, returns the angle in radiants. If
            :obj:`False` returns the angle in degrees. Defaults to :obj:`True`.

    Returns:
        The angle as value in :math:`[-π, π]` or :math:`[-180, 180]` depending on ``radiant``.
    """
    for array in (vector_1, vector_2):
        if (isinstance(array, np.ndarray) and array.ndim > 1) or len(array) != 2:
            raise ValueError("This function can only handle 2D vectors!")

    nv1 = normalize(vector_1)
    nv2 = normalize(vector_2)
    dot = np.clip(np.dot(nv1, nv2), -1, 1)  # we use clip to avoid rounding issues
    det = np.linalg.det(np.row_stack((nv1, nv2)))
    rad = np.arctan2(det, dot)

    if radiant:
        return rad
    return rad * 180 / np.pi
