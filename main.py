#!/usr/bin/env python
"""Sample main script."""
import json
import random

import numpy as np
from matplotlib import pyplot as plt
from scipy.io import savemat

from sftr import (
    DetectorGrid,
    Geometry,
    GridAxis,
    ProjectionPath,
    Projector,
    VolumeGrid,
    VolumePosition,
)

# Goal: Implementation of method proposed by Long, Fessler, Balter
# (https://ieeexplore.ieee.org/abstract/document/5482021/)


def e_x(deg: float):
    """Rotate the x axis by ``deg``."""
    theta = np.radians(deg)
    cos, sin = np.cos(theta), np.sin(theta)
    rot = np.array(((cos, -sin), (sin, cos)))
    return rot.dot(np.array((1, 0)))


def main():
    # noinspection SpellCheckingInspection
    """Dummy main function. Just reads and visualizes the GOM 'schalter' dataset."""
    # Set up the detector grid
    amount = 100
    offset = 2
    # Detector will cover the area [-offset, offset]^2 \subset \Reals^2, with amount^2 pixels
    grid_axis = GridAxis.from_range((-offset, offset), amount)
    # Specify the Geometry
    geometry = Geometry(
        ds0=10,  # Distance source to origin
        d0d=3,  # Distance origin to detector grid
        detector_grid=DetectorGrid(s=grid_axis, t=grid_axis),
    )

    # Specify the projector
    projector = Projector(
        geometry=geometry,
        # `1` or `2` for the A1 or A2 method
        amplitude_approximation=1,
        # `sftr` or `sftt` for rectangular/trapezoid footprint approximation in vertical direction
        axial_approximation="sftr",
    )

    # Set up a test object that we generate projections from
    # We'll need two variables:
    # * the `volume_grid` specifying the grid that the object lives on
    # * the `density` specifying the density of the object for each voxel in the `volume_grid`

    # # one-hot voxel in the middle
    # voxel_number = 15
    # voxel_axis = GridAxis.from_range((-1, 1), amount=voxel_number)
    # volume_grid = VolumeGrid(voxel_axis, voxel_axis, voxel_axis)
    # density = np.zeros((voxel_number, voxel_number, voxel_number))
    # idx = int(np.ceil(voxel_number / 2)) - 1
    # density[idx, idx, idx] = 1

    # # Even number of voxels
    # voxel_number = 10
    # voxel_axis = GridAxis(
    #     offset=-(1 - 1 / voxel_number) / 2,
    #     size=1 / voxel_number,
    #     amount=voxel_number,
    # )
    # volume_grid = VolumeGrid(voxel_axis, voxel_axis, voxel_axis)
    # # density = np.zeros((voxel_number, voxel_number, voxel_number))
    # # density[0, 0, 0] = 1
    # density = np.ones((voxel_number, voxel_number, voxel_number))

    # # One line of voxels
    # size = 0.3
    # xz_axis = GridAxis(offset=0, size=size, amount=1)
    # y_axis = GridAxis(offset=-2 * size, size=size, amount=5)
    # volume_grid = VolumeGrid(x=xz_axis, y=y_axis, z=xz_axis)
    # density = np.resize(np.linspace(1, 10, 5), (1, 5, 1))

    # Torus
    with open("torus.json", "rb") as file:
        torus_data = json.load(file)
    x_z_amount = int(torus_data["dimension"][0]["width"]) + 1
    y_amount = int(torus_data["dimension"][0]["height"]) + 1
    size = 0.05
    x_axis = GridAxis.from_range((-x_z_amount * size, x_z_amount * size), amount=x_z_amount)
    y_axis = GridAxis.from_range((-y_amount * size, y_amount * size), amount=y_amount)
    volume_grid = VolumeGrid(x=x_axis, y=y_axis, z=x_axis)
    density = np.zeros((x_z_amount, y_amount, x_z_amount))
    for voxel in torus_data["voxels"]:
        density[int(voxel["x"]), int(voxel["y"]), int(voxel["z"])] = 1

    # Generate test data from the object
    # Specify for which angles projections should be computed
    available_angles = np.linspace(0, 360, 361)
    # Specify where the projections will be saved. `{deg}` will be replaced by the rotation degree
    path_pattern = "data/torus/{deg}.tiff"

    # Loop over the angles and compute the projections. Can be commented out when running
    # Multiple reconstruction tests on the same test object
    for deg in available_angles:
        volume_position = VolumePosition(
            e_x=e_x(deg),
            volume_grid=volume_grid,
            projection=ProjectionPath(path_pattern.format(deg=deg)),
        )
        projector.forward(volume_position, density, overwrite=True)

        # Visualize the current rotation & resulting projection. Comment out to skip
        geometry.visualize(volume_position=volume_position, padding=1, show=False)
        plt.show(block=False)
        # Uncomment to make plots render in full screen
        # manager = plt.get_current_fig_manager()
        # manager.full_screen_toggle()
        plt.pause(0.1)
        plt.close()

        print(f"Projection for {deg}° rotation computed.")

    # Set up the volume that we want to reconstruct. May differ from the support of the test object
    # Here the construction uses variables from the torus test object - needs adaption for other
    # examples
    x_axis = GridAxis.from_range(
        (-x_z_amount * size * 2, x_z_amount * size * 2), amount=x_z_amount * 2 + 1
    )
    y_axis = GridAxis.from_range(
        (-y_amount * size * 2, y_amount * size * 2), amount=y_amount * 2 + 1
    )
    reconstruction_volume_grid = VolumeGrid(x=x_axis, y=y_axis, z=x_axis)

    # Setup variables for reconstruction projector
    # First, an array where we write the reconstructed density to
    reconstructed_density = np.zeros(reconstruction_volume_grid.shape)
    # Next, a helper variable to keep track of voxels which we are sure hold no density
    sparsity = np.full(reconstruction_volume_grid.shape, True, dtype=bool)

    # Run the reconstruction - adapt this to your liking
    for i in range(1):
        for deg_idx, deg in enumerate(random.sample(list(available_angles), 2)):
            volume_position = VolumePosition(
                e_x=e_x(deg),
                volume_grid=reconstruction_volume_grid,
            )
            forward = projector.forward(volume_position, reconstructed_density)
            diff = projector.backward(
                volume_position=volume_position,
                # ProjectionPath(...) reads the pre-computed projections from file
                projection=forward - ProjectionPath(path_pattern.format(deg=deg)).as_array(),
                sparsity=sparsity,
            )
            stepsize = 0.01
            reconstructed_density -= stepsize*diff
            reconstructed_density = np.maximum(reconstructed_density, 0)
            reconstructed_density[np.where(~sparsity)] = 0

            print(
                f"done with {deg_idx + 1} angles.\n"
                f"still got {sparsity.sum() / sparsity.size * 100}% entries to cover.\n"
                f"Relative change is {np.linalg.norm(stepsize*diff) / np.linalg.norm(reconstructed_density)}\n"
            )

        # Save current reconstruction to a matlab file for plotting - adjust to your liking
        savemat(f"Landweber_{i}.mat", {"A": reconstructed_density})
        print(f"Landweber {i} done")


if __name__ == "__main__":
    main()
