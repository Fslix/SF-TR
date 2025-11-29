#!/usr/bin/env python
"""This module provides functionality to read the CT data in the format provided by GOM GmbH."""

import csv
from collections import namedtuple
from pathlib import Path
from typing import List, Tuple

import numpy as np

from .geometry import DetectorGrid, Geometry, GridAxis, VolumeGrid, VolumePosition
from .projections import ProjectionPath

# Helper class for this module
_FrameView = namedtuple("_FrameView", ("position", "dx", "dy"))


def read_gom(file: str) -> Tuple[Geometry, List[VolumePosition]]:

    # noinspection SpellCheckingInspection
    """Reads data as given in the format provided by the GOM GmbH and stores it in a
    :class:`sftr.Geometry` object

    Args:
        file (:obj:`str`): Name of data set to read.

    Example:
        .. code:: python

                >>> read_gom('schalter')
                (Geometry(...), [VolumePosition(...), VolumePosition(...), ...])


    Returns:
        Tuple[:class:`sftr.Geometry`, List[:class:`VolumePosition]`: An object containing
            information about the CT geometry as well as a list of objects describing positions
            of the measured volume within the geometry.
    """
    # Set path
    csv_file = Path(__file__).parent.parent.resolve() / "data" / (file + ".csv")
    proj_dir = Path(__file__).parent.parent.resolve() / "data" / file

    # Prepare some variables
    source = np.empty(3)
    detector_center = np.empty(3)
    detector_u = np.empty(3)
    detector_v = np.empty(3)
    detector_size = np.empty(2, dtype=int)
    pixel_size = np.empty(2)
    volume_size = np.empty(3, dtype=int)
    voxel_size = np.empty(3)
    simple_mappings = {
        "# xray source position": source,
        "# detector center": detector_center,
        "# detector orientation (u)": detector_u,
        "# detector orientation (v)": detector_v,
        "# detector size (u": detector_size,
        "# pixel size (su": pixel_size,
        "# volume size (x": volume_size,
        "# voxel size (x": voxel_size,
    }

    volume_positions = []
    origin = None
    initial_volume_grid = None
    frames = 0

    # Read data into variables
    reader = csv.reader(csv_file.read_text().splitlines(), delimiter=",")
    for line in reader:
        if line[0] in simple_mappings:
            simple_mappings[line[0]][:] = next(reader)
        if line[0] == "# frames":
            frames = int(next(reader)[0])
        if line[0].startswith("# volume position and orientation"):
            for index, _line in enumerate(reader):
                if origin is None or initial_volume_grid is None:
                    # Compute the initial volume grid

                    def _volume_grid_axis(idx: int) -> GridAxis:
                        half_size = (volume_size[idx] * voxel_size[idx]) / 2
                        return GridAxis.from_range(
                            axis_range=(-half_size, half_size),
                            amount=volume_size[idx],
                        )

                    origin = np.fromiter(_line, float, 3)
                    x_axis = _volume_grid_axis(2)
                    y_axis = _volume_grid_axis(0)
                    z_axis = _volume_grid_axis(1)
                    initial_volume_grid = VolumeGrid(x_axis, y_axis, z_axis)

                # ⚠️ GOM data has y & z axes swapped!
                if float(_line[4]) != 0:
                    raise RuntimeError("Can't handle tilted z axes!")
                current_x_axis = np.array([float(_line[3]), float(_line[5])])
                volume_positions.append(
                    VolumePosition(
                        volume_grid=initial_volume_grid.shift(
                            shift=np.fromiter(_line, float, 3) - origin
                        ),
                        e_x=current_x_axis,
                        projection=ProjectionPath(proj_dir / f"{file}_{index:04}.tif"),
                    )
                )

    # Sanity check:
    if len(volume_positions) != frames:
        raise RuntimeError(
            "The number of volume positions doesn't match the expected number of frames!"
        )

    # Convert read data into our datastructures
    # Detector
    def _detector_grid_axis(idx: int) -> GridAxis:
        half_size = detector_size[idx] * pixel_size[idx]
        return GridAxis.from_range(
            axis_range=(detector_center[idx] - half_size, detector_center[idx] + half_size),
            amount=detector_size[idx],
        )

    u_axis = _detector_grid_axis(0)
    v_axis = _detector_grid_axis(1)

    return (
        Geometry(
            ds0=np.linalg.norm(source - origin),
            d0d=np.linalg.norm(origin - detector_center),
            detector_grid=DetectorGrid(u_axis, v_axis),
        ),
        volume_positions,
    )
