%% VOXview
% View MxNxO 3D arrays or MxNxOx3 RGB 4D arrays as voxels with
% linked or un-linked transparency and color.
%
% [VOXEL_object, patch_handle] = VOXview(VOX, varargin);
%
% Quickstart:
% VOXview( <<your_3D_volume>> );
% VOXview( <<your_3D_volume>>, <<alphaMap>> );
% VOXview( <<your_3D_volume>>, <<alphaMap>>, 'colormap', <<favorite_map>> )
% 
% See below for details.
%
%
% =========================================================================
%                               VOXview
% =========================================================================
%
% Inputs:
%
% VOX can be either an MxNxO or MxNxOx3 array of voxel intensities or RGB
% values, a VOXEL_object structure passed from a previous call to
% VOXview, or a structure containing the voxel data and parameters with
% fields listed below:
%
%
%                               % NOTE %
%
% ASIDE FROM IMG & ALPHA, ALL OF THE FIELDS BELOW CAN BE PASSED AS 
% NAME-VALUE PAIRS, VS. FIELDS OF A STRUCT. SEE EXAMPLES FOR DEMONSTRATIONS
%
%                                % % % % 
%
% VOX.IMG:      An MxNxO or MxNxOx3 array of voxel intensities or RGB
%               values.
%
% VOX.ALPHA:    A scalar or MxNxO array of values between 0 and 1
%               containing voxel transparencies. Default:
%               ALPHA = VOX.IMG/max, (rms across RGB if MxNxOx3).
% 
% VOX.colormap: An Lx3 array of values between 0 and 1 corresponding to an
%               RGB colormap that will be assigned to voxels (default:
%               parula)
%
% VOX.alpha_def: A string specifying the method for defining the alpha for
%                adjacent voxel faces. Options include:
%                'standard': Adjacent voxel face transparencies combine
%                            using the standard alpha blending equation.
%                'max':      The maximum alpha value between adjacent 
%                            voxels is used.
%                'diff':     The difference of adjacent voxel alpha values
%                            is used.
%                'cell':     Like 'max' but the faces joining voxels with
%                            identical alpha values left undrawn. (default)
%
% VOX.threshold: An alpha value between 0 and 1, below which voxels are 
%                left un-rendered. (Default: 1e-3).
%
% VOX.VoxelSize: Voxel edge size (scalar) (Default: 1).
%
% VOX.CornerXYZ: XYZ coordinate location of the center of voxel at index
%                #1. (Default: [0, 0, 0]).
%
% VOX.bounding_box: boolean. If true, a bounding box will be drawn around
%                   the edges of the volume containing the voxels. 
%                   (Default: false)
%
% VOX.do_render:    boolean. If true, patch will be called and the scene
%                   will be rendered. Otherwise only VOXEL_object will be
%                   returned. (Default: true)
%
% VOX.set_view:     boolean. If true, will render from view([45, 25]) using
%                   equally scaled axes, a black background and using the
%                   perspective option for the camera. (Default: true);
%
% VOX.patch_props: Structure containing the following patch and patch edge
%                  properties allowing features, such as voxel edges to be
%                  made visible or invisible. Must be a struct with fields
%                  using the following naming conventions, but not all the
%                  fields are required.
%                  (Defaults listed below):
%
%                  patch_props.DiffuseStrength     = 1;
%                  patch_props.ambientstrength     = 0.75;
%                  patch_props.SpecularStrength    = 0.9;
%                  patch_props.SpecularExponent    = 10;
%                  patch_props.SpecularColorReflectance    = 0.5;
%                  patch_props.backfacelighting    = 'reverselit';
%                  patch_props.FaceLighting        = 'flat';
%                  patch_props.edgecolor           = 'none';
%
% Alternatively, if VOX is an MxNxO or MxNxOx3 array of voxel values then
% ALPHA may be entered as the second argument and any of the fields
% described above may be entered as key value pairs, e.g.:
%
% VOXview(VOX, ALPHA, 'colormap', hsv, 'threshold', 0.5);
%
%
%
% Outputs:
%
% VOXEL_object: A structure containing all the information about the
%               scene necessary to call patch and perform the rendering.
%               Fields include:
%
%               VOXEL_object.VOXEL_object           % Structure type 
%                                                   % specification field
%               VOXEL_object.vert                   % vertices
%               VOXEL_object.faces                  % faces
%               VOXEL_object.cvls                   % Color values
%               VOXEL_object.alph                   % Alpha values
%               VOXEL_object.alph_org               % Original alphas prior
%                                                   % to culling
%               VOXEL_object.a_thresh               % Threshold alpha value
%               VOXEL_object.a_shed                 % Indices shed from 
%                                                   % alphas
%               VOXEL_object.render_patches         % Number of rendered 
%                                                   % patch
%               VOXEL_object.render_voxels          % Number of rendered 
%                                                   % voxels
%               VOXEL_object.patch_props            % Patch properties
%               VOXEL_object.bounding_box           % Bounding box boolean
%
% patch_handle: handle to patch object containing the face, vertex, color,
%               and alpha data for all the voxels.
%
%
% % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % %
%                                Examples                                 %
% % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % %
%
% VOXview(randn(30, 30, 30));
% - Visualize a 3D array of random values.
%
% VOXview(randn(30, 30, 30).^2, 'colormap', flipud(hot));
% - Renders a random voxel cloud with a specified colormap.
%
% VOXview(rand(10, 10, 10), rand(10, 10, 10).^4);
% - Renderes a voxel cloud with random transparancy on each voxel.
%
% VOXview(rand(30, 30, 30), 'bounding_box', true);
% - Turns on the bounding box
%
% Struct example:
%
% VOX_opts.IMG            = rand(20, 20, 20, 3);
% VOX_opts.ALPHA          = 0.3;
% VOX_opts.alpha_def      = 'standard';
% VOX_opts.VoxelSize      = 0.1;
% VOX_opts.CornerXYZ      = [5, 0.3, 10];
% 
% VOXview(VOX_opts);
%  - Renders scene using options specified in VOX_opts
%
% patch_props.edgecolor           = 'k';
%
% VOX_opts.IMG = rand(10, 10, 10);
% VOX_opts.patch_props = patch_props;
%
% VOXview(VOX_opts);
% - Renders scene using patch_props, in this case bounding each voxel by a
%   black line.
%
%
% RENDERING NOTE:
% - The "texturemap" option (default true) disables the edgecolor feature
% but enables rendering of larger sized volumes (e.g. 500^3) at the expense
% of convenient patch-property modification after rendering.
%
% - Setting texturemap to "false" causes the renderer to generate the voxel
% data using a single call to patch, but rendering becomes much slower;
% becoming very sluggish above 1,000,000 voxels.
%
%
% Copyright Timothy Marston
% University of Washington
% 12/19/2019
%
% Texturemap update:
% 3/25/2021
% Note: there may be some backward incompatibilities following the
% texturemap update. To improve backward compatibility set 'texturemap' to
% false.
%
% Other updates:
% - x/y were swapped for cornerXYZ
% - Intensities below 0 were cut off and alpha wasn't scaled properly.
% Fixed scaling.
% - Bounding box example assumed BBOX default was true.
function [VOXEL_object, IMG_handle] = VOXview(IN_req, varargin)
% Defaults:
a_thresh        = 1e-3;         % Alpha threshold
A_def           = 'cell';       % Alpha definition
cmpv            = parula;       % Voxel colormap
vsz             = 1;            % Default voxel edge size
C_xyz           = [0, 0, 0];    % Indice 1 (corner 1) absolute cartesian location (x, y, z)
bounding_box    = false;        % Add bounding box around scene.
InputVOXOBJ     = false;        % Input is a voxel-object structure
vrender         = true;         % Render scene? (boolean)
set_view        = true;         % Set viewpoint
Accel           = true;         % Use surf v. patch when possible;
% Default patch properties:
patch_props.DiffuseStrength     = 1;
patch_props.ambientstrength     = 0.75;
patch_props.SpecularStrength    = 0.9;
patch_props.SpecularExponent    = 10;
patch_props.SpecularColorReflectance    = 0.5;
patch_props.backfacelighting    = 'reverselit';
patch_props.FaceLighting        = 'flat';
patch_props.edgecolor           = 'none';
flds = fields(patch_props);
% INPUT PARSING
% If standard input: 
if ~isstruct(IN_req)
    IMG = single(IN_req);
    if ndims(IMG) > 4
        error('Input volume dimension must be <= 4');
    end
    [I1, I2, I3, ~] = size(IMG);    
    
    % Is a colormap being sent directly to voxel-viewer?
    if size(IMG, 4) > 1
       Cflag = true;
       
       % Set default alpha-map if alpha is not passed:
       if isempty(varargin)
           Adefault = sqrt(mean(IMG.^2, 4));
           Adefault = Adefault - min(Adefault(:));
           Adefault = Adefault/max(Adefault(:));
       elseif ~isnumeric(varargin{1})
           Adefault = sqrt(mean(IMG.^2, 4));
           Adefault = Adefault - min(Adefault(:));
           Adefault = Adefault/max(Adefault(:));
       else
           Adefault = 1;
       end
    else
       Cflag = false;
       
       % Set default alpha-map if alpha is not passed:
       if isempty(varargin)
           Adefault = IMG - min(IMG(:));
           Adefault = Adefault/max(Adefault(:));
       elseif ~isnumeric(varargin{1})
           Adefault = IMG - min(IMG(:));
           Adefault = Adefault/max(Adefault(:));
       else
           Adefault = 1;
       end
    end
    
    
    p = inputParser;
    addOptional(p, 'ALPH_opt', Adefault);
    addParameter(p, 'colormap', cmpv)
    addParameter(p, 'alpha_def', A_def, @(x) ischar(x));
    addParameter(p, 'threshold', a_thresh);
    addParameter(p, 'VoxelSize', vsz);
    addParameter(p, 'CornerXYZ', C_xyz);
    addParameter(p, 'patch_props', []);
    addParameter(p, 'bounding_box', bounding_box);
    addParameter(p, 'do_render', vrender);
    addParameter(p, 'set_view', set_view);
    addParameter(p, 'texturemap', Accel);
    % parse inputs
    parse(p, varargin{:})
     
    ALPH            = p.Results.ALPH_opt;  
    cmpv            = p.Results.colormap;
    A_def           = p.Results.alpha_def;
    a_thresh        = p.Results.threshold;
    vsz             = p.Results.VoxelSize;
    C_xyz           = p.Results.CornerXYZ;
    patch_temp      = p.Results.patch_props;
    bounding_box    = p.Results.bounding_box;
    vrender         = p.Results.do_render;
    set_view        = p.Results.set_view;
    Accel           = p.Results.texturemap;
    
    % Parse patch_props if passed
    if isstruct(patch_temp)
        flds_in = fields(patch_temp);
        
        % Get appropriate fields from patch_Temp
        for n = 1:length(flds_in)
            flds_in = fields(patch_temp);
            fld_fnd = find(ismember(flds, flds_in{n}));
            if ~isempty(fld_fnd)
                patch_props.(flds{fld_fnd}) = patch_temp.(flds_in{n});
            end
        end
        
    end
        
