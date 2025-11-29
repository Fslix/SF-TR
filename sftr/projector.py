#!/usr/bin/env python
"""This module contains a class that runs the algorithm."""
import warnings
from dataclasses import dataclass
from enum import Enum
from typing import Tuple, Union

import numpy as np

from sftr.geometry import Geometry, VolumePosition
from sftr.utils.dataclasses import set_immutable_attribute
from sftr.utils.profiling import profile
from sftr.utils.vectors import EMPTY_ARRAY


class AxialApproximation(str, Enum):
    """Enum for the available approximation strategies for the axial footprint of a voxel."""

    RECTANGULAR = "rectangular"
    TRAPEZOID = "trapezoid"

    @classmethod
    def parse(cls, user_input: str) -> "AxialApproximation":
        """Auxiliary function that tries to convert a wide range of user input into an appropriate
        enumeration member."""
        _conversions = {"sftr": cls.RECTANGULAR, "sftt": cls.TRAPEZOID}
        user_input = user_input.strip().replace("_", "").replace("-", "").lower()

        try:
            return cls(user_input)
        except ValueError as exc:
            if user_input in _conversions:
                return _conversions[user_input]
            raise ValueError("Can't parse input to a valued Axial Approximation.") from exc


class AmplitudeApproximation(int, Enum):
    """Enum for the available approximation strategies for the amplitude function."""

    A1 = 1
    A2 = 2

    @classmethod
    def parse(cls, user_input: Union[str, int]) -> "AmplitudeApproximation":
        """Auxiliary function that tries to convert a wide range of user input into an appropriate
        enumeration member."""
        if isinstance(user_input, int):
            try:
                return cls(user_input)
            except ValueError as exc:
                raise ValueError("Can't parse input to a valued Axial Approximation.") from exc

        user_input = user_input.strip().replace("_", "").replace("-", "").upper()
        try:
            return cls[user_input]
        except KeyError as exc:
            raise ValueError("Can't parse input to a valued Axial Approximation.") from exc


