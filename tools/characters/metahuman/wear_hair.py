# fits one haircut without a photo scene and saves it
tag,n=json.load(open(P+'/one.json')); c=studio.person('/Game/MetaHumanTest/MH_Toby'); G='/MetaHumanCharacter/Optional/Grooms/Bindings/'
pc=S.get_preview_collection(c); I=pc.default_instance; ks=[]
for slot,path in (('Eyebrows','Eyebrows/WI_Eyebrows_M_Natural'),('Hair','Hair/'+n)):
    k=pc.try_add_item_from_wardrobe_item(slot,unreal.load_asset(G+path)); I.set_single_slot_selection(slot,k); ks.append(k)
of=[x.selected_item for x in I.get_slot_selections() if str(x.slot_name)=='Outfits']; I.set_single_slot_selection('Outfits',unreal.MetaHumanPaletteItemKey())
S.assemble_for_preview(c); await asyncio.sleep(2); got=[]
for k,mel in zip(ks,(.85,.74)):
    for p in I.get_instance_parameters(unreal.MetaHumanPaletteItemPath(item_key=k)):
        q=str(p.name)
        if q=='Melanin': p.set_float(mel); got.append(mel)
        if q=='Redness': p.set_float(.12)
        if q=='Roughness': p.set_float(.55)
[I.set_single_slot_selection('Outfits',x) for x in of]; S.on_edit_preview_collection(c)
sk=c.get_editor_property('skin_settings'); a=sk.accents
for nm,r in (('cheeks',.47),('nose',.53)):
    q=getattr(a,nm); q.set_editor_property('redness',r); a.set_editor_property(nm,q)
sk.set_editor_property('accents',a); S.commit_skin_settings(c,sk)
sel=[(str(x.slot_name),x.selected_item.to_asset_name_string() if hasattr(x.selected_item,'to_asset_name_string') else x.selected_item.export_text()[:160]) for x in c.internal_collection.default_instance.get_slot_selections() if str(x.slot_name) in('Hair','Eyebrows','Outfits')]
str(dict(sel=sel,colour=got,saved=unreal.EditorAssetLibrary.save_loaded_asset(c)))