% If input is a structure:
else
    % Check if VOX_struct
    if isfield(IN_req, 'VOXEL_object')
        InputVOXOBJ = true;
    else
        % Parse input structure
        IMG = single(IN_req.IMG);
        if ndims(IMG) > 4
            error('Input volume dimension must be <= 4');
        end
        [I1, I2, I3, ~] = size(IMG);
        % Is a colormap being sent directly to voxel-viewer?
        if size(IMG, 4) > 1
           Cflag = true;
           % Set default alpha-map if alpha is not passed:
           if ~isfield(IN_req, 'ALPHA')
               Adefault = sqrt(mean(IMG.^2, 4));
               Adefault = Adefault - min(Adefault(:));
               Adefault = Adefault/max(Adefault(:));
           else
               Adefault = 1;
           end
        else
           Cflag = false;
           % Set default alpha-map if alpha is not passed:
           if ~isfield(IN_req, 'ALPHA')
               Adefault = IMG - min(IMG(:));
               Adefault = Adefault/max(Adefault(:));
           else
               Adefault = 1;
           end
        end
        if isfield(IN_req, 'ALPHA')
            ALPH = single(IN_req.ALPHA);
        else
            ALPH = Adefault;
        end
        if isfield(IN_req, 'colormap')
            cmpv = IN_req.colormap;
        end
        if isfield(IN_req, 'alpha_def')
            A_def = IN_req.alpha_def;
        end
        if isfield(IN_req, 'threshold')
            a_thresh = IN_req.threshold;
        end
        if isfield(IN_req, 'VoxelSize')
            vsz = IN_req.VoxelSize;
        end
        if isfield(IN_req, 'CornerXYZ')
            C_xyz = IN_req.CornerXYZ;
        end
        
        if isfield(IN_req, 'do_render')
            vrender = IN_req.do_render;
        end
        
        if isfield(IN_req, 'set_view')
            set_view = IN_req.set_view;
        end
        if isfield(IN_req, 'patch_props')
            % Get appropriate fields from passed patch_props struct
            for n = 1:length(fields(IN_req.patch_props))
                flds_in = fields(IN_req.patch_props);
                fld_fnd = find(ismember(flds, flds_in{n}));
                if ~isempty(fld_fnd)
                    patch_props.(flds{fld_fnd}) = IN_req.patch_props.(flds_in{n});
                end
            end
        end
        if isfield(IN_req, 'bounding_box')
            bounding_box = IN_req.bounding_box;
        end
        
        if isfield(IN_req, 'texturemap')
            Accel = IN_req.texturemap;
        end
        
    end
