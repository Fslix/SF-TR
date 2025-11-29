#!/usr/bin/env python
"""This module contains class that describe the geometry of the CT setup."""
import itertools
import math
from dataclasses import dataclass, field
from typing import ClassVar, Iterable, Iterator, List, NamedTuple, Optional, Tuple, Union, overload

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from sftr.utils.dataclasses import set_immutable_attribute

from .projections import ProjectionPath
from .utils.profiling import profile
from .utils.vectors import EMPTY_ARRAY


@dataclass(order=False, frozen=True)
class GridAxis(Iterable):
    # noinspection PyUnresolvedReferences
    """Helper class that gathers info about one axis of a uniform rectangular grid. This is
    basically equivalent to ``numpy.linspace(offset, offset+amount*size, size)`` except that it
    computes grid points only on demand.

    Objects of this type are iterable. Iterating over a :class:`GradAxis` is equivalent to
    iterating over the positions of all grid nodes.

    Example:
        .. code:: python

                >>> grid = GridAxis(0, 0.5, 4)
                >>> for node in grid:
                ...    print(node)
                ...
                0.0
                0.5
                1.0
                1.5


    Args:
        offset (:obj:`float`): Position of the first grid point.
        size (:obj:`float`): Distance between two nodes.
        amount (:obj:`int`): Number of grid nodes.

    Attributes:
        offset (:obj:`float`): Position of the first grid point.
        size (:obj:`float`): Distance between two nodes.
        amount (:obj:`int`): Number of grid nodes.
        centers (:class:`np.ndarray`): Positions of the centers of the grid nodes. Array of length
            ``amount``.
        borders (:class:`np.ndarray`): Positions of the borders of the grid nodes. Array of length
            ``amount + 1``.

    """

    offset: float
    size: float
    amount: int
    centers: np.ndarray = field(init=False, repr=False)
    borders: np.ndarray = field(init=False, repr=False)
    _half_size_minus_offset: float = field(init=False, repr=False)
    _half_size_plus_offset: float = field(init=False, repr=False)
    _indices: Optional[np.ndarray] = field(init=False, repr=False, default=None)

    def __post_init__(self):
        # This just pre-computes the position of the last node and self.size / 2
        # __post_init__ is part of the magic of dataclasses
        # self._half_size = self._half_size doesn't work because of frozen=True
        set_immutable_attribute(self, "_half_size_minus_offset", self.size / 2 - self.offset)
        set_immutable_attribute(self, "_half_size_plus_offset", self.size / 2 + self.offset)
        set_immutable_attribute(
            self,
            "centers",
            np.linspace(self.offset, self.offset + (self.amount - 1) * self.size, self.amount),
        )
        set_immutable_attribute(
            self,
            "borders",
            np.linspace(
                self.offset - self.size / 2,
                self.offset + self.size * (self.amount - 1 / 2),
                self.amount + 1,
            ),
        )

    def __iter__(self) -> Iterator[float]:
        return (entry for entry in self.centers)

    @classmethod
    def from_range(cls, axis_range: Tuple[float, float], amount: int) -> "GridAxis":
        """Convenience constructor for a class:`GridAxis`.

        Args:
            axis_range (Tuple[:obj:`float`, :obj:`float`]): The range that the axis should have,
                i.e. the output of :attr:`range`.
            amount (:obj:`int`): The amount of nodes in the axis.

        Returns:
            class:`GridAxis`:

        """
        size = (axis_range[1] - axis_range[0]) / amount
        return cls(offset=axis_range[0] + size / 2, size=size, amount=amount)

    @property
    def range(self) -> Tuple[float, float]:
        """Gives the interval that the nodes of this grid cover, i.e.
        ``[self.offset - self.size/2, last_node_position + self.size/2]``

        Example:
            .. code:: python

                    >>> GridAxis(1, 0.5, 4).range
                    (0.75, 2.75)
        """
        return self.borders[0], self.borders[-1]

    @profile
    def overlapping_nodes(self, lower: float, upper: float) -> Tuple[np.ndarray, np.ndarray]:
        """Computes all grid nodes ``s`` such that ``[s - self.size/2, s + self.size/2]`` overlaps
        the interval ``[lower, upper]``.

        Example:
            .. code:: python

                    >>> grid = GridAxis(1, 0.5, 4)
                    >>> grid.overlapping_nodes(-1, 0)
                    (array([], dtype=float64), array([], dtype=float64))
                    >>> grid.overlapping_nodes(-1, 0.8)
                    (array([0]), array([1]))
                    >>> grid.overlapping_nodes(1, 1.75)
                    (array([0, 1]), array([1. , 1.5]))
                    >>> grid.overlapping_nodes(2, 8)
                    (array([2, 3]), array([2. , 2.5]))

        Returns:
            Tuple[:class:`numpy.ndarray`, :class:`numpy.ndarray`]: Arrays of all corresponding
                indices and nodes. Both may be empty.
        """
        if lower > upper:
            raise ValueError("`lower` must be smaller than `upper`!")

        # In case the interval overlaps only the last node
        if lower > self.borders[-2]:
            if lower > self.borders[-1]:
                return EMPTY_ARRAY, EMPTY_ARRAY
            return (
                np.array(
                    (self.amount - 1),
                ),
                self.centers[-1:],
            )

        # In case the interval overlaps only the first node
        if upper < self.borders[1]:
            if upper < self.borders[0]:
                return EMPTY_ARRAY, EMPTY_ARRAY
            return np.array((0,)), self.centers[:1]

        lower_index = math.floor((lower + self._half_size_minus_offset) / self.size)
        upper_index = math.ceil((upper - self._half_size_plus_offset) / self.size)

        if (lower_index > self.amount - 1) or upper_index < 0:
            return EMPTY_ARRAY, EMPTY_ARRAY

        if self._indices is None:
            set_immutable_attribute(self, "_indices", np.arange(0, self.amount))

        # Clip the indices to allowed ranges. Doing that manually is actually faster
        # than min(max(lower_index, 0), self.amount -1)
        if lower_index < 0:
            lower_index = 0
        elif lower_index > self.amount - 1:
            lower_index = self.amount - 1
        if upper_index < 0:
            upper_index = 0
        elif upper_index > self.amount - 1:
            upper_index = self.amount - 1

        indices = self._indices[lower_index : upper_index + 1]
        return indices, self.centers[indices]


