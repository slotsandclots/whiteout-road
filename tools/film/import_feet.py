"""Run inside Unreal (needs PythonScriptPlugin): brings our bare feet and the boots that stay behind from _blender/import/feet to /Game/Own/People.
Make the files first, in Blender's Python: feet.py and boots.py with _blender/import/feet as the folder. Until they are there the game keeps the boots on and builds the pair in the snow from simple shapes."""
import os, unreal
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import', 'feet')); DST = '/Game/Own/People'
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty


def coloured(name, rough):
    """the colour is painted on the points of the mesh"""
    p = DST + '/' + name; m = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset(name, DST, unreal.Material, unreal.MaterialFactoryNew()); mel.delete_all_material_expressions(m)
    v = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -400, 0); mel.connect_material_property(v, '', P.MP_BASE_COLOR); r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); r.set_editor_property('r', rough); mel.connect_material_property(r, '', P.MP_ROUGHNESS); mel.recompile_material(m); lib.save_loaded_asset(m); return m


skin, leather = coloured('M_BareFoot', .5), coloured('M_LeftBoots', .62)
for name, mat in (('SM_BareFoot_L', skin), ('SM_BareFoot_R', skin), ('SM_LeftBoots', leather)):
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    d = o.static_mesh_import_data; d.set_editor_property('combine_meshes', True); d.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, name + '.fbx'); t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = True; t.options = o; tools.import_asset_tasks([t]); a = lib.load_asset(DST + '/' + name)
    if not a: raise RuntimeError('FEET import failed: ' + name)
    a.set_material(0, mat); lib.save_loaded_asset(a); b = a.get_bounding_box(); unreal.log('FEET %s %s %s' % (name, b.min, b.max))