@dataclass(order=False, frozen=True)
class Projector:
    """Objects of this class represent an instance of the SF-TR/TT algorithm."""

    geometry: Geometry
    axial_approximation: str = AxialApproximation.RECTANGULAR
    amplitude_approximation: Union[str, int] = AmplitudeApproximation.A1

    def __post_init__(self):
        set_immutable_attribute(
            self, "axial_approximation", AxialApproximation.parse(self.axial_approximation)
        )
        set_immutable_attribute(
            self,
            "amplitude_approximation",
            AmplitudeApproximation.parse(self.amplitude_approximation),
        )

    @staticmethod
    @profile
    def _gamma_13(
        flag: int, b_1: np.ndarray, b_2: np.ndarray, lower: float, upper: float
    ) -> np.ndarray:
        """See (43)"""
        if abs(lower - upper) <= np.finfo(type(lower)).resolution:  # pylint: disable=no-member
            return np.zeros(b_1.shape)

        out = np.zeros(b_1.shape)
        indices = np.where(b_2 > b_1)

        if flag == 1:
            temp_1 = b_2[indices] - lower
            temp_2 = b_1[indices] - lower
        elif flag == 3:
            temp_1 = b_1[indices] - upper
            temp_2 = b_2[indices] - upper
        else:
            raise ValueError("Invalid Input!")

        out[indices] = (temp_1 ** 2 - temp_2 ** 2) / (2 * (upper - lower))
        return out

    @staticmethod
    def _gamma_2(b_1: np.ndarray, b_2: np.ndarray, tau_1: float, tau_2: float) -> np.ndarray:
        """See (43)"""
        if abs(tau_1 - tau_2) <= np.finfo(type(tau_2)).resolution:  # pylint: disable=no-member
            return np.zeros(b_1.shape)

        return np.maximum(b_2 - b_1, 0)

    @classmethod
    def _gamma(
        cls,
        s_1: np.ndarray,
        s_2: np.ndarray,
        tau_0: float,
        tau_1: float,
        tau_2: float,
        tau_3: float,
    ) -> np.ndarray:
        """See (43)"""
        return (
            cls._gamma_13(1, np.maximum(s_1, tau_0), np.minimum(s_2, tau_1), tau_0, tau_1)
            + cls._gamma_2(np.maximum(s_1, tau_1), np.minimum(s_2, tau_2), tau_1, tau_2)
            + cls._gamma_13(3, np.maximum(s_1, tau_2), np.minimum(s_2, tau_3), tau_2, tau_3)
        )

    @profile
    def f_1(
        self, s_ks: np.ndarray, tau_0: float, tau_1: float, tau_2: float, tau_3: float
    ) -> np.ndarray:
        """See (41)"""
        r_s = self.geometry.detector_grid.s.size
        return (
            self._gamma(
                s_1=s_ks - r_s / 2,
                s_2=s_ks + r_s / 2,
                tau_0=tau_0,
                tau_1=tau_1,
                tau_2=tau_2,
                tau_3=tau_3,
            )
            / r_s
        )

    @profile
    def f_2_rectangular(self, t_ls: np.ndarray, t_minus: float, t_plus: float) -> np.ndarray:
        """See (42)"""
        r_t = self.geometry.detector_grid.t.size
        r_t_2 = r_t / 2
        return (
            np.maximum(np.minimum(t_ls + r_t_2, t_plus) - np.maximum(t_ls - r_t_2, t_minus), 0)
            / r_t
        )

    @profile
    def f_2_trapezoid(
        self, t_ls: np.ndarray, xi_0: float, xi_1: float, xi_2: float, xi_3: float
    ) -> np.ndarray:
        """See (44)"""
        r_t = self.geometry.detector_grid.t.size
        return (
            self._gamma(
                s_1=t_ls - r_t / 2,
                s_2=t_ls + r_t / 2,
                tau_0=xi_0,
                tau_1=xi_1,
                tau_2=xi_2,
                tau_3=xi_3,
            )
            / r_t
        )

    def _scale_projection(self, projection: np.ndarray, volume_position: VolumePosition) -> None:
        """Scale the projection view *in place*"""
        # Scale projection view - for nonzero projected values only
        try:
            threshold = np.finfo(projection.dtype).resolution  # pylint: disable=no-member
        except ValueError:
            # In case we have an exact datatype
            threshold = 0

        s_indices, t_indices = (  # pylint:disable=unbalanced-tuple-unpacking
            projection > threshold
        ).nonzero()
        if self.amplitude_approximation == AmplitudeApproximation.A1:
            projection[s_indices, t_indices] *= self.geometry.compute_l_1(
                x_grid_size=volume_position.volume_grid.x.size,
                s_coordinates=self.geometry.detector_grid.s.centers[s_indices],
                t_coordinates=self.geometry.detector_grid.t.centers[t_indices],
            )
        else:
            projection[s_indices, t_indices] *= self.geometry.compute_l_theta(
                s_coordinates=self.geometry.detector_grid.s.centers[s_indices],
                t_coordinates=self.geometry.detector_grid.t.centers[t_indices],
            )

    @profile
    def _project(  # pylint: disable=too-many-branches,too-many-statements
        self,
        volume_position: VolumePosition,
        projection: np.ndarray,
        density: np.ndarray,
        forward: bool,
        sparsity: np.ndarray = None,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Either forward or backward projection. Returns (density, projection)."""
        density_resolution = np.finfo(density.dtype).resolution  # pylint: disable=no-member

        if not forward:
            self._scale_projection(projection=projection, volume_position=volume_position)

        for (idx_x, idx_y), column in volume_position:
            if forward:
                # Get voxels with non-zero density
                z_indices = np.flatnonzero(density[idx_x, idx_y, :] > density_resolution)

                # Check if there is even a value non-zero value in the column
                if z_indices.size == 0:
                    continue
            else:
                # for backward projection, we need to just loop over everything
                # except if the `sparsity` argument tells us otherwise
                if sparsity is None:
                    z_indices = range(volume_position.volume_grid.z.amount)
                else:
                    z_indices = np.flatnonzero(sparsity[idx_x, idx_y, :])

            # Compute projections of the horizontal trapezoid points
            tau_0, tau_1, tau_2, tau_3 = sorted(
                self.geometry.project(x_coordinate=corner[0], other_coordinate=corner[1])
                for corner in column.corners
            )

            # Compute detector columns that are hit by this columns projection
            s_k_indices, s_ks = self.geometry.detector_grid.s.overlapping_nodes(tau_0, tau_3)

            # No need to continue of we don't have overlapping pixels
            if s_k_indices.size == 0:
                continue

            # Compute values F_1
            f_1s = self.f_1(
                s_ks=s_ks,
                tau_0=tau_0,
                tau_1=tau_1,
                tau_2=tau_2,
                tau_3=tau_3,
            )

            if self.amplitude_approximation == AmplitudeApproximation.A2:
                l_phi = self.geometry.compute_l_phi(
                    x_grid_size=volume_position.volume_grid.x.size,
                    x_coordinates=column.center[0],
                    y_coordinates=column.center[1],
                )
            else:
                l_phi = 0

            # Compute the projected t coordinates for each voxel in a vectorized fashion
            # We're probably doing that for a lot of empty voxels, but this takes barely any time
            if self.axial_approximation == AxialApproximation.RECTANGULAR:
                xis_near, xis_far = EMPTY_ARRAY, EMPTY_ARRAY
                t_values = self.geometry.project(
                    x_coordinate=column.center[0], other_coordinate=column.z_axis.borders
                )
            else:
                nearest, furthest = column.nearest_furthest_corner
                xis_near = self.geometry.project(
                    x_coordinate=nearest, other_coordinate=column.z_axis.borders
                )
                xis_far = self.geometry.project(
                    x_coordinate=furthest, other_coordinate=column.z_axis.borders
                )
                t_values = EMPTY_ARRAY

            # Loop only over voxels with a density
            for idx_z in z_indices:
                if self.axial_approximation == AxialApproximation.RECTANGULAR:
                    t_minus, t_plus = t_values[idx_z], t_values[idx_z + 1]

                    t_l_indices, t_ls = self.geometry.detector_grid.t.overlapping_nodes(
                        t_minus, t_plus
                    )

                    # No need to continue if we don't have overlapping pixels
                    if t_l_indices.size == 0:
                        continue

                    f_2s = self.f_2_rectangular(t_ls, t_minus, t_plus)
                else:
                    # Depending on the z coordinate of the voxel, the required order changes
                    # Since it's only 4 numbers, sorting may even be quicker than trying to figure
                    # out the correct order manually
                    xi_0, xi_1, xi_2, xi_3 = sorted(
                        (xis_near[idx_z], xis_far[idx_z], xis_far[idx_z + 1], xis_near[idx_z + 1])
                    )

                    t_l_indices, t_ls = self.geometry.detector_grid.t.overlapping_nodes(xi_0, xi_3)

                    # No need to continue if we don't have overlapping pixels
                    if t_l_indices.size == 0:
                        continue

                    f_2s = self.f_2_trapezoid(
                        t_ls,
                        xi_0=xi_0,
                        xi_1=xi_1,
                        xi_2=xi_2,
                        xi_3=xi_3,
                    )

                # Update the projection values
                if forward:
                    voxel_projection = density[idx_x, idx_y, idx_z] * np.outer(f_2s, f_1s)
                    if self.amplitude_approximation == AmplitudeApproximation.A2:
                        voxel_projection *= l_phi

                    projection[
                        tuple(np.meshgrid(s_k_indices, t_l_indices, copy=False, sparse=True))
                    ] += voxel_projection
                else:
                    pixel_projection = projection[
                        tuple(np.meshgrid(s_k_indices, t_l_indices, copy=False, sparse=True))
                    ] * np.outer(f_2s, f_1s)
                    if self.amplitude_approximation == AmplitudeApproximation.A2:
                        pixel_projection *= l_phi

                    pixel_projection_sum = pixel_projection.sum()
                    if abs(pixel_projection_sum) > density_resolution:
                        density[idx_x, idx_y, idx_z] += pixel_projection_sum
                    elif sparsity is not None:
                        # Attention: We set the sparsity to False here, because above we've checked
                        # that the voxel does have a footprint on the detector! Otherwise, we could
                        # not be sure that this voxel has no density!
                        sparsity[idx_x, idx_y, idx_z] = False

        if forward:
            self._scale_projection(projection, volume_position)

        return density, projection

    def forward(
        self, volume_position: VolumePosition, density: np.ndarray, overwrite: bool = False
    ) -> np.ndarray:
        """Forward projection"""
        if density.shape != volume_position.volume_grid.shape:
            raise ValueError("`density` must have the same shape as the volume grid!")

        projection = self._project(
            volume_position=volume_position,
            projection=np.zeros(self.geometry.detector_grid.shape),
            density=density,
            forward=True,
        )[1]

        if volume_position.projection:
            try:
                volume_position.projection.write(projection, overwrite=overwrite)
            except RuntimeError:
                warnings.warn(
                    f"File {volume_position.projection} already exists. "
                    "Projection data was not written to the file."
                )

        return projection

    def backward(
        self, volume_position: VolumePosition, projection: np.ndarray, sparsity: np.ndarray = None
    ) -> np.ndarray:
        """Backward projection"""
        if projection.shape != self.geometry.detector_grid.shape:
            raise ValueError("`projection` must have the same shape as the detector grid!")

        if sparsity is not None and sparsity.shape != volume_position.volume_grid.shape:
            raise ValueError(
                "`sparsity` must have the same shape as `volume_position.volume_grid`!"
            )

        return self._project(
            volume_position=volume_position,
            projection=projection.copy().astype(float),
            density=np.zeros(volume_position.volume_grid.shape),
            forward=False,
            sparsity=sparsity,
        )[0]