class DetectorGrid(NamedTuple):
    # noinspection PyUnresolvedReferences
    """Helper class for handling the two axis of the detector.

    Example:
        .. code:: python

                >>> s_axis = GridAxis(0, 0.5, 4)
                >>> t_axis = GridAxis(1, 3/4, 7)
                >>> detector_grid = DetectorGrid(s_axis, t_axis)

    Args:
        s (:class:`GridAxis`): The horizontal axis of the detector.
        t (:class:`GridAxis`): The vertical axis of the detector.

    Attributes:
        s (:class:`GridAxis`): The horizontal axis of the detector.
        t (:class:`GridAxis`): The vertical axis of the detector.
    """

    s: GridAxis
    t: GridAxis

    @property
    def shape(self) -> Tuple[int, int]:
        """The shape of the detector grid, i.e. the number of pixels in of :attr:`s` and
        :attr:`t` in that order."""
        return self.s.amount, self.t.amount


class VolumeGrid(NamedTuple):
    # noinspection PyUnresolvedReferences
    """Helper class for handling the three axis of the volume.

    Example:
        .. code:: python

                >>> x_axis = GridAxis(0, 0.5, 4)
                >>> y_axis = GridAxis(1, 3/4, 7)
                >>> z_axis = GridAxis(-5, 1, 42)
                >>> volume_grid = VolumeGrid(x_axis, y_axis, z_axis)

    Args:
        x (:class:`GridAxis`): The x axis of the detector.
        y (:class:`GridAxis`): The y axis of the detector.
        z (:class:`GridAxis`): The z axis of the detector.

    Attributes:
        x (:class:`GridAxis`): The x axis of the detector.
        y (:class:`GridAxis`): The y axis of the detector.
        z (:class:`GridAxis`): The z axis of the detector.
    """

    x: GridAxis
    y: GridAxis
    z: GridAxis

    @classmethod
    def from_ranges(
        cls,
        ranges: Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]],
        amounts=Tuple[int, int, int],
    ):
        """Convenience constructor for a :class:`VolumeGrid`. The arguments will be passed to
        :meth:`GridAxis.from_range` to construct the axes.

        Args:
            ranges (Tuple[Tuple[:obj:`float`, :obj:`float`], ...]): Ranges for the x, y and z axis
            amounts (Tuple[:obj:`int`, :obj:`int`, :obj:`int`]): Amount of voxels along the x, y
                and z axis.

        Returns:
            :class:`VolumeGrid`.

        """
        return cls(
            *(GridAxis.from_range(axis_range=ranges[idx], amount=amounts[idx]) for idx in range(3))
        )

    @property
    def shape(self) -> Tuple[int, int, int]:
        """The shape of the volume grid, i.e. the number of pixels in of :attr:`x`, :attr:`y` and
        :attr:`z` in that order."""
        return self.x.amount, self.y.amount, self.z.amount

    def shift(self, shift: np.ndarray) -> "VolumeGrid":
        """Returns a new :class:`VolumeGrid` instance who's axis are shifted by ``shift``.


        Example:
            .. code:: python

                    >>> import numpy
                    >>> x_axis = GridAxis(0, 0.5, 4)
                    >>> y_axis = GridAxis(0, 0.5, 4)
                    >>> z_axis = GridAxis(0, 0.5, 4)
                    >>> volume_grid = VolumeGrid(x_axis, y_axis, z_axis)
                    >>> print(volume_grid.shift(numpy.array([1,2,3])))
                    VolumeGrid(x=GridAxis(offset=1, size=0.5, amount=4), y=GridAxis(offset=2, \
                    size=0.5, amount=4), z=GridAxis(offset=3, size=0.5, amount=4))

        """
        return VolumeGrid(
            *(
                GridAxis(axis.offset + shift[i], axis.size, axis.amount)
                for i, axis in enumerate(self)
            )
        )


