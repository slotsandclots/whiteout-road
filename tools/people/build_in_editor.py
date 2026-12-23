"""Inside the Unreal editor: makes one MetaHuman from one recipe. NEVER RUN YET: written from Epic's 5.8 documentation and the notes of the Toby tests.
Started by build_people.py, one editor per person, because the editor keeps 5 to 18 GB of memory after every build (reported to Epic for 5.8.4).
WR_PERSON is a JSON file: {"recipe": ..., "points": "file", "dest": "/Game/MetaHumans/WR", "stop_after": "look" or "build", "report": "file", "hair_words": ...}"""
import json, os, traceback, unreal
J = json.load(open(os.environ['WR_PERSON'])); R = J['recipe']; NAME = 'MH_' + J['name']; note = []; done = list(J['finished']); S = None; A = unreal.EditorAssetLibrary
def report(ok, error=''): json.dump(dict(name=NAME, ok=ok, done=done, notes=note, error=error), open(J['report'], 'w'), indent=1)
def setter(obj, must=False, **kw):
    for k, v in kw.items():
        try: obj.set_editor_property(k, v)
        except Exception as e:
            if must: raise
            note.append('%s not set: %s' % (k, str(e)[:120]))
    return obj
def wardrobe(slot, style):
    """the item whose name fits the wish best; every choice is written into the report, so that a wrong one is noticed"""
    root = '/MetaHumanCharacter/Optional/Grooms/Bindings/' + slot; have = [p.split('.')[0] for p in A.list_assets(root, True) if '/WI_' in p] if A.does_directory_exist(root) else []; words = J['hair_words'].get(style, [style]); score = lambda p: sum((len(words) - i) for i, w in enumerate(words) if w in p.rsplit('/', 1)[-1].lower().replace('wi_', ''))
    best = max(have, key=score, default=None); best = best if best and score(best) else None; note.append('%s: wanted %s, took %s out of %d' % (slot, style, best.rsplit('/', 1)[-1] if best else 'NOTHING', len(have))); return unreal.load_asset(best) if best else None
def main():
    global S; S = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    path = J['dest'] + '/' + NAME
    if A.does_asset_exist(path): c = unreal.load_asset(path)
    else: c = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, J['dest'], unreal.MetaHumanCharacter, unreal.MetaHumanCharacterFactoryNew())
    if not S.try_add_object_to_edit(c): raise RuntimeError('cannot open it for editing')
    try:
        # every step is skipped when an earlier run finished it: the rig freezes the face, so nothing before it may be done again
        if 'body' not in done:
            # body: measurements by the names the editor shows; unknown names are listed instead of guessed
            b = R['body']; want = {'height': b['height_cm'], 'masculine/feminine': b['masculine'] * 2 - 1, 'muscularity': b['muscle'] * 2 - 1, 'fat': b['fat'] * 2 - 1}; cs = list(S.get_body_constraints(c)); note.append('body values: ' + ', '.join('%s %s..%s' % (x.name, getattr(x, 'min_measurement', '?'), getattr(x, 'max_measurement', '?')) for x in cs))
            for x in cs:
                k = str(x.name).lower()
                if k in want: lo, hi = getattr(x, 'min_measurement', None), getattr(x, 'max_measurement', None); v = want.pop(k); x.is_active = True; x.target_measurement = max(lo, min(hi, v)) if lo is not None and hi is not None and lo < hi else v
            note.append('body values not found: %s' % list(want)) if want else None; S.set_body_constraints(c, cs); S.commit_body_state(c); A.save_loaded_asset(c); done.append('body')
        if 'face' not in done:
            p = unreal.MetaHumanCharacterFitToVerticesParams(); p.head_vertices = [unreal.Vector(*v) for v in json.load(open(J['points']))]; S.fit_state_to_target_vertices(c, p); S.commit_face_state(c); A.save_loaded_asset(c); done.append('face')
        if 'skin' not in done:
            k = R['skin']; q = c.get_editor_property('skin_settings'); setter(q.skin, u=k['tone'][0], v=k['tone'][1], face_texture_index=k['texture'], roughness=k['roughness']); a = q.accents
            for part in ('cheeks', 'nose'): t = getattr(a, part); setter(t, redness=k[part]); a.set_editor_property(part, t)
            q.set_editor_property('accents', a); S.commit_skin_settings(c, q); note.append('eye colour wanted: %s (set with the eye tool)' % R['eyes']); A.save_loaded_asset(c); done.append('skin')
        if 'hair' not in done:
            col = S.get_preview_collection(c); I = col.default_instance; keys = []
            for slot, h in (('Hair', R['hair']), ('Eyebrows', R['brows']), ('Beards' if R['beard']['style'] != 'moustache' else 'Mustaches', R['beard'])):
                if h['style'] == 'none': continue
                w = wardrobe(slot, h['style'])
                if w: key = col.try_add_item_from_wardrobe_item(slot, w); I.set_single_slot_selection(slot, key); keys.append((key, h))
            S.assemble_for_preview(c)
            for key, h in keys:
                for v in I.get_instance_parameters(unreal.MetaHumanPaletteItemPath(item_key=key)):
                    x = {'Melanin': h.get('melanin'), 'Redness': h.get('redness'), 'Roughness': h.get('roughness')}.get(str(v.name)); v.set_float(x) if x is not None else None
            S.on_edit_preview_collection(c); note.append('worn: ' + ', '.join('%s %s' % (x.slot_name, x.selected_item.export_text()[:90]) for x in c.internal_collection.default_instance.get_slot_selections())); A.save_loaded_asset(c); done.append('hair')
        if J['stop_after'] == 'look': return          # first look at a picture and guess the age; the rig freezes the face
        if 'rig' not in done: g = unreal.MetaHumanCharacterAutoRiggingRequestParams(); setter(g, True, blocking=True, report_progress=False, rig_type=unreal.MetaHumanRigType.JOINTS_ONLY); S.request_auto_rigging(c, g); A.save_loaded_asset(c); done.append('rig')
        if 'textures' not in done: g = unreal.MetaHumanCharacterTextureRequestParams(); setter(g, True, blocking=True, report_progress=False); S.request_texture_sources(c, g); A.save_loaded_asset(c); done.append('textures')
        out = J['dest'] + '/' + NAME + '_Built'; g = unreal.MetaHumanCharacterEditorBuildParameters(); setter(g, True, pipeline_quality=unreal.MetaHumanQualityLevel.HIGH, absolute_build_path=out, common_folder_path=J['dest'] + '/Common')          # one shared folder for everybody: hoped for, not tried
        try: S.build_meta_human(c, g)
        except Exception as e: note.append('build said: %s' % str(e)[:200])          # Toby was complete in spite of such a message, so what is there decides
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True); made = [p.split('.')[0].rsplit('/', 1)[-1] for p in A.list_assets(out, True)] if A.does_directory_exist(out) else []; note.append('built: ' + ', '.join(made)[:600])
        if not any(p.startswith('BP_') for p in made): raise RuntimeError('no finished person in ' + out)
        done.append('build')
    finally: S.remove_object_to_edit(c)
try: main(); report(True)
except Exception: report(False, traceback.format_exc())
unreal.SystemLibrary.quit_editor()
