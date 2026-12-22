"""Run inside Unreal (needs PythonScriptPlugin). Imports Walt from _blender/import and prints what the game's recipe relies on."""
import os, unreal
SRC = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', '_blender', 'import'))
DST = '/Game/Characters/Walt'
CROWD = '/Game/CitySampleCrowd/Character'
tools = unreal.AssetToolsHelpers.get_asset_tools(); lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary

def task(name, options=None):
    t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, name); t.destination_path = DST
    t.automated = True; t.replace_existing = True; t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t]); return DST + '/' + os.path.splitext(name)[0]

sets = ('Jacket', 'JacketTrim', 'Pants', 'Boots', 'Hat', 'Hair')
for s in sets:
    for k in 'D', 'N', 'ORM':
        tex = lib.load_asset(task('T_Walt_%s_%s.png' % (s, k)))
        tex.set_editor_property('srgb', k == 'D')
        tex.set_editor_property('compression_settings', {'D': unreal.TextureCompressionSettings.TC_DEFAULT, 'N': unreal.TextureCompressionSettings.TC_NORMALMAP, 'ORM': unreal.TextureCompressionSettings.TC_MASKS}[k])
        tex.set_editor_property('flip_green_channel', k == 'N')          # Blender writes OpenGL normals
        lib.save_loaded_asset(tex)

def material():
    path = DST + '/M_Own_Cloth'
    if lib.does_asset_exist(path): return lib.load_asset(path)
    m = tools.create_asset('M_Own_Cloth', DST, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True); m.set_editor_property('used_with_skeletal_mesh', True)
    def tex(name, y, sampler):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('texture', lib.load_asset(DST + '/T_Walt_Jacket_' + {'Color': 'D', 'Normal': 'N', 'ORM': 'ORM'}[name])); e.set_editor_property('sampler_type', sampler); return e
    c = tex('Color', 0, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR); n = tex('Normal', 300, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); o = tex('ORM', 600, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    mel.connect_material_property(c, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR); mel.connect_material_property(n, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(o, 'G', unreal.MaterialProperty.MP_ROUGHNESS); mel.connect_material_property(o, 'B', unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(m); lib.save_loaded_asset(m); return m

parent = material(); own = {}
for s in sets:
    p = DST + '/MI_Walt_' + s
    i = lib.load_asset(p) if lib.does_asset_exist(p) else tools.create_asset('MI_Walt_' + s, DST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(i, parent)
    for par, k in (('Color', 'D'), ('Normal', 'N'), ('ORM', 'ORM')): mel.set_material_instance_texture_parameter_value(i, par, lib.load_asset('%s/T_Walt_%s_%s' % (DST, s, k)))
    lib.save_loaded_asset(i); own['M_Walt_' + s] = i

old = lib.load_asset(CROWD + '/Male/m_002/Face/m_002_nrw_FaceMesh')
# the crowd calls its slots head_shader_shader, the export shader_head_shader: same parts, same order, so the first nine go by position
theirs = dict(zip(('shader_head_shader', 'shader_teeth_shader', 'shader_saliva_shader', 'shader_eyeLeft_shader', 'shader_eyeRight_shader', 'shader_eyeshell_shader', 'shader_eyelashes_shader', 'shader_eyeEdge_shader_7', 'shader_cartilage_shader'), [x.get_editor_property('material_interface') for x in old.get_editor_property('materials')]))
top = lib.load_asset(CROWD + '/Male/OverWeight/Meshes/m_tal_ovw_buttonOpen')
own['M_ButtonOpen'] = top.get_editor_property('materials')[0].get_editor_property('material_interface')

def skeletal(name, skeleton):
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_materials = False; o.import_textures = False; o.import_animations = False; o.create_physics_asset = False
    o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.skeleton = skeleton
    d = o.skeletal_mesh_import_data; d.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property('update_skeleton_reference_pose', False); d.set_editor_property('use_t0_as_ref_pose', False)
    mesh = lib.load_asset(task(name, o)); mats = []
    for x in mesh.get_editor_property('materials'):
        x = x.copy(); mats.append(x)          # an element of the list itself cannot be changed: the change would be lost
        slot = str(x.get_editor_property('material_slot_name')); m = own.get(slot) or theirs.get(slot)
        if m: x.set_editor_property('material_interface', m)
        else: unreal.log_warning('WALT no material for slot ' + slot)
    mesh.set_editor_property('materials', mats); return mesh

outfit = skeletal('SK_Walt_Outfit.fbx', top.get_editor_property('skeleton'))
face = skeletal('SK_Walt_Face.fbx', old.get_editor_property('skeleton'))
face.set_editor_property('post_process_anim_blueprint', old.get_editor_property('post_process_anim_blueprint'))
sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for m in (outfit, face): sub.regenerate_lod(m, 4, False, False); lib.save_loaded_asset(m)
o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
hat = lib.load_asset(task('SM_Walt_Hat.fbx', o)); hat.set_material(0, own['M_Walt_Hat']); lib.save_loaded_asset(hat)
for m in (outfit, face): unreal.log('WALT %s slots %s bounds %s' % (m.get_name(), [str(x.get_editor_property('material_slot_name')) for x in m.get_editor_property('materials')], m.get_bounds().box_extent))
unreal.log('WALT hat bounds %s' % hat.get_bounds())