end
% Working with standard input:
if ~InputVOXOBJ
    % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % %
    %                           Construct Alpha Map                           %
    % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % %
    
    if ~(ndims(ALPH) == 3 || numel(ALPH) == 1)
        error('Error: Alphamap must be a scalar or three-dimensional array');
    end
    if numel(ALPH) == 1
        ALPH = ALPH*ones(I1, I2, I3, 'single');
    end
    
    % Alpha interpretation:                 
    if ~strcmp(A_def, 'diff')
        % compute for dim 3:
        atmp1 = padarray(ALPH, [0, 0, 1], 0, 'pre');
        atmp2 = padarray(ALPH, [0, 0, 1], 0, 'post');
 
        if strcmp(A_def, 'standard')
            alph3 = atmp1 + atmp2.*(1 - atmp1);
        elseif strcmp(A_def, 'max')
            alph3 = max(atmp1, atmp2);
        elseif strcmp(A_def, 'cell')
            atmp3 = padarray(ALPH, [0, 0, 1], 0, 'both');
            alph3b = abs(diff(atmp3, 1, 3));
            alph3 = max(atmp1, atmp2);
            alph3(alph3b == 0) = 0;
        end
        % compute for dim 2:
        atmp1 = padarray(ALPH, [0, 1, 0], 0, 'pre');
        atmp2 = padarray(ALPH, [0, 1, 0], 0, 'post');
        if strcmp(A_def, 'standard')
            alph2 = atmp1 + atmp2.*(1 - atmp1);
        elseif strcmp(A_def, 'max')
            alph2 = max(atmp1, atmp2);
        elseif strcmp(A_def, 'cell')
            atmp3 = padarray(ALPH, [0, 1, 0], 0, 'both');
            alph2b = abs(diff(atmp3, 1, 2));
            alph2 = max(atmp1, atmp2);
            alph2(alph2b == 0) = 0;
        end
        % compute for dim 1:
        atmp1 = padarray(ALPH, [1, 0, 0], 0, 'pre');
        atmp2 = padarray(ALPH, [1, 0, 0], 0, 'post');
        if strcmp(A_def, 'standard')
            alph1 = atmp1 + atmp2.*(1 - atmp1);
        elseif strcmp(A_def, 'max')
            alph1 = max(atmp1, atmp2);
        elseif strcmp(A_def, 'cell')
            atmp3 = padarray(ALPH, [1, 0, 0], 0, 'both');
            alph1b = abs(diff(atmp3, 1, 1));
            alph1 = max(atmp1, atmp2);
            alph1(alph1b == 0) = 0;
        end
        
        clear atmp1 atmp2 atmp3 alph1b
        
    elseif strcmp(A_def, 'diff')
    % compute for dim 3:
        alph3 = padarray(ALPH, [0, 0, 1], 0, 'both');
        alph3 = abs(diff(alph3, 1, 3));
    % compute for dim 2:
        alph2 = padarray(ALPH, [0, 1, 0], 0, 'both');
        alph2 = abs(diff(alph2, 1, 2));
    % compute for dim 1:
        alph1 = padarray(ALPH, [1, 0, 0], 0, 'both');
        alph1 = abs(diff(alph1, 1, 1));
    end
    % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % %
    %                           Construct intensity map                       %
    % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % % %
    % Voxel edge color dominance is determined by alpha value (e.g. higher
    % alpha is dominant).
    if Cflag
        % Determine how to pick which voxel has color dominance
        if unique(ALPH) == 1
            % Luminosity dominance if alpha is homogeneous
            lumin = (max(IMG, [], 4)/2 + min(IMG, [], 4));
        else
            % Alpha if present
            lumin = ALPH;
        end
        % compute for dim 3:
        atmp1 = padarray(lumin, [0, 0, 1], 0, 'pre');
        atmp2 = padarray(lumin, [0, 0, 1], 0, 'post');
        itmp1 = padarray(IMG, [0, 0, 1, 0], 0, 'pre');
        itmp2 = padarray(IMG, [0, 0, 1, 0], 0, 'post');
        lumin3 = max(atmp1, atmp2);
        ids1 = find(~(lumin3-atmp1));
        ids2 = setdiff(1:numel(atmp1), ids1);
        clear lumin3
        
        imgS3 = zeros(size(itmp1), 'single');
        for n = 1:3
            tmp_img1 = itmp1(:, :, :, n);
            tmp_img2 = itmp2(:, :, :, n);
            tmp_comb = zeros(size(tmp_img1), 'single');
            tmp_comb(ids1) = tmp_img1(ids1);
            tmp_comb(ids2) = tmp_img2(ids2);
            imgS3(:, :, :, n) = tmp_comb;
        end
        % compute for dim 2:
        atmp1 = padarray(lumin, [0, 1, 0], 0, 'pre');
        atmp2 = padarray(lumin, [0, 1, 0], 0, 'post');
        itmp1 = padarray(IMG, [0, 1, 0, 0], 0, 'pre');
        itmp2 = padarray(IMG, [0, 1, 0, 0], 0, 'post');
        lumin2 = max(atmp1, atmp2);
        ids1 = find(~(lumin2-atmp1));
        ids2 = setdiff(1:numel(atmp1), ids1);
        clear lumin2
        
        imgS2 = zeros(size(itmp1));
        for n = 1:3
            tmp_img1 = itmp1(:, :, :, n);
            tmp_img2 = itmp2(:, :, :, n);
            tmp_comb = zeros(size(tmp_img1));
            tmp_comb(ids1) = tmp_img1(ids1);
            tmp_comb(ids2) = tmp_img2(ids2);
            imgS2(:, :, :, n) = tmp_comb;
        end
        % compute for dim 1:
        atmp1 = padarray(lumin, [1, 0, 0], 0, 'pre');
        atmp2 = padarray(lumin, [1, 0, 0], 0, 'post');
        itmp1 = padarray(IMG, [1, 0, 0, 0], 0, 'pre');
        itmp2 = padarray(IMG, [1, 0, 0, 0], 0, 'post');
        lumin1 = max(atmp1, atmp2);
        ids1 = find(~(lumin1-atmp1));
        ids2 = setdiff(1:numel(atmp1), ids1);
        clear lumin1 atmp1 atmp2
        
        imgS1 = zeros(size(itmp1));
        for n = 1:3
            tmp_img1 = itmp1(:, :, :, n);
            tmp_img2 = itmp2(:, :, :, n);
            tmp_comb = zeros(size(tmp_img1));
            tmp_comb(ids1) = tmp_img1(ids1);
            tmp_comb(ids2) = tmp_img2(ids2);
            imgS1(:, :, :, n) = tmp_comb;
        end    
        clear IMG lumin tmp_comb tmp_img1 tmp_img2 ids1 ids2 itmp1 itmp2
        
    else
        if unique(ALPH) == 1
            % Luminosity dominance if alpha is homogeneous
            lumin = IMG;
        else
            % Alpha if present
            lumin = ALPH;
        end
        % for color axes
        IMax = max(IMG(:));
        IMin = min(IMG(:));
        
        LMin = min(lumin(:));
        
        % compute for dim 3:
        atmp1 = padarray(lumin, [0, 0, 1], LMin, 'pre');
        atmp2 = padarray(lumin, [0, 0, 1], LMin, 'post');
        itmp1 = padarray(IMG, [0, 0, 1], LMin, 'pre');
        itmp2 = padarray(IMG, [0, 0, 1], LMin, 'post');
        lumin3 = max(atmp1, atmp2);
        ids1 = find(~(lumin3-atmp1));
        ids2 = setdiff(1:numel(atmp1), ids1);
        clear lumin3
        
        imgS3 = zeros(size(itmp1));
        imgS3(ids1) = itmp1(ids1);
        imgS3(ids2) = itmp2(ids2);
        % compute for dim 2:
        atmp1 = padarray(lumin, [0, 1, 0], LMin, 'pre');
        atmp2 = padarray(lumin, [0, 1, 0], LMin, 'post');
        itmp1 = padarray(IMG, [0, 1, 0], LMin, 'pre');
        itmp2 = padarray(IMG, [0, 1, 0], LMin, 'post');
        lumin2 = max(atmp1, atmp2);
        ids1 = find(~(lumin2-atmp1));
        ids2 = setdiff(1:numel(atmp1), ids1);
        clear lumin2
        
        imgS2 = zeros(size(itmp1));
        imgS2(ids1) = itmp1(ids1);
        imgS2(ids2) = itmp2(ids2);
        % compute for dim 1:
        atmp1 = padarray(lumin, [1, 0, 0], LMin, 'pre');
        atmp2 = padarray(lumin, [1, 0, 0], LMin, 'post');
        clear lumin
        
        itmp1 = padarray(IMG, [1, 0, 0], LMin, 'pre');
        itmp2 = padarray(IMG, [1, 0, 0], LMin, 'post');
        lumin1 = max(atmp1, atmp2);
        ids1 = find(~(lumin1-atmp1));
        ids2 = setdiff(1:numel(atmp1), ids1);
        clear lumin1 atmp1 atmp2
        
        imgS1 = zeros(size(itmp1));
        imgS1(ids1) = itmp1(ids1);
        imgS1(ids2) = itmp2(ids2);
        clear IMG ids1 ids2 itmp1 itmp2
        
    end
    % Flip 1&2 of C_xyz
    C_xyz(1:2) = flip(C_xyz(1:2));
    
    
    % If size is large, edgecolor is defined, but the user wants
    % texturemapping (default), warn the user and turn off the edgecolor,
    % which can't be applied to texturemap data.
    
    if I1*I2*I3 > 1e6 && Accel && ~strcmpi(patch_props.edgecolor, 'none')
       warning(['WARNING: large number of voxels with specified edgecolors detected.',...
       ' To streamline rendering, edgecolors are being removed.',...
       ' To preserve edgecoloring for volumes of this size, set the "texturemap" option to false.']);
       patch_props.edgecolor = 'none';
    end
    
    % If size is small, and edgecolor is defined, warn the user that
    % texturemapping is being turned off.
    if I1*I2*I3 < 1e6 && Accel && ~strcmpi(patch_props.edgecolor, 'none')
       warning(['WARNING: Edgecolors are defined but "texturemap" = true.',...
       ' Texturemapping will be disabled. Rendering may be slower.']);
       Accel = false;
    end
        
    % For patch rendering (texturemap = false)
    if ~Accel    
        Pane1 = patch_vals(size(imgS1), vsz, 1); 
        Pane.faces  = Pane1.faces; 
        Pane.vert   = Pane1.vert;
        clear Pane1
        Pane2 = patch_vals(size(imgS2), vsz, 2);
        Pane.faces  = [Pane.faces; Pane2.faces + size(Pane.vert, 1)];
        Pane.vert   = [Pane.vert; Pane2.vert];
        clear Pane2
        Pane3 = patch_vals(size(imgS3), vsz, 3);
        Pane.faces  = [Pane.faces; Pane3.faces + size(Pane.vert, 1)];
        Pane.vert   = [Pane.vert; Pane3.vert];
        clear Pane3
        % Offset by corner location:
        Pane.vert(:, 1) = Pane.vert(:, 1) + C_xyz(1) - vsz/2;
        Pane.vert(:, 2) = Pane.vert(:, 2) + C_xyz(2) - vsz/2;
        Pane.vert(:, 3) = Pane.vert(:, 3) + C_xyz(3) - vsz/2;
        % Get the colormap for the patches: 
        if ~Cflag
            img = [imgS1(:); imgS2(:); imgS3(:)];
            clear imgS1 imgS2 imgS3
