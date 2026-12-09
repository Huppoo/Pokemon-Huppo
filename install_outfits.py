#!/usr/bin/env python3
"""Installs the Aurora outfit system into a pokeemerald-expansion project.

Run it from the project's top folder (the one that contains the Makefile):
    python3 install_outfits.py

It is safe to run twice. It creates 4 new files and makes 6 small edits.
Nothing else is touched. Commit your project first so you can undo it.
"""
import os, sys

NEW_FILES = {}
NEW_FILES['data/scripts/outfit.inc'] = '@ Outfit system scripts.\n@ To use the wardrobe, set an NPC, sign or object in Porymap to run the script\n@ Outfit_EventScript_Wardrobe.\n\nOutfit_EventScript_Wardrobe::\n\tlockall\n\tmsgbox Outfit_Text_WhichOutfit, MSGBOX_DEFAULT\n\tdynmultipush Outfit_Text_Classic, OUTFIT_CLASSIC\n\tdynmultipush Outfit_Text_Ocean, OUTFIT_OCEAN\n\tdynmultipush Outfit_Text_Sunset, OUTFIT_SUNSET\n\tdynmultipush Outfit_Text_Frost, OUTFIT_FROST\n\tdynmultipush Outfit_Text_Aurora, OUTFIT_AURORA\n\tdynmultistack 0, 0, FALSE, 5, FALSE, 0, DYN_MULTICHOICE_CB_NONE\n\tgoto_if_eq VAR_RESULT, MULTI_B_PRESSED, Outfit_EventScript_Cancel\n\tspecial SetPlayerOutfitFromResult\n\tmsgbox Outfit_Text_LooksGreat, MSGBOX_DEFAULT\n\treleaseall\n\tend\n\nOutfit_EventScript_Cancel::\n\treleaseall\n\tend\n\nOutfit_Text_WhichOutfit:\n\t.string "Which outfit would you like\\n"\n\t.string "to wear?$"\n\nOutfit_Text_LooksGreat:\n\t.string "That looks great on you!$"\n\nOutfit_Text_Classic:\n\t.string "Classic$"\n\nOutfit_Text_Ocean:\n\t.string "Ocean$"\n\nOutfit_Text_Sunset:\n\t.string "Sunset$"\n\nOutfit_Text_Frost:\n\t.string "Frost$"\n\nOutfit_Text_Aurora:\n\t.string "Aurora$"\n'
NEW_FILES['include/constants/outfit.h'] = '#ifndef GUARD_CONSTANTS_OUTFIT_H\n#define GUARD_CONSTANTS_OUTFIT_H\n\n// Outfit ids. Add new outfits before OUTFIT_COUNT, then add a palette row for\n// them in src/outfit.c and an entry in data/scripts/outfit.inc.\n#define OUTFIT_CLASSIC  0   // the normal Brendan / May colours\n#define OUTFIT_OCEAN    1\n#define OUTFIT_SUNSET   2\n#define OUTFIT_FROST    3\n#define OUTFIT_AURORA   4\n#define OUTFIT_COUNT    5\n\n// The save variable that remembers the chosen outfit.\n#define VAR_PLAYER_OUTFIT VAR_UNUSED_0x4083\n\n#endif // GUARD_CONSTANTS_OUTFIT_H\n'
NEW_FILES['include/outfit.h'] = '#ifndef GUARD_OUTFIT_H\n#define GUARD_OUTFIT_H\n\n#include "sprite.h"\n#include "constants/outfit.h"\n\nu8 GetPlayerOutfit(void);\nvoid SetPlayerOutfit(u8 outfit);\nvoid SetPlayerOutfitFromResult(void); // special: uses gSpecialVar_Result\nvoid GetPlayerOutfitToResult(void);   // special: puts the outfit in gSpecialVar_Result\n\n// Used by event_object_movement.c: returns the outfit palette instead of the\n// normal one when the player\'s Brendan / May palette is being loaded.\nconst struct SpritePalette *Outfit_ApplyToSpritePalette(const struct SpritePalette *palette);\n\n#endif // GUARD_OUTFIT_H\n'
NEW_FILES['src/outfit.c'] = '#include "global.h"\n#include "outfit.h"\n#include "event_data.h"\n#include "event_object_movement.h"\n#include "field_player_avatar.h"\n#include "field_weather.h"\n#include "sprite.h"\n#include "constants/event_objects.h"\n#include "constants/vars.h"\n\n// Outfit system: recolours the player\'s overworld sprite.\n//\n// The outfit id is stored in a save variable (VAR_PLAYER_OUTFIT), so it is\n// remembered by the save file. Each outfit is a replacement for the 16-colour\n// Brendan / May sprite palette. Only the colours change, so every sprite\n// state (walking, running, biking, surfing, fishing...) keeps working.\n//\n// Colour order matches graphics/object_events/palettes/brendan.pal and may.pal.\n// Each colour is 15-bit BGR: 0bBBBBBGGGGGRRRRR. Outfit 0 (classic) has no row\n// because it uses the normal palette.\n\nstatic const u16 sOutfitPalettes[OUTFIT_COUNT][GENDER_COUNT][16] =\n{\n    [OUTFIT_OCEAN] =\n    {\n        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x5165, 0x3D03, 0x2CA2, 0x1C82, 0x779B, 0x734B, 0x5E45, 0x361F, 0x2959, 0x7FFF, 0x0000},\n        [FEMALE] = {0x530E, 0x677F, 0x4A9B, 0x3A19, 0x296F, 0x560B, 0x30E3, 0x72EF, 0x1CC9, 0x6F39, 0x734B, 0x5E45, 0x361F, 0x2959, 0x7FFF, 0x0000},\n    },\n    [OUTFIT_SUNSET] =\n    {\n        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x2CED, 0x20AA, 0x1866, 0x1C82, 0x779B, 0x22BF, 0x15FB, 0x41BF, 0x2CF9, 0x7FFF, 0x0000},\n        [FEMALE] = {0x530E, 0x677F, 0x4A9B, 0x3A19, 0x296F, 0x3D92, 0x1C88, 0x325E, 0x1CC9, 0x6F39, 0x22BF, 0x15FB, 0x41BF, 0x2CF9, 0x7FFF, 0x0000},\n    },\n    [OUTFIT_FROST] =\n    {\n        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x55EB, 0x4567, 0x3505, 0x1C82, 0x779B, 0x7F75, 0x72AD, 0x7FDE, 0x72F7, 0x7FFF, 0x0000},\n        [FEMALE] = {0x530E, 0x677F, 0x4A9B, 0x3A19, 0x296F, 0x5A50, 0x3526, 0x7759, 0x1CC9, 0x6F39, 0x7F75, 0x72AD, 0x7FDE, 0x72F7, 0x7FFF, 0x0000},\n    },\n    [OUTFIT_AURORA] =\n    {\n        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x2CE3, 0x20A2, 0x1861, 0x1C82, 0x779B, 0x538B, 0x3EA5, 0x7DF7, 0x6510, 0x7FFF, 0x0000},\n        [FEMALE] = {0x530E, 0x677F, 0x4A9B, 0x3A19, 0x296F, 0x3D68, 0x20A3, 0x572D, 0x1CC9, 0x6F39, 0x538B, 0x3EA5, 0x7DF7, 0x6510, 0x7FFF, 0x0000},\n    },\n};\n\nu8 GetPlayerOutfit(void)\n{\n    u16 outfit = VarGet(VAR_PLAYER_OUTFIT);\n\n    if (outfit >= OUTFIT_COUNT)\n        return OUTFIT_CLASSIC;\n    return outfit;\n}\n\n// Swaps the colours of the player sprite that is already on screen.\nstatic void RefreshPlayerOutfitPalette(void)\n{\n    u8 spriteId = GetPlayerAvatarSpriteId();\n    u16 tag = (gPlayerAvatar.gender == FEMALE) ? OBJ_EVENT_PAL_TAG_MAY : OBJ_EVENT_PAL_TAG_BRENDAN;\n    u8 slot;\n\n    if (spriteId >= MAX_SPRITES)\n        return;\n\n    slot = gSprites[spriteId].oam.paletteNum;\n    PatchObjectPalette(tag, slot);\n    UpdateSpritePaletteWithWeather(slot, FALSE);\n}\n\nvoid SetPlayerOutfit(u8 outfit)\n{\n    if (outfit >= OUTFIT_COUNT)\n        outfit = OUTFIT_CLASSIC;\n    VarSet(VAR_PLAYER_OUTFIT, outfit);\n    RefreshPlayerOutfitPalette();\n}\n\nvoid SetPlayerOutfitFromResult(void)\n{\n    SetPlayerOutfit(gSpecialVar_Result);\n}\n\nvoid GetPlayerOutfitToResult(void)\n{\n    gSpecialVar_Result = GetPlayerOutfit();\n}\n\nconst struct SpritePalette *Outfit_ApplyToSpritePalette(const struct SpritePalette *palette)\n{\n    static struct SpritePalette sOutfitSpritePalette;\n    u8 outfit = GetPlayerOutfit();\n    enum Gender gender;\n\n    if (outfit == OUTFIT_CLASSIC)\n        return palette;\n\n    if (palette->tag == OBJ_EVENT_PAL_TAG_BRENDAN)\n        gender = MALE;\n    else if (palette->tag == OBJ_EVENT_PAL_TAG_MAY)\n        gender = FEMALE;\n    else\n        return palette;\n\n    sOutfitSpritePalette.data = sOutfitPalettes[outfit][gender];\n    sOutfitSpritePalette.tag = palette->tag;\n    return &sOutfitSpritePalette;\n}\n'

