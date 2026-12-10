#!/usr/bin/env python3
"""Makes the trainer sprites (player + rival) follow the chosen outfit.

Run from the project's top folder, AFTER install_outfits.py:
    python3 install_trainer_outfits.py
Safe to run twice. If an expected line is missing, it stops without changing anything.
"""
import os, sys

BLOCK = "\n\n// ---------------------------------------------------------------------------\n// Trainer sprites (battle back pic, battle front pic, trainer card, rival...)\n//\n// The large Brendan / May trainer pictures use the same palette layout as the\n// overworld sprites (index 10-11 = hat, 12-13 = accents, 5-8 = clothes...), so\n// the outfit's colours can be reused. Wherever an outfit changes a colour from\n// the original overworld palette, the trainer palette gets that colour too,\n// adjusted by how much lighter or darker the trainer picture's own shade is.\n// Colours the outfit does not change (hair, most skin) stay exactly as they are.\n// ---------------------------------------------------------------------------\n\nstatic s32 GetColorBrightness(u16 color)\n{\n    u32 r = color & 31;\n    u32 g = (color >> 5) & 31;\n    u32 b = (color >> 10) & 31;\n\n    return (r * 77 + g * 150 + b * 29) >> 8;\n}\n\nstatic u16 ShiftColorBrightness(u16 color, s32 delta)\n{\n    s32 r = (color & 31) + delta;\n    s32 g = ((color >> 5) & 31) + delta;\n    s32 b = ((color >> 10) & 31) + delta;\n\n    r = (r < 0) ? 0 : (r > 31) ? 31 : r;\n    g = (g < 0) ? 0 : (g > 31) ? 31 : g;\n    b = (b < 0) ? 0 : (b > 31) ? 31 : b;\n    return RGB(r, g, b);\n}\n\nconst u16 *Outfit_GetTrainerPalette(enum TrainerPicID trainerPic, const u16 *original)\n{\n    static u16 sTrainerPalettes[GENDER_COUNT][16];\n    u8 outfit = GetPlayerOutfit();\n    const u16 *classic;\n    enum Gender gender;\n    u32 i;\n\n    if (outfit == 0 || original == NULL) // 0 = the original outfit\n        return original;\n\n    if (trainerPic == TRAINER_PIC_BRENDAN)\n    {\n        gender = MALE;\n        classic = gObjectEventPal_Brendan;\n    }\n    else if (trainerPic == TRAINER_PIC_MAY)\n    {\n        gender = FEMALE;\n        classic = gObjectEventPal_May;\n    }\n    else\n    {\n        return original;\n    }\n\n    for (i = 0; i < 16; i++)\n    {\n        u16 outfitColor = sOutfitPalettes[outfit][gender][i];\n\n        if (outfitColor == classic[i])\n            sTrainerPalettes[gender][i] = original[i];\n        else\n            sTrainerPalettes[gender][i] = ShiftColorBrightness(outfitColor, GetColorBrightness(original[i]) - GetColorBrightness(classic[i]));\n    }\n    return sTrainerPalettes[gender];\n}\n"
PROTO = '\n// Used by data.h: returns the outfit-coloured palette for the Brendan / May\n// trainer pictures, or the original palette for every other trainer.\nconst u16 *Outfit_GetTrainerPalette(enum TrainerPicID trainerPic, const u16 *original);\n'

def read(p): return open(p).read()

def main():
    for p in ("src/outfit.c", "include/outfit.h", "include/data.h"):
        if not os.path.exists(p):
            sys.exit("Missing %s. Run this from the project's top folder, after install_outfits.py." % p)
    if "Outfit_GetTrainerPalette" in read("src/outfit.c"):
        sys.exit("Already installed. Nothing to do.")
    c, h, d = read("src/outfit.c"), read("include/outfit.h"), read("include/data.h")
    checks = [
        (c, '#include "outfit.h"\n', "src/outfit.c"),
        (c, "sOutfitPalettes[", "src/outfit.c"),
        (h, "#endif // GUARD_OUTFIT_H", "include/outfit.h"),
        (h, '#include "constants/outfit.h"\n', "include/outfit.h"),
        (d, "extern const struct TrainerPicInfo gTrainerPicInfo[TRAINER_PIC_COUNT];\n", "include/data.h"),
        (d, "return gTrainerPicInfo[SanitizeFrontTrainerPic(trainerPic)].frontPic->paletteData;", "include/data.h"),
        (d, "return gTrainerPicInfo[SanitizeBackTrainerPic(trainerPic)].backPic->paletteData;", "include/data.h"),
    ]
    bad = [f for text, needle, f in checks if text.count(needle) < 1]
    if bad:
        print("Nothing was changed. These expected lines were not found in:", ", ".join(sorted(set(bad))))
        sys.exit(1)
    c = c.replace('#include "outfit.h"\n', '#include "outfit.h"\n#include "graphics.h"\n#include "constants/rgb.h"\n#include "constants/trainers.h"\n', 1)
    c = c.rstrip("\n") + "\n" + BLOCK
    h = h.replace('#include "constants/outfit.h"\n', '#include "constants/outfit.h"\n#include "constants/trainers.h"\n', 1)
    h = h.replace("#endif // GUARD_OUTFIT_H", PROTO.lstrip("\n") + "\n#endif // GUARD_OUTFIT_H", 1)
    d = d.replace("extern const struct TrainerPicInfo gTrainerPicInfo[TRAINER_PIC_COUNT];\n",
                  "extern const struct TrainerPicInfo gTrainerPicInfo[TRAINER_PIC_COUNT];\n" + PROTO, 1)
    d = d.replace("return gTrainerPicInfo[SanitizeFrontTrainerPic(trainerPic)].frontPic->paletteData;",
                  "return Outfit_GetTrainerPalette(trainerPic, gTrainerPicInfo[SanitizeFrontTrainerPic(trainerPic)].frontPic->paletteData);", 1)
    d = d.replace("return gTrainerPicInfo[SanitizeBackTrainerPic(trainerPic)].backPic->paletteData;",
                  "return Outfit_GetTrainerPalette(trainerPic, gTrainerPicInfo[SanitizeBackTrainerPic(trainerPic)].backPic->paletteData);", 1)
    open("src/outfit.c", "w").write(c); print("edited  src/outfit.c")
    open("include/outfit.h", "w").write(h); print("edited  include/outfit.h")
    open("include/data.h", "w").write(d); print("edited  include/data.h")
    print("Done. Now run: make")

main()
