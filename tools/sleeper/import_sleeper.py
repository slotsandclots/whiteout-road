"""Run inside Unreal (needs PythonScriptPlugin), after copying out/the_sleeper/ to _blender/import/the_sleeper/ next to the project.
Imports the meshes and textures to /Game/Own/TheSleeper and makes one material per texture set. Written after tools/vehicles/import_vehicle.py, NOT RUN YET.
The eye's material has a scalar `Glow`: 0.3 is a faint light of its own, 0 none."""
import json, os, unreal
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import', 'the_sleeper'))
INFO = json.load(open(os.path.join(SRC, 'sleeper.json'))); DST = INFO['folder']
P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings; tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary


def task(name, options=None):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, name); t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); a = lib.load_asset(DST + '/' + os.path.splitext(name)[0])
    if not a: raise RuntimeError('SLEEPER import failed: ' + name)
    return a


def picture(name, k):
    x = task('T_Sleeper_%s_%s.png' % (name, k)); colour = k == 'D' and name != 'Skin'; x.set_editor_property('srgb', colour); x.set_editor_property('compression_settings', {'D': C.TC_DEFAULT if colour else C.TC_MASKS, 'N': C.TC_NORMALMAP, 'ORM': C.TC_MASKS}[k]); x.set_editor_property('flip_green_channel', k == 'N'); lib.save_loaded_asset(x); return x        # Blender writes OpenGL normals


def material(st):
    pic = {k: picture(st, k) for k in ('D', 'N', 'ORM')}
    p = DST + '/M_Sleeper_' + st; m = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset('M_Sleeper_' + st, DST, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
    def tex(k, y, kind): e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -800, y); e.set_editor_property('texture', pic[k]); e.set_editor_property('sampler_type', kind); return e
    d, n, o = tex('D', 0, S.SAMPLERTYPE_COLOR), tex('N', 300, S.SAMPLERTYPE_NORMAL), tex('ORM', 600, S.SAMPLERTYPE_MASKS)
    if INFO['repeat'][st]:        # the fine skin repeats over it wherever there is no snow (red of ORM): colour x 2 x grey, normal + its slope
        at = _with(m, unreal.MaterialExpressionTextureCoordinate, -1300, 900, dict(u_tiling=INFO['repeat'][st], v_tiling=INFO['repeat'][st])); link = mel.connect_material_expressions
        fd = _with(m, unreal.MaterialExpressionTextureSample, -1100, 900, dict(texture=SKIN['D'], sampler_type=S.SAMPLERTYPE_MASKS)); fn = _with(m, unreal.MaterialExpressionTextureSample, -1100, 1200, dict(texture=SKIN['N'], sampler_type=S.SAMPLERTYPE_NORMAL)); link(at, '', fd, 'UVs'); link(at, '', fn, 'UVs')
        two = _with(m, unreal.MaterialExpressionMultiply, -900, 900, dict(const_b=2.)); link(fd, 'R', two, 'A'); grey = _with(m, unreal.MaterialExpressionLinearInterpolate, -700, 900, dict(const_a=1.)); link(two, '', grey, 'B'); link(o, 'R', grey, 'Alpha'); col = _with(m, unreal.MaterialExpressionMultiply, -500, 0, {}); link(d, 'RGB', col, 'A'); link(grey, '', col, 'B')
        flat = _with(m, unreal.MaterialExpressionConstant3Vector, -1100, 1450, dict(constant=unreal.LinearColor(1, 1, 0, 1))); a = _with(m, unreal.MaterialExpressionMultiply, -900, 1200, {}); link(fn, 'RGB', a, 'A'); link(flat, '', a, 'B'); b = _with(m, unreal.MaterialExpressionMultiply, -700, 1200, {}); link(a, '', b, 'A'); link(o, 'R', b, 'B'); nor = _with(m, unreal.MaterialExpressionAdd, -500, 300, {}); link(n, 'RGB', nor, 'A'); link(b, '', nor, 'B')
        mel.connect_material_property(col, '', P.MP_BASE_COLOR); mel.connect_material_property(nor, '', P.MP_NORMAL)
    else: mel.connect_material_property(d, 'RGB', P.MP_BASE_COLOR); mel.connect_material_property(n, 'RGB', P.MP_NORMAL)
    mel.connect_material_property(o, 'G', P.MP_ROUGHNESS)
    if st == 'EyeBall':
        g = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 200); g.set_editor_property('parameter_name', 'Glow'); g.set_editor_property('default_value', .3); u = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 150)
        mel.connect_material_expressions(d, 'RGB', u, 'A'); mel.connect_material_expressions(g, '', u, 'B'); mel.connect_material_property(u, '', P.MP_EMISSIVE_COLOR)
    m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


def _with(m, kind, x, y, props):
    e = mel.create_material_expression(m, kind, x, y); [e.set_editor_property(k, v) for k, v in props.items()]; return e


def options():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; d = o.static_mesh_import_data
    d.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property('combine_meshes', True); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('generate_lightmap_u_vs', False); return o


def ice():
    p = DST + '/M_Sleeper_Ice'; m = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset('M_Sleeper_Ice', DST, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(.46, .60, .68, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR); r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); r.set_editor_property('r', .12); mel.connect_material_property(r, '', P.MP_ROUGHNESS)
    m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


SKIN = {k: picture('Skin', k) for k in 'DN'}; own = {st: material(st) for st in INFO['sets']}; frozen = ice()
for name, part in INFO['meshes'].items():
    mesh = task('SM_Sleeper_%s.fbx' % name, options()); [mesh.set_material(i, frozen if 'Ice' in str(x.get_editor_property('material_slot_name')) else own[part['set']]) for i, x in enumerate(mesh.get_editor_property('static_materials'))]; n = mesh.get_editor_property('nanite_settings'); n.set_editor_property('enabled', True); mesh.set_editor_property('nanite_settings', n); lib.save_loaded_asset(mesh)
    b = mesh.get_bounding_box(); unreal.log('SLEEPER %s min %s max %s' % (name, b.min, b.max))
# what glows between its hands: only gives off light. `Glow` 0 while it sleeps
p = DST + '/M_Sleeper_Glow'; m = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset('M_Sleeper_Glow', DST, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0); c.set_editor_property('constant', unreal.LinearColor(*INFO['glow']['color'], 1)); g = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 200); g.set_editor_property('parameter_name', 'Glow'); g.set_editor_property('default_value', 2.4)
u = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 100); mel.connect_material_expressions(c, '', u, 'A'); mel.connect_material_expressions(g, '', u, 'B'); mel.connect_material_property(u, '', P.MP_EMISSIVE_COLOR); mel.recompile_material(m); lib.save_loaded_asset(m)
mesh = task('SM_Sleeper_Glow.fbx', options()); mesh.set_material(0, m); lib.save_loaded_asset(mesh)
unreal.log('SLEEPER done')