@dataclass(order=False, frozen=True)
class Column:
    # noinspection PyUnresolvedReferences
    """Helper class that stores the coordinates of each point with fixed x and y value.

    Objects of this type are iterable. Iterating over a :class:`Column` is equivalent to
    iterating over of all voxels in the column. It's also equivalent to iterating over the return
    value of :meth:`all_voxels` with the difference that the voxels can be computed one at a time
    instead of all at once.

    Example:
        .. code:: python

                >>> z = GridAxis(0, 1, 5)
                >>> column = Column(np.array([1,1,0]),np.array([0,1,0]),z)
                >>> for voxel in column:
                ...     print(voxel)
                ...
                Voxel(center=array([1, 1, 0]), size=1, e_x=array([0, 1, 0]))
                Voxel(center=array([1, 1, 1]), size=1, e_x=array([0, 1, 0]))
                Voxel(center=array([1, 1, 2]), size=1, e_x=array([0, 1, 0]))
                Voxel(center=array([1, 1, 3]), size=1, e_x=array([0, 1, 0]))
                Voxel(center=array([1, 1, 4]), size=1, e_x=array([0, 1, 0]))

    Args:
        center (:class:`numpy.ndarray`): Fixed center point for all voxelas in this column, of the
            form :math:`(x, y, 0)`, i.e. all voxels of this column share the x and y coordinates.
        cornerns (4-Tuple of :class:`numpy.ndarray`): The corners of this column as tuples of x and
            y coordinate.
        z_axis (:class:`GridAxis`): The z_axis of the VolumeGrid of the VolumePosition object.

    Attributes:
        center (:class:`numpy.ndarray`): Fixed center point for all voxelas in this column, of the
            form :math:`(x, y, 0)`, i.e. all voxils of this column share the x and y coordinates.
        cornerns (4-Tuple of :class:`numpy.ndarray`): The corners of this column as tuples of x and
            y coordinate.
        z_axis (:class:`GridAxis`): The z_axis of the VolumeGrid of the VolumePosition object.
    """
    center: np.ndarray
    corners: Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]
    z_axis: GridAxis
    _horizontal_trapezoid_points: Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] = field(
        init=False, default=None, repr=False
    )
    _vertical_trapezoid_points: Tuple[float, float] = field(init=False, default=None, repr=False)

    @property
    def nearest_furthest_corner(self) -> Tuple[float, float]:
        """Gives the x coordinates of the two points of :attr:`corners` that have the smallest &
        largest x coordinate."""
        if self._vertical_trapezoid_points:
            return self._vertical_trapezoid_points

        # pick smallest & largest values
        set_immutable_attribute(
            self,
            "_vertical_trapezoid_points",
            (min(c[0] for c in self.corners), max(c[0] for c in self.corners)),
        )

        return self._vertical_trapezoid_points


