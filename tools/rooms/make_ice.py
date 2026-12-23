"""Run inside Unreal (needs PythonScriptPlugin), once: makes /Game/Own/Shared/M_Ice, the lake ice of the Ice Road intro.
Dark and glossy, with cloudy patches where it is rough, so that headlights and lamps shine in it. No textures: the patches come from the place in the world.
art.json names it as `ice`. Without it the ice is the plain dark colour of the intro's data."""
import unreal
P = unreal.MaterialProperty; lib = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
DST, NAME = '/Game/Own/Shared', 'M_Ice'

m = lib.load_asset(DST + '/' + NAME) if lib.does_asset_exist(DST + '/' + NAME) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, DST, unreal.Material, unreal.MaterialFactoryNew())
if not m: raise RuntimeError('ICE could not be made')
mel.delete_all_material_expressions(m)
new = lambda kind, x, y: mel.create_material_expression(m, kind, x, y)


def noise(size, levels, y):
    """0 to 1, in patches about `size` centimetres across"""
    e = new(unreal.MaterialExpressionNoise, -900, y)
    for k, v in (('scale', 1.0 / size), ('levels', levels), ('output_min', 0.0), ('output_max', 1.0), ('turbulence', False)): e.set_editor_property(k, v)
    return e


def between(name, a, b, by, y, prop):
    l = new(unreal.MaterialExpressionLinearInterpolate, -400, y)
    for tag, v, dy in (('A', a, 0), ('B', b, 110)):
        if isinstance(v, tuple): e = new(unreal.MaterialExpressionVectorParameter, -650, y + dy); v = unreal.LinearColor(*v, 1)
        else: e = new(unreal.MaterialExpressionScalarParameter, -650, y + dy)
        e.set_editor_property('parameter_name', name + tag); e.set_editor_property('default_value', v); mel.connect_material_expressions(e, '', l, tag)
    mel.connect_material_expressions(by, '', l, 'Alpha'); mel.connect_material_property(l, '', prop)


cloud, scuff = noise(420, 4, 0), noise(130, 5, 400)
between('Ice', (.012, .020, .030), (.075, .105, .135), cloud, 0, P.MP_BASE_COLOR)      # black where it is clear, milky where air is in it
between('Rough', .09, .46, scuff, 400, P.MP_ROUGHNESS)
s = new(unreal.MaterialExpressionScalarParameter, -400, 700); s.set_editor_property('parameter_name', 'Shine'); s.set_editor_property('default_value', .5); mel.connect_material_property(s, '', P.MP_SPECULAR)
mel.recompile_material(m); lib.save_loaded_asset(m); unreal.log('ICE made: ' + DST + '/' + NAME)