EOM = "src/event_object_movement.c"

# (file, text to find, replacement, how many times it must appear)
EDITS = [
    (EOM, '#include "event_object_movement.h"\n',
          '#include "event_object_movement.h"\n#include "outfit.h"\n', 1),
    (EOM, 'UpdateSpritePalette(&sObjectEventSpritePalettes[i], sprite);',
          'UpdateSpritePalette(Outfit_ApplyToSpritePalette(&sObjectEventSpritePalettes[i]), sprite);', 4),
    (EOM, 'return LoadSpritePaletteIfTagExists(&sObjectEventSpritePalettes[i]);',
          'return LoadSpritePaletteIfTagExists(Outfit_ApplyToSpritePalette(&sObjectEventSpritePalettes[i]));', 1),
    (EOM, 'LoadPalette(sObjectEventSpritePalettes[paletteIndex].data, OBJ_PLTT_ID(paletteSlot), PLTT_SIZE_4BPP);',
          'LoadPalette(Outfit_ApplyToSpritePalette(&sObjectEventSpritePalettes[paletteIndex])->data, OBJ_PLTT_ID(paletteSlot), PLTT_SIZE_4BPP);', 1),
    ("data/specials.inc", '\tdef_special CheckAddCoins\n',
          '\tdef_special CheckAddCoins\n\tdef_special SetPlayerOutfitFromResult\n\tdef_special GetPlayerOutfitToResult\n', 1),
    ("data/event_scripts.s", '\t.include "data/scripts/bxpy.inc"',
          '\t.include "data/scripts/bxpy.inc"\n\t.include "data/scripts/outfit.inc"', 1),
    ("data/event_scripts.s", '#include "constants/event_objects.h"\n',
          '#include "constants/event_objects.h"\n#include "constants/outfit.h"\n', 1),
]

def main():
    if not os.path.exists("Makefile") or not os.path.isdir("src"):
        sys.exit("Run this from your project's top folder (where the Makefile is).")
    if '#include "outfit.h"' in open(EOM).read():
        sys.exit("The outfit system looks like it is already installed. Nothing to do.")
    data = {}
    problems = []
    for path, old, new, count in EDITS:
        if path not in data:
            data[path] = open(path).read()
        found = data[path].count(old)
        if found != count:
            problems.append("%s: expected %d match(es) for %r but found %d" % (path, count, old.strip()[:70], found))
    for path in NEW_FILES:
        if os.path.exists(path):
            problems.append("%s already exists" % path)
    if problems:
        print("Nothing was changed. Please fix these first:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    for path, text in NEW_FILES.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(text)
        print("created ", path)
    for path, old, new, count in EDITS:
        data[path] = data[path].replace(old, new)
    for path, text in data.items():
        open(path, "w").write(text)
        print("edited  ", path)
    print("Done. Now run: make")

main()
