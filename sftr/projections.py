#!/usr/bin/env python
"""This module contains a class that provides access to projection data of a single projection."""
from pathlib import Path

import numpy as np
from PIL import Image


# Small hack because we need to subclass from different classes on different OSs
class ProjectionPath(type(Path())):
    """Helper class that provides access to the projection data of a single CT projection.
    It is a thin wrapper around :class:`pathlib.Path`, which essentially provides convenience
    functionality to

    1. read/write the projection image as :class:`numpy.ndarray`
    2. read the data only when necessary, i.e. "JIT"
    """

    def as_array(self) -> np.ndarray:
        """Reads the image and returns it as :class:`numpy.ndarray`."""
        return np.asarray(Image.open(self))

    def write(self, data=np.ndarray, overwrite: bool = False) -> None:
        """Saves the data as image in the file specified by this object3

        Args:
            data (:class:`numpy.ndarray`): The data.
            overwrite (:obj:`bool`, optional): If there already is a file at this location, by
                default a :class:`RuntimeError` is raised. Pass :obj:`True`, if the file should
                be overridden.

        """
        if self.is_file():
            if not overwrite:
                raise RuntimeError(f"There already is a file at {self}.")
            self.unlink()
        # Create parent directory if necessary
        self.parent.resolve().mkdir(parents=True, exist_ok=True)
        Image.fromarray(data).save(self)
