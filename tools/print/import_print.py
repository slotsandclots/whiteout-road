"""Run inside Unreal (PythonScriptPlugin): brings signs, papers and wall writing from _blender/import/print into /Game/Own/Print.
UnrealEditor-Cmd WhiteoutRoad.uproject -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="<path>/import_print.py [ids]"   Every line it prints starts with PRINT.
With ids only those pieces come in, for a first look. The import folder is left where it is."""
import json, os, sys, unreal
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import', 'print'))
J = json.load(open(os.path.join(SRC, 'print.json'))); DST = J['folder']; ONLY = set(sys.argv[1:])
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings
say = lambda t: unreal.log('PRINT ' + t); bad = 0
def fault(t): global bad; bad += 1; unreal.log_error('PRINT ' + t)
def bring(file, options=None):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, file); t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); return lib.load_asset(DST + '/' + os.path.splitext(file)[0])

models = {n: m for n, m in J['models'].items() if not ONLY or n[6:] in ONLY}
if not models: fault('nothing to bring in: ' + ' '.join(ONLY))
want = {s for m in models.values() for s in m['slots']}; tex = {}
for n in sorted(want):
    for k in J['surfaces'][n].get('textures', []):
        a = bring('T_Print_%s_%s%s' % (n, k, '.png' if k == 'M' else '.jpg'))
        if not a: fault('no texture %s %s' % (n, k)); continue
        a.set_editor_property('srgb', k == 'D'); a.set_editor_property('compression_settings', {'D': C.TC_DEFAULT, 'N': C.TC_NORMALMAP, 'ORM': C.TC_MASKS, 'M': C.TC_ALPHA}[k])
        if k == 'N': a.set_editor_property('flip_green_channel', True)      # painted the OpenGL way
        lib.save_loaded_asset(a); tex[n, k] = a

made = {}
def parent(maps):
    """One material for each set of pictures: plain, paper (D N), torn paper (D M N), board (D N ORM), sign (D M N ORM), paint on a wall (D M)."""
    if maps in made: return made[maps]
    name = 'M_Print_' + (maps or 'Plain'); path = DST + '/' + name
    if lib.does_asset_exist(path): m = lib.load_asset(path); mel.delete_all_material_expressions(m)
    else: m = tools.create_asset(name, DST, unreal.Material, unreal.MaterialFactoryNew())
    made[maps] = m; m.set_editor_property('two_sided', bool(maps)); node = lambda cls, y, x=-700: mel.create_material_expression(m, cls, x, y); out = mel.connect_material_property; link = mel.connect_material_expressions
    def number(name, v, y): e = node(unreal.MaterialExpressionScalarParameter, y); e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); return e
    def colour(name, y): e = node(unreal.MaterialExpressionVectorParameter, y); e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', unreal.LinearColor(.5, .5, .5, 1)); return e
    def sample(k, y, kind): e = node(unreal.MaterialExpressionTextureSampleParameter2D, y); e.set_editor_property('parameter_name', k); e.set_editor_property('texture', next(a for (n, q), a in sorted(tex.items(), key=lambda t: t[0]) if q == k)); e.set_editor_property('sampler_type', kind); return e
    ks = maps.split('_') if maps else []
    if not ks: out(colour('Colour', 0), '', P.MP_BASE_COLOR); out(number('Rough', .6, 250), '', P.MP_ROUGHNESS); out(number('Metal', 0, 350), '', P.MP_METALLIC)
    else:
        d = sample('D', 0, S.SAMPLERTYPE_COLOR)
        if 'ORM' in ks or 'N' not in ks: out(d, 'RGB', P.MP_BASE_COLOR)
        else: side = node(unreal.MaterialExpressionTwoSidedSign, 200); one = node(unreal.MaterialExpressionClamp, 200, -500); link(side, '', one, ''); mix = node(unreal.MaterialExpressionLinearInterpolate, 0, -300); link(colour('Back', 120), '', mix, 'A'); link(d, 'RGB', mix, 'B'); link(one, '', mix, 'Alpha'); out(mix, '', P.MP_BASE_COLOR)      # nothing is printed on the back of a paper
        if 'M' in ks: m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('opacity_mask_clip_value', .4); out(sample('M', 300, S.SAMPLERTYPE_ALPHA), 'R', P.MP_OPACITY_MASK)
        if 'N' in ks: out(sample('N', 600, S.SAMPLERTYPE_NORMAL), 'RGB', P.MP_NORMAL)
        if 'ORM' in ks: o = sample('ORM', 900, S.SAMPLERTYPE_MASKS); out(o, 'G', P.MP_ROUGHNESS); out(o, 'B', P.MP_METALLIC)
        else: out(number('Rough', .88, 900), '', P.MP_ROUGHNESS)
    mel.recompile_material(m); lib.save_loaded_asset(m); return m

mats = {}
for n in sorted(want):
    s = J['surfaces'][n]; ks = [k for k in ('D', 'M', 'N', 'ORM') if (n, k) in tex]; path = DST + '/MI_Print_' + n; i = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset('MI_Print_' + n, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i, parent('_'.join(ks)))
    for k in ks: mel.set_material_instance_texture_parameter_value(i, k, tex[n, k])
    if 'ORM' not in ks: mel.set_material_instance_scalar_parameter_value(i, 'Rough', s['rough'])
    if 'plain' in s: mel.set_material_instance_vector_parameter_value(i, 'Colour', unreal.LinearColor(*s['plain'], 1)); mel.set_material_instance_scalar_parameter_value(i, 'Metal', s['metal'])
    elif s.get('back') and 'N' in ks and 'ORM' not in ks: mel.set_material_instance_vector_parameter_value(i, 'Back', unreal.LinearColor(*s['back'], 1))
    lib.save_loaded_asset(i); mats[n] = i

def off(mesh, w): b = mesh.get_bounding_box(); return max(abs(a - c) for a, c in zip((b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z), w['min'] + w['max']))
def model(n, yaw):
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; d = o.static_mesh_import_data
    for k, v in (('combine_meshes', True), ('generate_lightmap_u_vs', False), ('auto_generate_collision', False), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS), ('import_rotation', unreal.Rotator(0, 0, yaw))): d.set_editor_property(k, v)
    return bring('SM_%s.fbx' % n, o)
# which way round the files come in is found out on the most lopsided model of all, wanted or not, and must then be right for all of them
if models:
    unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')      # the older importer, which knows the options below
    A = J['models']; probe = max(A, key=lambda n: sum(abs(A[n]['min'][i] + A[n]['max'][i]) for i in (0, 1))); turn = 0
    for yaw in (0, 180, 90, -90):
        a = model(probe, yaw)
        if a and off(a, A[probe]) < .5: turn = yaw; break
    else: fault('%s has the wrong size or side whichever way it is turned' % probe)
    say('turned by %d' % turn)
    for n, w in models.items():
        m = model(n, turn)
        if not m: fault('no model ' + n); continue
        if off(m, w) > .5: fault('%s is %.1f cm out of place' % (n, off(m, w)))
        for i, s in enumerate(m.get_editor_property('static_materials')):
            k = str(s.get_editor_property('material_slot_name')).split('.')[0]
            if k in mats: m.set_material(i, mats[k])
            else: fault('%s: no surface for slot %s' % (n, k))
        lib.save_loaded_asset(m)
say('%d models, %d surfaces, %d faults' % (len(models), len(mats), bad))