@dataclass(order=False, frozen=True, init=False)
class VolumePosition(Iterable):
    # noinspection PyUnresolvedReferences
    """This class represents a position of the volume w.r.t. the global coordinate system.

    Note:
        :attr:`e_x` uniquely determines the rotation of the volume, since the z axis of the volume
        is always assumed to match the global z axis.

    Objects of this type are iterable. Iterating over a :class:`VolumePosition` is equivalent to
    iterating over the return value of :meth:`all_columns` with the difference that the columns
    can be computed one at a time instead of all at once.

    Args:
        e_x (:class:`numpy.ndarray`): The direction of the x axis. Must be an array of the form
            :math:`[x, y]` or :math:`[x,y,0]`.
        volume_grid (:class:`VolumeGrid`): An object describing the positions of the grids nodes
            within the local coordinate system.
        projection (:class:`ProjectionPath`, optional): Data of the projection associated with
            this volume position.

    Attributes:
        e_x (:class:`numpy.ndarray`): The direction of the x axis as array of length 3.
        e_y (:class:`numpy.ndarray`): The direction of the y axis computed from :attr:`e_x` and
            :attr:`Geometry.Z`.
        volume_grid (:class:`VolumeGrid`): An object describing the positions of the grids nodes
            within the local coordinate system.
        projection (:class:`ProjectionPath`): Optional. Data of the projection associated with
            this volume position.
    """
    e_x: np.ndarray
    volume_grid: VolumeGrid
    projection: ProjectionPath = None
    e_y: np.ndarray = field(init=False, repr=False)

    # Instead of letting dataclass write the __init__, we do it manually here so that we can
    # validate the input for e_x
    def __init__(
        self, e_x: np.ndarray, volume_grid: VolumeGrid, projection: ProjectionPath = None
    ) -> None:
        # self.volume_grid = self.volume_grid doesn't work because of frozen=True
        set_immutable_attribute(self, "volume_grid", volume_grid)
        set_immutable_attribute(self, "projection", projection)

        if e_x.size == 2:
            set_immutable_attribute(self, "e_x", e_x)
        else:
            raise ValueError("`e_x` must either be a vector of length 2!")

        set_immutable_attribute(self, "e_y", np.cross(Geometry.Z, self.e_x)[:2])

    def rotate(self, coordinates: np.ndarray) -> np.ndarray:
        """Transforms points from the global coordinate system into a point of the coordinate
        system determined by :attr:`e_x`, :attr:`e_y` and :attr:`e_z`.

        Args:
            coordinates (:class:`numpy.ndarray`): The coordinates to rotate. Expected to be of
                the shape ``coordinates.shape == (n, 3)``

        Returns:
            :class:`numpy.ndarray`: The rotated coordinates in the same shape as the input.
        """
        return np.matmul(
            coordinates,
            np.array(
                [np.concatenate((self.e_x, (0,))), np.concatenate((self.e_y, (0,))), Geometry.Z]
            ),
        )

    def transform(self, coordinates: np.ndarray) -> np.ndarray:
        """Transforms the input into this objects coordinate system as :meth:`rotate` does, but
        additionally shifts the input according to the offset of :attr:`volume_grid`.

        Args:
            coordinates (:class:`numpy.ndarray`): The coordinates to transform. Expected to be of
                the shape ``coordinates.shape == (n, 3)``

        Returns:
            :class:`numpy.ndarray`: The transformed coordinates in the same shape as the input.
        """
        offset = np.array([axis.offset for axis in self.volume_grid])
        return offset + self.rotate(coordinates)

    def all_columns(self) -> List[Tuple[Tuple[int, int], Column]]:
        """Returns a list of all columns of voxels of the object. Each column consists of the
        z-axis and its fixed x and y value.
        """
        return list(self)

    def __iter__(self) -> Iterator[Tuple[Tuple[int, int], Column]]:
        for idx_x, node_x in enumerate(self.volume_grid.x.centers):
            for idx_y, node_y in enumerate(self.volume_grid.y.centers):
                # Get the borders corresponding to the node
                x_borders = self.volume_grid.x.borders[idx_x : idx_x + 2]
                y_borders = self.volume_grid.y.borders[idx_y : idx_y + 2]
                yield (idx_x, idx_y), Column(
                    center=node_x * self.e_x + node_y * self.e_y,
                    corners=(
                        x_borders[0] * self.e_x + y_borders[0] * self.e_y,
                        x_borders[1] * self.e_x + y_borders[0] * self.e_y,
                        x_borders[0] * self.e_x + y_borders[1] * self.e_y,
                        x_borders[1] * self.e_x + y_borders[1] * self.e_y,
                    ),
                    z_axis=self.volume_grid.z,
                )


