"""Run inside Unreal (needs PythonScriptPlugin): imports the props in _blender/import/props that have a prop.json (bake.py writes it) to /Game/Props, or only the ones named:
import_props.py SM_Bell SM_Crate
One material for all, M_Prop, with an instance per prop. See-through and glowing parts get plain materials that are shared (the scalar Glow dims them)."""
import json, os, sys, unreal
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import', 'props')); DST = '/Game/Props'
P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
# the same numbers as LIT, CLEAR and SHINE in base.py
CLEAR = {'M_glass': ((.80, .88, .88), .14), 'M_water': ((.30, .42, .42), .32), 'M_seawater': ((.10, .19, .17), .62), 'M_amberglass': ((.55, .20, .03), .55), 'M_blueglass': ((.25, .45, .62), .40)}
GLOW = {'M_screen': ((.55, .70, .95), 2.2), 'M_gasflame': ((.12, .32, 1.0), 6), 'M_flame': ((1, .45, .10), 25), 'M_glow': ((1, .22, .03), 7), 'M_led': ((.9, .03, .02), 12), 'M_ledgreen': ((.05, .9, .15), 12), 'M_bulb': ((1, .80, .50), 3)}


def task(path, options=None):
    t = unreal.AssetImportTask(); t.filename = path; t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); a = lib.load_asset(DST + '/' + os.path.splitext(os.path.basename(path))[0])
    if not a: raise RuntimeError('PROP import failed: ' + path)
    return a


def fresh(name, cls, factory):
    p = DST + '/' + name; a = lib.load_asset(p) if lib.does_asset_exist(p) else None
    return a or tools.create_asset(name, DST, cls, factory)


def parent(first):
    """M_Prop: colour, normal, and AO, roughness and metal in one picture"""
    m = fresh('M_Prop', unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
    def tex(name, k, y, kind):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, y); e.set_editor_property('parameter_name', name); e.set_editor_property('texture', lib.load_asset('%s/T_%s_%s' % (DST, first, k))); e.set_editor_property('sampler_type', kind); return e
    d, n, o = tex('Color', 'D', 0, S.SAMPLERTYPE_COLOR), tex('Normal', 'N', 300, S.SAMPLERTYPE_NORMAL), tex('ORM', 'ORM', 600, S.SAMPLERTYPE_MASKS)
    mel.connect_material_property(d, 'RGB', P.MP_BASE_COLOR); mel.connect_material_property(n, 'RGB', P.MP_NORMAL)
    for out, prop in (('R', P.MP_AMBIENT_OCCLUSION), ('G', P.MP_ROUGHNESS), ('B', P.MP_METALLIC)): mel.connect_material_property(o, out, prop)
    m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


def plain(slot):
    name = 'M_Prop_' + slot[2:].capitalize(); m = fresh(name, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m); clear = slot in CLEAR; col, v = (CLEAR if clear else GLOW)[slot]
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(*col, 1)); mel.connect_material_property(c, '', P.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); r.set_editor_property('r', .04 if clear else .3); mel.connect_material_property(r, '', P.MP_ROUGHNESS)
    if clear:
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300); a.set_editor_property('r', v); mel.connect_material_property(a, '', P.MP_OPACITY)
    else:
        k = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 400); k.set_editor_property('parameter_name', 'Glow'); k.set_editor_property('default_value', v); u = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 300)
        mel.connect_material_expressions(c, '', u, 'A'); mel.connect_material_expressions(k, '', u, 'B'); mel.connect_material_property(u, '', P.MP_EMISSIVE_COLOR)
    mel.recompile_material(m); lib.save_loaded_asset(m); return m


def mesh_options():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    d = o.static_mesh_import_data; d.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property('combine_meshes', True); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('generate_lightmap_u_vs', False); return o


def bring(name):
    info = json.load(open(os.path.join(SRC, name, 'prop.json'))); base = name[3:]
    for k, comp in (('D', C.TC_DEFAULT), ('N', C.TC_NORMALMAP), ('ORM', C.TC_MASKS)):
        x = task(os.path.join(SRC, name, 'T_%s_%s.png' % (base, k))); x.set_editor_property('srgb', k == 'D'); x.set_editor_property('compression_settings', comp); x.set_editor_property('flip_green_channel', k == 'N'); lib.save_loaded_asset(x)      # Blender writes OpenGL normals
    if 'M_prop' not in own: own['M_prop'] = parent(base)
    i = fresh('MI_' + base, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i, own['M_prop'])
    for par, k in (('Color', 'D'), ('Normal', 'N'), ('ORM', 'ORM')): mel.set_material_instance_texture_parameter_value(i, par, lib.load_asset('%s/T_%s_%s' % (DST, base, k)))
    lib.save_loaded_asset(i); mesh = task(os.path.join(SRC, name, name + '.fbx'), mesh_options())
    for n, x in enumerate(mesh.get_editor_property('static_materials')):
        slot = str(x.get_editor_property('material_slot_name'))
        if slot in CLEAR or slot in GLOW: own[slot] = own.get(slot) or plain(slot); mesh.set_material(n, own[slot])
        elif slot == 'M_prop': mesh.set_material(n, i)
        else: unreal.log_warning('PROP %s has no material for slot %s' % (name, slot))
    if info['tris'] > 3000:        # lighter from afar: small things are seen close by or not at all
        q = unreal.StaticMeshReductionOptions(); q.auto_compute_lod_screen_size = False; q.reduction_settings = [unreal.StaticMeshReductionSettings(p, z) for p, z in ((1, 1), (.40, .18), (.12, .05))]; unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(mesh, q)
    lib.save_loaded_asset(mesh); b = mesh.get_bounding_box(); size = [info['max'][a] - info['min'][a] for a in range(3)]; got = [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z]
    if max(abs(p - q) for p, q in zip(size, got)) > .5: unreal.log_warning('PROP %s has the wrong size: %s, made as %s' % (name, got, size))
    unreal.log('PROP %s done' % name)


own = {}
for p in sys.argv[1:] or sorted(d for d in os.listdir(SRC) if os.path.exists(os.path.join(SRC, d, 'prop.json'))): bring(p)