%             imgN = (img/max(img(:)))*(size(cmpv, 1)-1) + 1;
            imgN = ((img - min(img(:)))/(max(img(:)) - min(img(:))))*(size(cmpv, 1)-1)+1;
            cvls = interp1((1:size(cmpv, 1)), cmpv, round(imgN(:)));
            clear imgN
        else
            img(:, 1) = [col(imgS1(:, :, :, 1)); col(imgS2(:, :, :, 1));...
                col(imgS3(:, :, :, 1))];
            img(:, 2) = [col(imgS1(:, :, :, 2)); col(imgS2(:, :, :, 2));...
                col(imgS3(:, :, :, 2))];
            img(:, 3) = [col(imgS1(:, :, :, 3)); col(imgS2(:, :, :, 3));...
                col(imgS3(:, :, :, 3))];
            clear imgS1 imgS2 imgS3
            cvls = img;
            clear img
        end
        % Curate the alpha map:
        alph = [alph1(:); alph2(:); alph3(:)];
        clear alph1 alph2 alph3
        alph_org = alph;        % original alpha before culling
        % Cull patches below alpha threshold
        a_shed = find(alph < a_thresh);
        Pane.faces(a_shed, :) = [];
        cvls(a_shed, :) = [];
        alph(a_shed) = [];
    end
    % Render:
    if vrender
        if ~Accel
            IMG_handle    = patch('Vertices',Pane.vert,'Faces',Pane.faces,...
                            'FaceVertexCData',cvls, 'FaceVertexAlphaData', alph(:), 'AlphaDataMapping', 'none',...
                            'FaceColor', 'flat', 'FaceAlpha', 'flat', 'edgecolor', patch_props.edgecolor,...
                            'DiffuseStrength', patch_props.DiffuseStrength,...
                            'backfacelighting', patch_props.backfacelighting,...
                            'ambientstrength', patch_props.ambientstrength,...
                            'FaceLighting', patch_props.FaceLighting,...
                            'SpecularStrength', patch_props.SpecularStrength,...
                            'SpecularExponent', patch_props.SpecularExponent,...
                            'SpecularColorReflectance', patch_props.SpecularColorReflectance);
        else
            IMG_handle       = VRender(imgS1, imgS2, imgS3, alph1, alph2, alph3, a_thresh, vsz, C_xyz, patch_props);
        end
        
        if bounding_box    
            Add_bounding_box(C_xyz, vsz, [I1, I2, I3]);
        end
        if ~Cflag
            % Set axis properties so that "colobar" uses proper map with
            % proper scaling
            set(gca, 'Colormap', cmpv, 'CLim', [IMin, IMax]);
        end
        
        if set_view
            set(gca, 'color', 'k');
            axis equal
            camproj perspective
            view([45, 30]);
        end
    
    else
        if ~Accel
            IMG_handle    = [];
        else
            IMG_handle       = [];
        end
    end
    %%
    VOXEL_object.VOXEL_object           = true;                 % Type of object
    VOXEL_object.isRGB                  = Cflag;                % is RGB?
    
    if ~Accel
        VOXEL_object.vert                   = Pane.vert;            % vertices
        VOXEL_object.faces                  = Pane.faces;           % faces
        VOXEL_object.cvls                   = cvls;                 % Color values
        VOXEL_object.alph                   = alph(:);              % Alpha
        VOXEL_object.alph_org               = alph_org(:);          % Original alpha prior to culling
        VOXEL_object.a_thresh               = a_thresh;             % Threshold alpha values
        VOXEL_object.a_shed                 = a_shed;               % Indices shed from alpha
        VOXEL_object.render_patches         = size(alph_org, 1) - length(a_shed);    % Number of rendered patch
        VOXEL_object.render_voxels          = length(find(ALPH > a_thresh));         % Number of rendered voxels (including within cell volumes)
                     % Bounding box boolean
    else
        VOXEL_object.imgS1                  = imgS1;
        VOXEL_object.imgS2                  = imgS2;
        VOXEL_object.imgS3                  = imgS3;        
        VOXEL_object.alph1                  = alph1;
        VOXEL_object.alph2                  = alph2;
        VOXEL_object.alph3                  = alph3;
        VOXEL_object.a_thresh               = a_thresh;
        VOXEL_object.render_voxels          = I1*I2*I3;
    end
    
    if ~Cflag
        VOXEL_object.IMin                   = IMin;
        VOXEL_object.IMax                   = IMax;
    end
    
    VOXEL_object.cmpv                   = cmpv;
    VOXEL_object.voxel_size             = vsz;
    VOXEL_object.corner_xyz             = C_xyz; 
    VOXEL_object.dim1                   = I1;
    VOXEL_object.dim2                   = I2;
    VOXEL_object.dim3                   = I3;
    VOXEL_object.patch_props            = patch_props;                           % Patch properties
    VOXEL_object.bounding_box           = bounding_box;     
    VOXEL_object.texturemapped          = Accel;