@dataclass(order=False, frozen=True)
class Geometry:
    # noinspection PyUnresolvedReferences
    """Helper class that gathers all info about the static parts of the CT geometry. The rotation
    center of the geometry is given by :attr:`ORIGIN`.

    Args:
        ds0 (:obj:`float`): Radius of the source trajectory, i.e. distance between x-ray source and
            ORIGIN.
        d0d (:obj:`float`): Radius of the detector trajectory, i.e. distance between ORIGIN and
            the detector plane.
        detector_grid (:class:`DetectorGrid`): A 2-tuple of axis describing the ``s`` and ``t``
            axis of the detector. The nodes of the grid(s) represent the centers of the detector
            cells.

    Attributes:
        ds0 (:obj:`float`): Radius of the source trajectory, i.e. distance between x-ray source and
            ORIGIN.
        d0d (:obj:`float`): Radius of the detector trajectory, i.e. distance between ORIGIN and
            the detector plane.
        detector_grid (:class:`DetectorGrid`): A 2-tuple of axis describing the ``s`` and ``t``
            axis of the detector. The nodes of the grid(s) represent the centers of the detector
            cells.
    """

    ds0: float
    d0d: float
    detector_grid: DetectorGrid
    _distance_source_to_detector: float = field(init=False, default=None, repr=False)

    # class variables
    X: ClassVar[np.ndarray] = np.array((1, 0, 0))
    """:class:`numpy.ndarray:` The direction of the global x axis."""
    Y: ClassVar[np.ndarray] = np.array((0, 1, 0))
    """:class:`numpy.ndarray:` The direction of the global y axis."""
    Z: ClassVar[np.ndarray] = np.array((0, 0, 1))
    """:class:`numpy.ndarray:` The direction of the global z axis."""
    ORIGIN: ClassVar[np.ndarray] = np.array((0, 0, 0))
    """:class:`numpy.ndarray:` The origin of the geometry: :math:`0`."""

    def __post_init__(self):
        set_immutable_attribute(self, "_distance_source_to_detector", self.ds0 + self.d0d)

    @overload
    def project(self, x_coordinate: float, other_coordinate: np.ndarray) -> np.ndarray:
        ...

    @overload
    def project(self, x_coordinate: float, other_coordinate: float) -> float:
        ...

    def project(
        self, x_coordinate: float, other_coordinate: Union[np.ndarray, float]
    ) -> Union[np.ndarray, float]:
        """Projects a point or array of points given in the global coordinates (i.e. :attr:`X`,
        :attr:`Y`, :attr:`Z`) onto the detector plane.

        Args:
            x_coordinate: (:obj:`float): The x coordinate of the point(s).
            other_coordinate (:class:`numpy.ndarray`): The other axis of the point(s) - either y or
                z coordinate.

        Returns:
            :class:`numpy.ndarray`: The projected ``'s'``/``'t'`` coordinate(s) of the point(s).
        """
        ratio = self._distance_source_to_detector / (x_coordinate + self.ds0)
        return other_coordinate * ratio

    def compute_l_phi(
        self,
        x_coordinates: Union[np.ndarray, float],
        y_coordinates: Union[np.ndarray, float],
        x_grid_size: float,
    ) -> np.ndarray:
        """Computes vector of l_phis according to (32) resp. (37). ``x_coordinates`` and
        ``y_coordinates`` are expected to be vectors of the same length so that
        ``(x_coordinates[i], y_coordinates[i])_i`` are the coordinates to compute ``l_phi`` for.

        Args:
            x_coordinates (:class:`numpy.ndarray` | :obj:`float`): Vector of x-coordinates.
            y_coordinates (:class:`numpy.ndarray`): Vector of y-coordinates.
            x_grid_size (:obj:`str`, optional): Size of grid in x direction in volume position
                (same as VolumeGrid.x.size)

        Returns:
            :obj:`np.ndarray`: Array of the same shape of ``x_coordinates``/``y_coordinates``
        """

        ds0_x = self.ds0 + x_coordinates
        distance_source_point = np.sqrt(ds0_x ** 2 + y_coordinates ** 2)
        sin_phi = y_coordinates / distance_source_point
        cos_phi = ds0_x / distance_source_point
        return np.array(x_grid_size / np.maximum(abs(cos_phi), abs(sin_phi)))

    def compute_l_theta(self, s_coordinates: np.ndarray, t_coordinates: np.ndarray) -> np.ndarray:
        """Computes vector of l_phis according to (35). ``s_coordinates`` and
        ``t_coordinates`` are expected to be vectors of the same length so that
        ``(s_coordinates[i], t_coordinates[i])_i`` are the coordinates to compute ``l_theta`` for.

        Args:
            s_coordinates (:class:`numpy.ndarray`): Vector of s-coordinates.
            t_coordinates (:class:`numpy.ndarray`): Vector of t-coordinates.

        Returns:
            :obj:`np.ndarray`: l_theta
        """
        length_to_source_squared = self.d0d ** 2 + s_coordinates ** 2
        cos_theta = np.sqrt(length_to_source_squared) / np.sqrt(
            length_to_source_squared + t_coordinates ** 2
        )
        return 1 / abs(cos_theta)

    def compute_l_1(
        self, x_grid_size: float, s_coordinates: np.ndarray, t_coordinates: np.ndarray
    ) -> np.ndarray:
        """Computes vector of ls according to the A1 method ``s_coordinates`` and
        ``t_coordinates`` are expected to be vectors of the same length so that
        ``(s_coordinates[i], t_coordinates[i])_i`` are the coordinates to compute ``l_1`` for.

        Args:
            x_grid_size (:obj:`str`, optional): Size of grid in x direction in volume position
                (same as VolumeGrid.x.size)
            s_coordinates (:class:`numpy.ndarray`): Vector of s-coordinates.
            t_coordinates (:class:`numpy.ndarray`): Vector of t-coordinates.

        Returns:
            :obj:`float`: l either according A1 or A2 method
        """
        return self.compute_l_phi(self.d0d, s_coordinates, x_grid_size) * self.compute_l_theta(
            s_coordinates, t_coordinates
        )

    # noinspection SpellCheckingInspection
    def visualize(
        self, volume_position: VolumePosition, padding: int = 10, show: bool = True
    ) -> Figure:
        """Builds a simple visualization of the CT geometry. This includes the x-ray source,
        the volume and the detector as well as both the global and the detector coordinate systems.
        Both volume and detector are displayed as simple cuboid/rectangles, i.e. the individual
        voxels and detector cells are not indicated.

        Args:
            volume_position (:class:`VolumePosition`): Specifies the volume's current position and
                orientation.
            padding (:obj:`int`, optional): Specifies how much padding the limits of the plot axis
                around the CT geometry. Defaults to :obj:`10`.
            show (:obj:`bool`, optional): Whether or not the plot should be shown immediately.
                Defaults to :obj:`True`.

        Returns:
            :class:`matplotlib.figure.Figure`: A matplotlip figure.
        """
        fig = plt.figure()
        if volume_position.projection is None:
            axis = fig.add_subplot(projection="3d")
        else:
            axis = fig.add_subplot(1, 2, 1, projection="3d")

        # Plot the x-ray source
        axis.scatter(-self.ds0, self.ORIGIN[1], self.ORIGIN[2], marker="o")
        axis.text(-self.ds0, self.ORIGIN[1], self.ORIGIN[2], "Source")

        # Plot the detector plane
        s_coords, t_coords = self.detector_grid.s.range, self.detector_grid.t.range
        vertices = list(itertools.product([self.d0d], s_coords, t_coords))
        vertices = [vertices[0], vertices[1], vertices[3], vertices[2]]
        axis.add_collection3d(Poly3DCollection([vertices], alpha=0.5))

        # Plot the coordinate system of the detector
        axis.plot(
            [self.d0d, self.d0d],
            [self.ORIGIN[1], s_coords[1]],
            [self.ORIGIN[2], self.ORIGIN[2]],
            color="black",
        )
        axis.plot(
            [self.d0d, self.d0d],
            [self.ORIGIN[1], self.ORIGIN[1]],
            [self.ORIGIN[2], t_coords[1]],
            color="black",
        )
        axis.text(self.d0d, s_coords[1], self.ORIGIN[2], "s Axis")
        axis.text(self.d0d, self.ORIGIN[1], t_coords[1], "t Axis")

        # Plot the volume plane
        v_g = volume_position.volume_grid
        x_coords = v_g.x.range
        y_coords = np.array(v_g.y.range) + np.array((self.ORIGIN[1], self.ORIGIN[1]))
        z_coords = np.array(v_g.z.range) + np.array((self.ORIGIN[2], self.ORIGIN[2]))
        # The next one is a bit black magic when it comes to passing the
        # data to Poly3DCollection in the correct fashion.
        # Basically copied from https://www.pythonpool.com/matplotlib-draw-rectangle/ §4
        points = np.array(
            [
                [x_coords[0], y_coords[0], z_coords[0]],
                [x_coords[1], y_coords[0], z_coords[0]],
                [x_coords[1], y_coords[1], z_coords[0]],
                [x_coords[0], y_coords[1], z_coords[0]],
                [x_coords[0], y_coords[0], z_coords[1]],
                [x_coords[1], y_coords[0], z_coords[1]],
                [x_coords[1], y_coords[1], z_coords[1]],
                [x_coords[0], y_coords[1], z_coords[1]],
            ]
        )

        # Rotate the points according to the volume position
        points = volume_position.rotate(points)

        faces = [
            [points[0], points[1], points[2], points[3]],
            [points[4], points[5], points[6], points[7]],
            [points[0], points[1], points[5], points[4]],
            [points[2], points[3], points[7], points[6]],
            [points[1], points[2], points[6], points[5]],
            [points[4], points[7], points[3], points[0]],
        ]
        axis.add_collection3d(Poly3DCollection(faces, alpha=0.5))

        # Plot the coordinate system of the volume
        # X Axis
        axis.plot(
            [0, self.d0d / 2],
            [self.ORIGIN[1], self.ORIGIN[1]],
            [self.ORIGIN[2], self.ORIGIN[2]],
            color="black",
        )
        # Y axis
        axis.plot(
            [0, 0],
            [self.ORIGIN[1], s_coords[1]],
            [self.ORIGIN[2], self.ORIGIN[2]],
            color="black",
        )
        # Z Axis
        axis.plot(
            [0, 0],
            [self.ORIGIN[1], self.ORIGIN[1]],
            [self.ORIGIN[2], t_coords[1]],
            color="black",
        )
        axis.text(self.d0d / 2, self.ORIGIN[1], self.ORIGIN[2], "x Axis")
        axis.text(0, s_coords[1], self.ORIGIN[2], "y Axis")
        axis.text(0, self.ORIGIN[1], t_coords[1], "z Axis")

        # Set axis labels
        axis.set_xlabel("x Axis")
        axis.set_ylabel("y Axis")
        axis.set_zlabel("z Axis")

        # Set limits of the view box and aspect ratio
        x_lim = [min(-self.ds0, x_coords[0]) - padding, max(self.d0d, x_coords[1]) + padding]
        y_lim = [min(s_coords[0], y_coords[0]) - padding, max(s_coords[1], y_coords[1]) + padding]
        z_lim = [min(t_coords[0], z_coords[0]) - padding, max(t_coords[1], z_coords[1]) + padding]
        axis.set_xlim(x_lim)
        axis.set_ylim(y_lim)
        axis.set_zlim(z_lim)

        # Make axes look equal - see https://stackoverflow.com/a/64453375/10606962
        axis.set_box_aspect(
            (
                np.ptp(x_lim),
                np.ptp(y_lim),
                np.ptp(z_lim),
            )
        )

        if volume_position.projection is not None:
            projection_axis = fig.add_subplot(1, 2, 2)
            projection_axis.imshow(
                np.rot90(volume_position.projection.as_array(), 3),
                cmap="gray",
            )

        # Show the plot
        if show:
            plt.show()

        return fig
