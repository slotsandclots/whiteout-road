"""Run inside Unreal (needs PythonScriptPlugin): imports the vehicles in _blender/import that have a vehicle.json (bake.py writes it), or only the ones named:
import_vehicle.py ambulance hearse
A folder with a tree.json (snow_trees.py writes it) holds trees in three weights.
The material is named M_Veh_CarPaint with a BaseColor parameter, because that is what the game looks for when it paints a vehicle."""
import json, os, sys, unreal
IMPORT = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import'))
P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary


def task(name, options=None):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, name); t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); a = lib.load_asset(DST + '/' + os.path.splitext(name)[0])
    if not a: raise RuntimeError('VEHICLE import failed: ' + name)
    return a


def fresh(name, cls, factory):
    p = DST + '/' + name; a = lib.load_asset(p) if lib.does_asset_exist(p) else None
    return a or tools.create_asset(name, DST, cls, factory)


def new_material(name):
    m = fresh(name, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m); return m


def paint():
    m = new_material('M_Veh_CarPaint'); ex = lambda c, x, y: mel.create_material_expression(m, c, x, y)
    def tex(name, k, y, kind): e = ex(unreal.MaterialExpressionTextureSampleParameter2D, -1100, y); e.set_editor_property('parameter_name', name); e.set_editor_property('texture', lib.load_asset('%s/T_%s_%s' % (DST, next(iter(SETS)), k))); e.set_editor_property('sampler_type', kind); return e
    d, n, o = tex('Color', 'D', 0, S.SAMPLERTYPE_COLOR), tex('Normal', 'N', 300, S.SAMPLERTYPE_NORMAL), tex('ORM', 'ORM', 600, S.SAMPLERTYPE_MASKS)
    b = ex(unreal.MaterialExpressionVectorParameter, -1100, -250); b.set_editor_property('parameter_name', 'BaseColor'); b.set_editor_property('default_value', unreal.LinearColor(*INFO['paint'], 1))
    # the baked paint keeps its light and dark spots, whatever colour goes on: its brightness over that of the colour it was baked with
    g = ex(unreal.MaterialExpressionDesaturation, -800, 0); one = ex(unreal.MaterialExpressionConstant, -950, 120); one.set_editor_property('r', 1.0); mel.connect_material_expressions(d, 'RGB', g, ''); mel.connect_material_expressions(one, '', g, 'Fraction')
    v = ex(unreal.MaterialExpressionDivide, -650, 0); mel.connect_material_expressions(g, '', v, 'A')
    w = ex(unreal.MaterialExpressionScalarParameter, -800, 120); w.set_editor_property('parameter_name', 'PaintLuma'); w.set_editor_property('default_value', .19); mel.connect_material_expressions(w, '', v, 'B')
    u = ex(unreal.MaterialExpressionMultiply, -500, -150); mel.connect_material_expressions(b, '', u, 'A'); mel.connect_material_expressions(v, '', u, 'B')
    l = ex(unreal.MaterialExpressionLinearInterpolate, -300, 0); mel.connect_material_expressions(d, 'RGB', l, 'A'); mel.connect_material_expressions(u, '', l, 'B'); mel.connect_material_expressions(o, 'R', l, 'Alpha')
    mel.connect_material_property(l, '', P.MP_BASE_COLOR); mel.connect_material_property(n, 'RGB', P.MP_NORMAL); mel.connect_material_property(o, 'G', P.MP_ROUGHNESS); mel.connect_material_property(o, 'B', P.MP_METALLIC)
    m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


def plain(name, col, rough, glow=0, opacity=None, switch=False):
    m = new_material(name); m.set_editor_property('two_sided', opacity is not None)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(*col, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR)
    def num(v, y, prop): e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y); e.set_editor_property('r', v); mel.connect_material_property(e, '', prop)
    num(rough, 200, P.MP_ROUGHNESS)
    if opacity is not None: m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); num(opacity, 300, P.MP_OPACITY)
    if glow or switch:        # the scalar `Glow` turns it on
        k = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 400); k.set_editor_property('parameter_name', 'Glow'); k.set_editor_property('default_value', glow); u = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 300)
        mel.connect_material_expressions(c, '', u, 'A'); mel.connect_material_expressions(k, '', u, 'B'); mel.connect_material_property(u, '', P.MP_EMISSIVE_COLOR)
    m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


GAMESNOW = '/Game/Fab/Megascans/Surfaces/Fresh_Snow_ugkieimdy/Low/ugkieimdy_tier_3/Materials/MI_ugkieimdy'        # the snow on the game's own ground


def mesh_options():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    d = o.static_mesh_import_data; d.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property('combine_meshes', True); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('generate_lightmap_u_vs', False)
    d.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE); return o


