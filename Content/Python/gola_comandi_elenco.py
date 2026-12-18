# -*- coding: utf-8 -*-
# (28 nov) Elenca i tasti di IMC_Gola (azione -> tasto), per rifare il pad come Metal Gear Rising: Revengeance. Commandlet, righe "[COMANDI]".
import unreal
def log(m): unreal.log_warning("[COMANDI] " + str(m))
imc = unreal.EditorAssetLibrary.load_asset("/Game/LaGola/Input/IMC_Gola")
if imc is None:
    log("IMC_Gola non trovato")
else:
    maps = None
    for nome in ("default_key_mappings", "mappings"):
        try:
            v = imc.get_editor_property(nome)
            if nome == "default_key_mappings":
                v = v.get_editor_property("mappings")
            if v: maps = v; log("proprieta usata: %s (%d)" % (nome, len(v))); break
            log("vuota: " + nome)
        except Exception as e:
            log("niente %s: %s" % (nome, e))
    for m in (maps or []):
        try:
            a = m.get_editor_property("action"); k = m.get_editor_property("key")
            mods = [type(x).__name__ for x in (m.get_editor_property("modifiers") or [])]
            trg = [type(x).__name__ for x in (m.get_editor_property("triggers") or [])]
            log("%s -> %s  mod=%s trig=%s" % (a.get_name() if a else "?", k.get_editor_property("key_name"), mods, trg))
        except Exception as e:
            log("errore: %s" % e)
log("FINE")
