load('Landweber_0.mat');
patch_props = {};
% Comment the next line out to drop the edgecolor for the voxels
patch_props.edgecolor = 'r';
VOXview(A./(max(A(:))), 'patch_props', patch_props, 'colormap', flipud(hot), 'bounding_box', true);
set(gca, 'color', 'b');