def pictures(names):
    for s in names:
        for k, comp in (('D', C.TC_DEFAULT), ('N', C.TC_NORMALMAP)):
            x = task('T_%s_%s.png' % (s, k)); x.set_editor_property('srgb', k == 'D'); x.set_editor_property('compression_settings', comp); x.set_editor_property('flip_green_channel', k == 'N'); lib.save_loaded_asset(x)


# X down the wind of the model. Vertex colour: red how loose, green a number per branch. It leans and comes back, never past upright.
SWAY = '''float slow = 0.5 + 0.5 * sin(T * 1.25 + G * 2.2 + (W.x + W.y) * 0.0021);
float fast = sin(T * 9.0 + G * 31.0) * 0.6 + sin(T * 14.3 + G * 57.0) * 0.4;
return Sway * R * float3(2.0 + 9.0 * slow + 1.3 * fast, 0.8 * fast, -1.8 * slow + 1.4 * fast);'''


def foliage(name, pic):
    m = new_material(name); ex = lambda c, x, y: mel.create_material_expression(m, c, x, y); link = mel.connect_material_expressions
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('two_sided', True); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property('opacity_mask_clip_value', .38)
    def tex(k, y, kind): e = ex(unreal.MaterialExpressionTextureSample, -1100, y); e.set_editor_property('texture', lib.load_asset('%s/T_%s_%s' % (DST, pic, k))); e.set_editor_property('sampler_type', kind); return e
    d, n = tex('D', 0, S.SAMPLERTYPE_COLOR), tex('N', 300, S.SAMPLERTYPE_NORMAL); v = ex(unreal.MaterialExpressionVertexColor, -1100, 600)
    lit = ex(unreal.MaterialExpressionMultiply, -700, 0); link(d, 'RGB', lit, 'A'); link(v, 'B', lit, 'B'); mel.connect_material_property(lit, '', P.MP_BASE_COLOR); mel.connect_material_property(d, 'A', P.MP_OPACITY_MASK); mel.connect_material_property(n, 'RGB', P.MP_NORMAL)
    through = ex(unreal.MaterialExpressionMultiply, -500, 120); part = ex(unreal.MaterialExpressionConstant, -700, 160); part.set_editor_property('r', .22); link(lit, '', through, 'A'); link(part, '', through, 'B'); mel.connect_material_property(through, '', P.MP_SUBSURFACE_COLOR)
    for val, y, prop in ((.86, 220, P.MP_ROUGHNESS), (.25, 280, P.MP_SPECULAR)): e = ex(unreal.MaterialExpressionConstant, -300, y); e.set_editor_property('r', val); mel.connect_material_property(e, '', prop)
    c = ex(unreal.MaterialExpressionCustom, -700, 600); c.set_editor_property('code', SWAY); c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); L = []
    for k in ('R', 'G', 'T', 'Sway', 'W'): i = unreal.CustomInput(); i.set_editor_property('input_name', k); L.append(i)
    c.set_editor_property('inputs', L); link(v, 'R', c, 'R'); link(v, 'G', c, 'G'); link(ex(unreal.MaterialExpressionTime, -1000, 800), '', c, 'T')
    w = ex(unreal.MaterialExpressionScalarParameter, -1000, 880); w.set_editor_property('parameter_name', 'Sway'); w.set_editor_property('default_value', .6); link(w, '', c, 'Sway'); link(ex(unreal.MaterialExpressionObjectPositionWS, -1000, 960), '', c, 'W')
    t = ex(unreal.MaterialExpressionTransform, -450, 600); t.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL); t.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); link(c, '', t, ''); mel.connect_material_property(t, '', P.MP_WORLD_POSITION_OFFSET)
    mel.recompile_material(m); lib.save_loaded_asset(m); return m


def trees(name):
    global SRC, DST
    SRC = os.path.join(IMPORT, name); info = json.load(open(os.path.join(SRC, 'tree.json'))); DST = info['folder']; pictures(info['pictures']); own = {'M_' + k: foliage('M_' + k, k) for k in info['pictures']}; sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    def one(f):
        mesh = task(f + '.fbx', mesh_options())
        for i, x in enumerate(mesh.get_editor_property('static_materials')): mesh.set_material(i, own[str(x.get_editor_property('material_slot_name'))])
        n = mesh.get_editor_property('nanite_settings'); n.set_editor_property('enabled', False); mesh.set_editor_property('nanite_settings', n); return mesh
    for t in info['trees']:
        mesh = one(t); sub.remove_lods(mesh)
        for i in (1, 2):        # each weight comes as a mesh of its own, goes into the tree and is thrown away
            far = one('%s_LOD%d' % (t, i)); got = sub.set_lod_from_static_mesh(mesh, i, far, 0, i == 1)
            if got != i: raise RuntimeError('TREE %s has no weight %d (%s)' % (t, i, got))
            lib.save_loaded_asset(mesh); lib.delete_asset(far.get_path_name().split('.')[0])
        if not sub.set_lod_screen_sizes(mesh, info['sizes']): unreal.log_warning('TREE %s keeps its own far distances' % t)
        lib.save_loaded_asset(mesh); b = mesh.get_bounding_box(); unreal.log('TREE %s weights %d, materials %s, min %s max %s' % (t, sub.get_lod_count(mesh), [str(x.get_editor_property('material_slot_name')) for x in mesh.get_editor_property('static_materials')], b.min, b.max))


