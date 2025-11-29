# Roadmap

## Things that we want to do in any case

* Add helper functionality to normalize user input. It should
  * make sure that volume shifts are relative to the origin `[0, 0, 0]`
  * make sure that all axes are rotated such that they align with the global coordinate system of the `Geometry` class
  * throw errors if this is not possible and the SF-TR algorithm can't handle the input.
* Try to reduce number of flops. We can e.g.
  * Save only the x & y coordinates for `e_x` and `e_y`, as `e_x/y[2]` will always be `0`.
  * For the "points of interest" of columns & voxels, only compute the coordinates that we actually
    need for the projection. I.e. the `z` coordinate for projection onto the `t` axis and the `y`
    coordinate for projection onto the `s` axis.
  * Computation of the corner points of a column: With `e_x` and `e_y`, we need something like
    ```python
    center + half_size_x * e_x + half_size_y * e_y
    ```
    If instead we had `f_x/y = rotate(e_x/y, 45°)`, we could do
    center ± half_size_x * e_x ± half_size_y * e_y
    ```
    dist = sqrt(half_size_x + half_size_y)
    center ± dist * f_x/y
    ```
    Think about whether this makes sense.
  
    Alternatively, one could rethink how iterating over a `GridAxis` works. E.g. if we directly
    iterate over tuples of the form `(pixels_lower_pound, pixels_upper_bound)`, instead of iterating
    over `center_of_pixel`, then we'd have these points directly
    

## Things that are not mandatory but nice to have 

* Include optional sanity checks that make sure that the volume position is sane. more precisely
  * the projections of all voxel actually are on the detector grid
  * the volume is between x-ray source and detector grid
* Allow for non-uniform `GridAxes`

## Only if we're in the mood for it …

* Check how we can use numpys built-in data types to reduce memory footprint
* Allow for more general or even arbitrary detector and volume geometries