else
    
    if IN_req.texturemapped 
        IMG_handle    = VRender(INreq.imgS1, INreq.imgS2, INreq.imgS3, INreq.alph1, INreq.alph2, INreq.alph3, INreq.a_thresh, INreq.voxel_size, INreq.corner_xyz, INreq.patch_props);
        colormap(INreq.cmpv);
    else
        % Call patch
        IMG_handle    = patch('Vertices',IN_req.vert,'Faces',IN_req.faces,...
                        'FaceVertexCData',IN_req.cvls, 'FaceVertexAlphaData', IN_req.alph, 'AlphaDataMapping', 'none',...
                        'FaceColor', 'flat', 'FaceAlpha', 'flat', 'edgecolor', IN_req.patch_props.edgecolor,...
                        'DiffuseStrength', IN_req.patch_props.DiffuseStrength,...
                        'backfacelighting', IN_req.patch_props.backfacelighting,...
                        'ambientstrength', IN_req.patch_props.ambientstrength,...
                        'FaceLighting', IN_req.patch_props.FaceLighting,...
                        'SpecularStrength', IN_req.patch_props.SpecularStrength,...
                        'SpecularExponent', IN_req.patch_props.SpecularExponent,...
                        'SpecularColorReflectance', IN_req.patch_props.SpecularColorReflectance);
    end
                
    if IN_req.bounding_box    
        Add_bounding_box(IN_req.corner_xyz, IN_req.voxel_size, [IN_req.dim1, IN_req.dim2, IN_req.dim3]);
    end
    
    if ~IN_req.isRGB
        % Set axis properties so that "colobar" uses proper map with
        % proper scaling
        set(gca, 'Colormap', IN_req.cmpv, 'CLim', [IN_req.IMin, IN_req.IMax]);
    end
    
    if set_view
        set(gca, 'color', 'k');
        axis equal
        camproj perspective
        view([45, 30]);
    end
        
    % Export VOXEL_object (again)
    VOXEL_object = IN_req;
                