LAMPS = ('cb_radio',)        # props with a lamp that a scene switches


def bring(name):
    global SRC, DST, INFO, SETS
    SRC = os.path.join(IMPORT, name); INFO = json.load(open(os.path.join(SRC, 'vehicle.json'))); DST = INFO['folder']; SETS = INFO['sets']; tag = 'M_%s_' % DST.split('/')[-1]
    for s in SETS:
        for k, comp in (('D', C.TC_DEFAULT), ('N', C.TC_NORMALMAP), ('ORM', C.TC_MASKS)):
            x = task('T_%s_%s.png' % (s, k)); x.set_editor_property('srgb', k == 'D'); x.set_editor_property('compression_settings', comp); x.set_editor_property('flip_green_channel', k == 'N'); lib.save_loaded_asset(x)      # Blender writes OpenGL normals
    parent = paint(); own = {}
    for s, luma in SETS.items():
        i = fresh('MI_' + s, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i, parent)
        for par, k in (('Color', 'D'), ('Normal', 'N'), ('ORM', 'ORM')): mel.set_material_instance_texture_parameter_value(i, par, lib.load_asset('%s/T_%s_%s' % (DST, s, k)))
        mel.set_material_instance_scalar_parameter_value(i, 'PaintLuma', luma); lib.save_loaded_asset(i); own['M_' + s] = i
    own['M_glass'] = plain(tag + 'Glass', (.30, .34, .35), .05, 0, .16); own['M_headglass'] = plain(tag + 'HeadGlass', (.55, .56, .55), .06, 0, .22); own['M_lens'] = plain(tag + 'Lens', (.80, .74, .62), .12, .15); own['M_lamplit'] = plain(tag + 'LampLit', (1, .80, .50), .3, 6); own['M_reverse'] = plain(tag + 'Reverse', (.60, .60, .58), .15)
    own['M_amber'] = plain(tag + 'Amber', (.80, .26, .02), .15, .8); own['M_lampred'] = plain(tag + 'Red', (.50, .012, .008), .15, .3)
    if name in LAMPS: own['lamp'] = plain(tag + 'Lamp', (.55, .022, .010), .15, 0, None, True)
    own['M_snow'] = plain(tag + 'Snow', (.74, .78, .84), .80); own['M_ice'] = plain(tag + 'Ice', (.62, .72, .78), .08, 0, .45)
    if INFO.get('gamesnow') and lib.does_asset_exist(GAMESNOW): own['M_snow'] = lib.load_asset(GAMESNOW)

    for name in INFO['meshes']:
        mesh = task(name + '.fbx', mesh_options()); clear = INFO.get('gamesnow', False)        # the scanned snow was not made for Nanite
        for i, x in enumerate(mesh.get_editor_property('static_materials')):
            slot = str(x.get_editor_property('material_slot_name')); clear |= slot in ('M_glass', 'M_headglass', 'M_ice')
            if slot in own: mesh.set_material(i, own[slot])
            else: unreal.log_warning('VEHICLE no material for slot ' + slot)
        if not clear:        # Nanite does not draw see-through parts
            n = mesh.get_editor_property('nanite_settings'); n.set_editor_property('enabled', True); mesh.set_editor_property('nanite_settings', n)
        if INFO.get('gamesnow'):        # lighter from afar
            q = unreal.StaticMeshReductionOptions(); q.auto_compute_lod_screen_size = False; q.reduction_settings = [unreal.StaticMeshReductionSettings(p, z) for p, z in ((1, 1), (.35, .30), (.10, .10))]; unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(mesh, q)
        lib.save_loaded_asset(mesh); b = mesh.get_bounding_box(); unreal.log('VEHICLE %s min %s max %s' % (name, b.min, b.max))


def kind(d): return next((k for k in ('vehicle', 'tree') if os.path.exists(os.path.join(IMPORT, d, k + '.json'))), None)


for v in sys.argv[1:] or sorted(d for d in os.listdir(IMPORT) if kind(d)):
    trees(v) if kind(v) == 'tree' else bring(v); unreal.log('VEHICLE %s done' % v)
