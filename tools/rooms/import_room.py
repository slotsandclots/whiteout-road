"""Run inside Unreal (PythonScriptPlugin): brings a room from _blender/import/<room>/ into /Game/Own/<Room>.
UnrealEditor-Cmd WhiteoutRoad.uproject -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="<path>/import_room.py diner"   Every line it prints starts with ROOM."""
import json, os, shutil, sys, unreal
ROOM = sys.argv[1] if len(sys.argv) > 1 else 'diner'
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import', ROOM))
J = json.load(open(os.path.join(SRC, 'room.json'))); DST = J['folder']; OWN = '/Game/Own/Shared'
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty
say = lambda t: unreal.log('ROOM ' + t)

def bring(file, to, options=None):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, file); t.destination_path = to; t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); return lib.load_asset(to + '/' + os.path.splitext(file)[0])

READY = DST + '/Ready'      # the game uses the room only when this is there; a faulty import leaves it out
if lib.does_asset_exist(READY): lib.delete_asset(READY)
tex = {}; missing = 0
for f in sorted(os.listdir(SRC)):
    if not f.startswith('T_'): continue
    n = os.path.splitext(f)[0]; k = n.split('_')[-1]; a = bring(f, OWN)
    if not a: missing += 1; unreal.log_error('ROOM no texture ' + f); continue
    a.set_editor_property('srgb', k == 'D'); a.set_editor_property('compression_settings', {'D': unreal.TextureCompressionSettings.TC_DEFAULT, 'N': unreal.TextureCompressionSettings.TC_NORMALMAP, 'ORM': unreal.TextureCompressionSettings.TC_MASKS}[k])
    if k == 'N': a.set_editor_property('flip_green_channel', True)      # painted the OpenGL way
    lib.save_loaded_asset(a); tex[n] = a

def basis(name):
    """A texture a parent material starts from. Not every room brings it: then the one another room left, or any of the same kind; the surfaces set their own."""
    if name in tex: return tex[name]
    if lib.does_asset_exist(OWN + '/' + name): return lib.load_asset(OWN + '/' + name)
    return next(tex[n] for n in sorted(tex) if n.endswith(name[name.rindex('_'):]))

made = {}
def parent(kind):
    """One material for each kind of surface; the surfaces are instances of it."""
    path = OWN + '/M_Own_' + kind
    if kind in made: return made[kind]
    if lib.does_asset_exist(path): m = lib.load_asset(path); mel.delete_all_material_expressions(m)      # written anew every time
    else: m = tools.create_asset('M_Own_' + kind, OWN, unreal.Material, unreal.MaterialFactoryNew())
    made[kind] = m; m.set_editor_property('two_sided', True)
    node = lambda cls, y, x=-700: mel.create_material_expression(m, cls, x, y)
    def sample(name, first, y, kind_):
        e = node(unreal.MaterialExpressionTextureSampleParameter2D, y); e.set_editor_property('parameter_name', name); e.set_editor_property('texture', basis(first)); e.set_editor_property('sampler_type', kind_); return e
    def number(name, v, y): e = node(unreal.MaterialExpressionScalarParameter, y); e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); return e
    def times(a, ao, b, bo, y): e = node(unreal.MaterialExpressionMultiply, y, -350); mel.connect_material_expressions(a, ao, e, 'A'); mel.connect_material_expressions(b, bo, e, 'B'); return e
    S = unreal.MaterialSamplerType; out = mel.connect_material_property
    if kind == 'solid':
        c, n, o = sample('Color', 'T_Plain_D', 0, S.SAMPLERTYPE_COLOR), sample('Normal', 'T_Plain_N', 300, S.SAMPLERTYPE_NORMAL), sample('ORM', 'T_Plain_ORM', 600, S.SAMPLERTYPE_MASKS); v = node(unreal.MaterialExpressionVertexColor, 150)
        out(times(c, 'RGB', v, '', 0), '', P.MP_BASE_COLOR); r = times(o, 'G', number('Rough', 1.0, 750), '', 600); out(r, '', P.MP_ROUGHNESS); out(o, 'B', P.MP_METALLIC); out(o, 'R', P.MP_AMBIENT_OCCLUSION)
        flat = node(unreal.MaterialExpressionConstant3Vector, 420); flat.set_editor_property('constant', unreal.LinearColor(0, 0, 1, 1)); l = node(unreal.MaterialExpressionLinearInterpolate, 300, -350); mel.connect_material_expressions(flat, '', l, 'A'); mel.connect_material_expressions(n, 'RGB', l, 'B'); mel.connect_material_expressions(number('Bump', 1.0, 480), '', l, 'Alpha'); out(l, '', P.MP_NORMAL)
    elif kind == 'print':
        c = sample('Color', 'T_Sign_D', 0, S.SAMPLERTYPE_COLOR); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); out(c, 'RGB', P.MP_BASE_COLOR); out(c, 'A', P.MP_OPACITY_MASK); out(number('Rough', 0.6, 300), '', P.MP_ROUGHNESS)
    elif kind == 'glow':
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); c = node(unreal.MaterialExpressionVectorParameter, 0); c.set_editor_property('parameter_name', 'Glow'); c.set_editor_property('default_value', unreal.LinearColor(1, 1, 1, 1)); out(times(times(c, '', number('Strength', 1.0, 200), '', 0), '', number('Power', 1.0, 350), '', 200), '', P.MP_EMISSIVE_COLOR)
    else:
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE)
        if kind == 'frost': c = sample('Color', 'T_Frost_D', 0, S.SAMPLERTYPE_COLOR); out(c, 'RGB', P.MP_BASE_COLOR); out(c, 'A', P.MP_OPACITY); out(number('Rough', 0.8, 300), '', P.MP_ROUGHNESS)
        else:
            c = node(unreal.MaterialExpressionConstant3Vector, 0); c.set_editor_property('constant', unreal.LinearColor(0.02, 0.025, 0.025, 1)); out(c, '', P.MP_BASE_COLOR); out(number('Rough', 0.05, 200), '', P.MP_ROUGHNESS); f = node(unreal.MaterialExpressionFresnel, 350); f.set_editor_property('exponent', 4.0); f.set_editor_property('base_reflect_fraction', 0.08); out(f, '', P.MP_OPACITY)
    mel.recompile_material(m); lib.save_loaded_asset(m); return m