end
end
%%
% patch_vals
% - Create set of patch panes with pixels having specified alphas and
% colormaps. (Multi-pane version of patch_alpha_im. Vectorized / slightly
% faster, can create sets without a loop.)
function Pane = patch_vals(img_size, pxEdge, plane_dim)
    M = img_size(1);
    N = img_size(2);
    O = img_size(3);
    M2 = M+1;
    N2 = N+1;
    O2 = O+1;
    if plane_dim == 3
        [X, Y, Z] = meshgrid((0:N)*pxEdge, (0:M)*pxEdge, (0:O-1)*pxEdge);
        Pane.vert = [X(:), Y(:), Z(:)];
        faces = [(1:M)', (2:M2)', (2:M2)'+M2, (1:M)'+M2];
        faces = faces + permute(M2*(0:N2-2)', [3, 2, 1]);
        faces = permute(faces, [1, 3, 2]);
        faces = reshape(faces, [size(faces, 1)*size(faces, 2), size(faces, 3)]);
        faces = faces + permute((0:O-1)*M2*N2, [1, 3, 2]);
        Pane.faces = reshape(permute(faces, [1, 3, 2]), [size(faces, 1)*size(faces, 3), size(faces, 2)]);
    elseif plane_dim == 1
        [X, Y, Z] = meshgrid((0:N)*pxEdge, (0:M-1)*pxEdge, (0:O)*pxEdge);
        M2 = M;
        Pane.vert = [X(:), Y(:), Z(:)];
        faces = [(1:M2)', (M2+1:2*M2)', (M2+1:2*M2)'+M2*N2, (1:M2)' + M2*N2];
        faces = faces + permute((0:M2:(N2-2)*M2)', [3, 2, 1]);
        faces = permute(faces, [1, 3, 2]);
        faces = reshape(faces, [size(faces, 1)*size(faces, 2), size(faces, 3)]);
        faces = faces + permute((0:M2*N2:N2*M2*(O2-2))', [3, 2, 1]);
        faces = permute(faces, [1, 3, 2]);
        faces = reshape(faces, [size(faces, 1)*size(faces, 2), size(faces, 3)]);
        Pane.faces = faces; 
    elseif plane_dim == 2
        [X, Y, Z] = meshgrid((0:N-1)*pxEdge, (0:M)*pxEdge, (0:O)*pxEdge);
        N2 = N;
        Pane.vert = [X(:), Y(:), Z(:)];
        faces = [(1:M)', (2:M2)', (2:M2)'+M2*N2, (1:M)' + M2*N2];
        faces = faces + permute((0:M2:(N2-1)*M2)', [3, 2, 1]);
        faces = permute(faces, [1, 3, 2]);
        faces = reshape(faces, [size(faces, 1)*size(faces, 2), size(faces, 3)]);
        faces = faces + permute((0:M2*N2:N2*M2*(O2-2))', [3, 2, 1]);
        faces = permute(faces, [1, 3, 2]);
        faces = reshape(faces, [size(faces, 1)*size(faces, 2), size(faces, 3)]);
        Pane.faces = faces;
    end
end
%% col()
% Columnizes any input
function [out] = col(in)
    out = in(:);
end
%% Add_bounding_box
function Add_bounding_box(C_xyz, px, img_size)
    xlo = C_xyz(1) - px/2;
    xhi = xlo + px*img_size(2);
    ylo = C_xyz(2) - px/2;
    yhi = ylo + px*img_size(1);
    zlo = C_xyz(3) - px/2;
    zhi = zlo + px*img_size(3);
    
    edge_col = [0.3, 0.3, 0.6];
    hold on;
    plot3([xlo, xhi], [ylo, ylo], [zlo, zlo], 'color', edge_col);
    plot3([xlo, xhi], [yhi, yhi], [zlo, zlo], 'color', edge_col);
    plot3([xlo, xhi], [ylo, ylo], [zhi, zhi], 'color', edge_col);
    plot3([xlo, xhi], [yhi, yhi], [zhi, zhi], 'color', edge_col);
    
    plot3([xlo, xlo], [ylo, yhi], [zlo, zlo], 'color', edge_col);
    plot3([xhi, xhi], [ylo, yhi], [zlo, zlo], 'color', edge_col);
    plot3([xlo, xlo], [ylo, yhi], [zhi, zhi], 'color', edge_col);
    plot3([xhi, xhi], [ylo, yhi], [zhi, zhi], 'color', edge_col);
    
    plot3([xlo, xlo], [ylo, ylo], [zlo, zhi], 'color', edge_col);
    plot3([xhi, xhi], [ylo, ylo], [zlo, zhi], 'color', edge_col);
    plot3([xlo, xlo], [yhi, yhi], [zlo, zhi], 'color', edge_col);
    plot3([xhi, xhi], [yhi, yhi], [zlo, zhi], 'color', edge_col);
    hold off;
end
%% Render using texturemapping
function s_handles = VRender(imgS1, imgS2, imgS3, alph1, alph2, alph3, a_thresh, vsz, C_xyz, patch_props)
    % udpate for alpha threshold
    alph1(alph1 < a_thresh) = 0;
    alph2(alph2 < a_thresh) = 0;
    alph3(alph3 < a_thresh) = 0;
    % Get original image size:
    [I1, I2, I3, I4] = size(imgS1);
    I1 = I1 - 1;
    if I4 > 1
        Cflag = true;
    else
        Cflag = false;
    end
    
    % Specify voxel centers:
    y1_D = (0:I1)*vsz + C_xyz(1) - vsz/2;
    x1_D = (0:I2)*vsz + C_xyz(2) - vsz/2;
    z1_D = (0:I3)*vsz + C_xyz(3) - vsz/2;
    
    % Set up handles
    s_handles = gobjects(I1 + I2 + I3 + 3, 1);
    
    % Generate texturemap surfaces:
    ii = 1;
    
    % X/Z plane:
    do_planes = squeeze(sum(alph1, [2, 3]));
    alph1(alph1 == 0) = nan;
    for n = 1:I1 + 1
        dxp = [x1_D(1), x1_D(end)];
        dyp = [0, 0];
        dzp = [z1_D(1), z1_D(1); z1_D(end), z1_D(end)];
        % visible voxel check
        if do_planes(n) > 0
            if Cflag
                s_handles(ii) = surface(dxp, dyp + y1_D(n), dzp, permute(imgS1(n, :, :, :), [3, 2, 4, 1]),...
                    'alphadata', squeeze(alph1(n, :, :))', 'AlphaDataMapping', 'none',...
                    'FaceColor', 'texturemap', 'FaceAlpha', 'texturemap',...
                    'DiffuseStrength', patch_props.DiffuseStrength,...
                    'backfacelighting', patch_props.backfacelighting,...
                    'ambientstrength', patch_props.ambientstrength,...
                    'FaceLighting', patch_props.FaceLighting,...
                    'SpecularStrength', patch_props.SpecularStrength,...
                    'SpecularExponent', patch_props.SpecularExponent,...
                    'SpecularColorReflectance', patch_props.SpecularColorReflectance,...
                    'edgecolor', 'none');  
            else
                s_handles(ii) = surface(dxp, dyp + y1_D(n), dzp, squeeze(imgS1(n, :, :))',...
                    'alphadata', squeeze(alph1(n, :, :))', 'AlphaDataMapping', 'none',...
                    'FaceColor', 'texturemap', 'FaceAlpha', 'texturemap',...
                    'DiffuseStrength', patch_props.DiffuseStrength,...
                    'backfacelighting', patch_props.backfacelighting,...
                    'ambientstrength', patch_props.ambientstrength,...
                    'FaceLighting', patch_props.FaceLighting,...
                    'SpecularStrength', patch_props.SpecularStrength,...
                    'SpecularExponent', patch_props.SpecularExponent,...
                    'SpecularColorReflectance', patch_props.SpecularColorReflectance,...
                    'edgecolor', 'none');        
            end
        end
        ii = ii + 1;
    end
    % Y/Z
    do_planes = squeeze(sum(alph2, [1, 3]));
    alph2(alph2 == 0) = nan;
    for n = 1:I2 + 1
        dxp = [0, 0];
        dyp = [y1_D(1), y1_D(end)];
        dzp = [z1_D(1), z1_D(end); z1_D(1), z1_D(end)];
        % visible voxel check
        if do_planes(n) > 0
            if Cflag
                s_handles(ii) = surface(dxp + x1_D(n), dyp, dzp, squeeze(imgS2(:, n, :, :)),...
                    'alphadata', squeeze(alph2(:, n, :)), 'AlphaDataMapping', 'none',...
                    'FaceColor', 'texturemap', 'FaceAlpha', 'texturemap',...
                    'DiffuseStrength', patch_props.DiffuseStrength,...
                    'backfacelighting', patch_props.backfacelighting,...
                    'ambientstrength', patch_props.ambientstrength,...
                    'FaceLighting', patch_props.FaceLighting,...
                    'SpecularStrength', patch_props.SpecularStrength,...
                    'SpecularExponent', patch_props.SpecularExponent,...
                    'SpecularColorReflectance', patch_props.SpecularColorReflectance,...
                    'edgecolor', 'none');   
            else
                s_handles(ii) = surface(dxp + x1_D(n), dyp, dzp, squeeze(imgS2(:, n, :)),...
                    'alphadata', squeeze(alph2(:, n, :)), 'AlphaDataMapping', 'none',...
                    'FaceColor', 'texturemap', 'FaceAlpha', 'texturemap',...
                    'DiffuseStrength', patch_props.DiffuseStrength,...
                    'backfacelighting', patch_props.backfacelighting,...
                    'ambientstrength', patch_props.ambientstrength,...
                    'FaceLighting', patch_props.FaceLighting,...
                    'SpecularStrength', patch_props.SpecularStrength,...
                    'SpecularExponent', patch_props.SpecularExponent,...
                    'SpecularColorReflectance', patch_props.SpecularColorReflectance,...
                    'edgecolor', 'none');     
            end
        end
        ii = ii + 1;
    end
    % X/Y
    do_planes = squeeze(sum(alph3, [1, 2]));
    for n = 1:I3 + 1
        alph3(alph3 == 0) = nan;
        dxp = [x1_D(1), x1_D(end)];
        dyp = [y1_D(1), y1_D(end)];
        dzp = zeros(2);
        % visible voxel check
        if do_planes(n) > 0
            if Cflag
                s_handles(ii) = surface(dxp, dyp, dzp + z1_D(n), squeeze(imgS3(:, :, n, :)),...
                    'alphadata', alph3(:, :, n), 'AlphaDataMapping', 'none',...
                    'FaceColor', 'texturemap', 'FaceAlpha', 'texturemap',...
                    'DiffuseStrength', patch_props.DiffuseStrength,...
                    'backfacelighting', patch_props.backfacelighting,...
                    'ambientstrength', patch_props.ambientstrength,...
                    'FaceLighting', patch_props.FaceLighting,...
                    'SpecularStrength', patch_props.SpecularStrength,...
                    'SpecularExponent', patch_props.SpecularExponent,...
                    'SpecularColorReflectance', patch_props.SpecularColorReflectance,...
                    'edgecolor', 'none');              
            else
                s_handles(ii) = surface(dxp, dyp, dzp + z1_D(n), (imgS3(:, :, n)),...
                    'alphadata', alph3(:, :, n), 'AlphaDataMapping', 'none',...
                    'FaceColor', 'texturemap', 'FaceAlpha', 'texturemap',...
                    'DiffuseStrength', patch_props.DiffuseStrength,...
                    'backfacelighting', patch_props.backfacelighting,...
                    'ambientstrength', patch_props.ambientstrength,...
                    'FaceLighting', patch_props.FaceLighting,...
                    'SpecularStrength', patch_props.SpecularStrength,...
                    'SpecularExponent', patch_props.SpecularExponent,...
                    'SpecularColorReflectance', patch_props.SpecularColorReflectance,...
                    'edgecolor', 'none');  
            end
        end
        ii = ii + 1;
    end
end
