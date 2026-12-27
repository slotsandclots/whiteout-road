"""Run inside Unreal (needs PythonScriptPlugin): imports _blender/import/landscape, which make.py export wrote, into /Game/Landscape.
import_landscape.py                 everything except the marks in NOT_READY
import_landscape.py Rail Rock_L     only pieces with these words in their name (surfaces and materials always)
NEVER RUN YET: written against the calls that import_vehicle.py uses. One parent material, M_Land; vertex colour red = snow, green = light, blue = rust, ice or moss."""
import json, os, sys, unreal
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import', 'landscape'))
INFO = json.load(open(os.path.join(SRC, 'land.json'))); DST = INFO['folder']; P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
NOT_READY = ('SM_Steps_', 'SM_Trampled', 'SM_Tracks_')        # marks in the snow that look wrong close up (docs/landscape.md); only imported when named
SECOND, BASE = INFO['second'], INFO['base']        # what the blue of the vertex colour brings out (ice where nothing is named); surfaces that use the pictures of another


def task(name, options=None):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, name); t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); a = lib.load_asset(DST + '/' + os.path.splitext(name)[0])
    if not a: raise RuntimeError('LAND import failed: ' + name)
    return a


def fresh(name, cls, factory):
    p = DST + '/' + name; a = lib.load_asset(p) if lib.does_asset_exist(p) else None; return a or tools.create_asset(name, DST, cls, factory)


def picture(s, k): return lib.load_asset('%s/T_Land_%s_%s' % (DST, BASE.get(s, s), k))
def pictures():
    for s in INFO['pictures']:
        if s == 'lamp': continue
        for k, comp in (('D', C.TC_DEFAULT), ('N', C.TC_NORMALMAP), ('M', C.TC_MASKS)): x = task('T_Land_%s_%s.jpg' % (s, k)); x.set_editor_property('srgb', k == 'D'); x.set_editor_property('compression_settings', comp); x.set_editor_property('flip_green_channel', k == 'N'); lib.save_loaded_asset(x)


def parent():
    """the sum of material() in land.py"""
    m = fresh('M_Land', unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m); ex = lambda c, x, y: mel.create_material_expression(m, c, x, y); link = mel.connect_material_expressions
    def tex(par, s, k, y): e = ex(unreal.MaterialExpressionTextureSampleParameter2D, -1500, y); e.set_editor_property('parameter_name', par); e.set_editor_property('texture', picture(s, k)); e.set_editor_property('sampler_type', {'D': S.SAMPLERTYPE_COLOR, 'N': S.SAMPLERTYPE_NORMAL, 'M': S.SAMPLERTYPE_MASKS}[k]); e.set_editor_property('sampler_source', unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); return e
    T = {'D': tex('Color', 'rock', 'D', 0), 'N': tex('Normal', 'rock', 'N', 300), 'M': tex('Mix', 'rock', 'M', 600), 'D2': tex('SecondColor', 'ice', 'D', 900), 'M2': tex('SecondMix', 'ice', 'M', 1200), 'N2': tex('SecondNormal', 'ice', 'N', 2100), 'SD': tex('SnowColor', 'snow', 'D', 1500), 'SN': tex('SnowNormal', 'snow', 'N', 1800)}; v = ex(unreal.MaterialExpressionVertexColor, -1500, -300)
    def code(text, out, y, *names):
        c = ex(unreal.MaterialExpressionCustom, -800, y); c.set_editor_property('code', text); c.set_editor_property('output_type', out); L = []
        for n in names: i = unreal.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
        c.set_editor_property('inputs', L)
        for n in names: (link(v, n[1], c, n) if n[0] == 'V' else link(T[n], 'RGB', c, n))
        return c
    masks = 'float lay = saturate((VR - .45 * M.g - .20) * 3.2); float two = saturate((VB + .35 * M.g - .45) * 4); '; F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3
    mel.connect_material_property(code(masks + 'return lerp(lerp(D, D2, two), SD, lay) * VG;', F3, 0, 'VR', 'VG', 'VB', 'M', 'D', 'D2', 'SD'), '', P.MP_BASE_COLOR)
    mel.connect_material_property(code(masks + 'return normalize(lerp(lerp(N, N2, two), SN, lay));', F3, 300, 'VR', 'VB', 'M', 'N', 'N2', 'SN'), '', P.MP_NORMAL)
    mel.connect_material_property(code(masks + 'return lerp(lerp(M.r, M2.r, two), .78, lay);', F1, 600, 'VR', 'VB', 'M', 'M2'), '', P.MP_ROUGHNESS)
    mel.connect_material_property(code(masks + 'return M.b * (1 - lay) * (1 - two);', F1, 900, 'VR', 'VB', 'M'), '', P.MP_METALLIC)
    m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


def lamp():
    m = fresh('M_Land_Lamp', unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m); c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0); c.set_editor_property('constant', unreal.LinearColor(1, .62, .30, 1)); g = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 200); g.set_editor_property('parameter_name', 'Glow'); g.set_editor_property('default_value', 0)
    u = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 100); mel.connect_material_expressions(c, '', u, 'A'); mel.connect_material_expressions(g, '', u, 'B'); mel.connect_material_property(c, '', P.MP_BASE_COLOR); mel.connect_material_property(u, '', P.MP_EMISSIVE_COLOR); m.set_editor_property('used_with_nanite', True); mel.recompile_material(m); lib.save_loaded_asset(m); return m


def options():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    d = o.static_mesh_import_data; d.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property('combine_meshes', True); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('generate_lightmap_u_vs', False); d.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE); return o


def main(words):
    pictures(); up = parent(); own = {'Land_lamp': lamp()}
    for s in INFO['surfaces']:
        if s == 'lamp': continue
        i = fresh('MI_Land_' + s, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); mel.set_material_instance_parent(i, up); two = SECOND.get(s, 'ice')
        for par, t in (('Color', picture(s, 'D')), ('Normal', picture(s, 'N')), ('Mix', picture(s, 'M')), ('SecondColor', picture(two, 'D')), ('SecondMix', picture(two, 'M')), ('SecondNormal', picture(two, 'N'))): mel.set_material_instance_texture_parameter_value(i, par, t)
        lib.save_loaded_asset(i); own['Land_' + s] = i
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); names = [n for n in INFO['pieces'] if not n.endswith('_Far') and (any(w in n for w in words) if words else not n.startswith(NOT_READY))]
    def one(n, nanite):
        mesh = task(n + '.fbx', options())
        for i, x in enumerate(mesh.get_editor_property('static_materials')): mesh.set_material(i, own[str(x.get_editor_property('material_slot_name'))])
        k = mesh.get_editor_property('nanite_settings'); k.set_editor_property('enabled', nanite); mesh.set_editor_property('nanite_settings', k); return mesh
    for n in names:
        far = n + '_Far' in INFO['pieces']; mesh = one(n, not far)
        if far:        # the thin trees change to a lighter one further off, like the conifers
            sub.remove_lods(mesh); f = one(n + '_Far', False); got = sub.set_lod_from_static_mesh(mesh, 1, f, 0, True)
            if got != 1: raise RuntimeError('LAND %s has no far version (%s)' % (n, got))
            sub.set_lod_screen_sizes(mesh, [1, .40]); lib.save_loaded_asset(mesh); lib.delete_asset(f.get_path_name().split('.')[0])
        lib.save_loaded_asset(mesh); b = mesh.get_bounding_box(); unreal.log('LAND %s min %s max %s' % (n, b.min, b.max))
    unreal.log('LAND done: %d pieces' % len(names))


main(sys.argv[1:])