mats = {}
for n, s in J['surfaces'].items():
    path = OWN + '/MI_Own_' + n; i = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset('MI_Own_' + n, OWN, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i, parent(s['of']))
    if s['of'] == 'glow': mel.set_material_instance_vector_parameter_value(i, 'Glow', unreal.LinearColor(*s['color'], 1)); mel.set_material_instance_scalar_parameter_value(i, 'Strength', s['strength'])
    elif s['of'] != 'glass':
        for par, k in (('Color', 'D'),) if s['of'] != 'solid' else (('Color', 'D'), ('Normal', 'N'), ('ORM', 'ORM')): mel.set_material_instance_texture_parameter_value(i, par, tex['T_%s_%s' % (s['from'], k)])
        if s['of'] == 'solid': mel.set_material_instance_scalar_parameter_value(i, 'Rough', s['rough']); mel.set_material_instance_scalar_parameter_value(i, 'Bump', s['bump'])
    lib.save_loaded_asset(i); mats[n] = i

def off(mesh, want):
    b = mesh.get_bounding_box(); lo, hi = b.min, b.max; return max(abs(a - c) for a, c in zip((lo.x, lo.y, lo.z, hi.x, hi.y, hi.z), want['min'] + want['max']))
def model(n, yaw):
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; d = o.static_mesh_import_data
    for k, v in (('combine_meshes', True), ('generate_lightmap_u_vs', False), ('auto_generate_collision', False), ('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS), ('import_rotation', unreal.Rotator(0, 0, yaw))): d.set_editor_property(k, v)
    return bring('SM_%s.fbx' % n, DST, o)
# which way round the files come in is found out on one lopsided model, and must then be right for all of them
probe = max(J['models'], key=lambda n: abs(J['models'][n]['min'][0] + J['models'][n]['max'][0]) + abs(J['models'][n]['min'][1] + J['models'][n]['max'][1])); turn = 0; faulty = 0
for yaw in (0, 180, 90, -90):
    if off(model(probe, yaw), J['models'][probe]) < 1.0: turn = yaw; break
else: faulty = 1; unreal.log_error('ROOM %s has the wrong size or side whichever way it is turned: %s, wanted %s' % (probe, lib.load_asset(DST + '/SM_' + probe).get_bounding_box(), J['models'][probe]))
say('turned by %d' % turn); bad = missing + faulty
for n, want in J['models'].items():
    m = model(n, turn); e = off(m, want); slots = [str(s.get_editor_property('material_slot_name')) for s in m.get_editor_property('static_materials')]
    if e > 1.0: bad += 1; unreal.log_error('ROOM %s is %.1f cm out of place' % (n, e))
    for i, s in enumerate(slots):
        k = s if s in mats else s.split('.')[0]
        if k in mats: m.set_material(i, mats[k])
        else: bad += 1; unreal.log_error('ROOM %s: no surface for slot %s' % (n, s))
    lib.save_loaded_asset(m)
if bad == 0:
    lib.save_loaded_asset(tools.create_asset('Ready', DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()))
    shutil.rmtree(SRC); say('removed ' + SRC + ' (branch room-files keeps it)')
say('%s: %d models, %d surfaces, %d faults' % (ROOM, len(J['models']), len(mats), bad))
