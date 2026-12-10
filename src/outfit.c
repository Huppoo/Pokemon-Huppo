#include "global.h"
#include "outfit.h"
#include "graphics.h"
#include "constants/rgb.h"
#include "constants/trainers.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_weather.h"
#include "sprite.h"
#include "constants/event_objects.h"
#include "constants/vars.h"
#include "global.fieldmap.h"

// Outfit system: recolours the player's overworld sprite.
//
// The outfit id is stored in a save variable (VAR_PLAYER_OUTFIT), so it is
// remembered by the save file. Each outfit is a replacement for the 16-colour
// Brendan / May sprite palette. Only the colours change, so every sprite
// state (walking, running, biking, surfing, fishing...) keeps working.
//
// Colour order matches graphics/object_events/palettes/brendan.pal and may.pal.
// Each colour is 15-bit BGR: 0bBBBBBGGGGGRRRRR. Outfit 0 (classic) has no row
// because it uses the normal palette.

static const u16 sOutfitPalettes[OUTFIT_COUNT][GENDER_COUNT][16] =
{
    [OUTFIT_ORAS] =
    {
        [MALE] = {
            0x530E, 0x5F7F, 0x4F1E, 0x3A5B,
            0x210F, 0x0000, 0x0000, 0x5650,
            0x004A, 0x6F38, 0x39B9, 0x296E,
            0x2D9F, 0x2118, 0x7FFF, 0x0000},
        [FEMALE] = {
            0x530E, 0x5F7F, 0x4F1E, 0x3A5B,
            0x210F, 0x2D29, 0x20E5, 0x29B4,
            0x1CC9, 0x6F38, 0x001F, 0x0010,
            0x2D9F, 0x2118, 0x7FFF, 0x0000},
    },
    [OUTFIT_WINTER] =
    {
        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x0000, 0x0000, 0x2108, 0x0000, 0x779B, 0x55EB, 0x4567, 0x7FDE, 0x72F7, 0x7FFF, 0x0000},
        [FEMALE] = {
            0x530E, 0x5F7F, 0x4F1E, 0x3A5B,
            0x210F, 0x2D29, 0x20E5, 0x29B4,
            0x1CC9, 0x6F38, 0x55EB, 0x4567,
            0x7FDE, 0x72F7, 0x7FFF, 0x0000},
        },
    [OUTFIT_SUMMER] =
    {
        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x0000, 0x0000, 0x2108, 0x0000, 0x779B, 0x3E3E, 0x35BB, 0x7FDE, 0x72F7, 0x7FFF, 0x0000},
        [FEMALE] = {0x530E, 0x677F, 0x4A9B, 0x3A19, 0x296F, 0x5A50, 0x3526, 0x7759, 0x1CC9, 0x6F39, 0x3E3E, 0x35BB, 0x7FDE, 0x72F7, 0x7FFF, 0x0000},
    },
    [OUTFIT_RESERVED] =
    {
        [MALE] = {0x530E, 0x5B5F, 0x4B1F, 0x3A5B, 0x210F, 0x2CE3, 0x20A2, 0x1861, 0x1C82, 0x779B, 0x538B, 0x3EA5, 0x7DF7, 0x6510, 0x7FFF, 0x0000},
        [FEMALE] = {0x530E, 0x677F, 0x4A9B, 0x3A19, 0x296F, 0x3D68, 0x20A3, 0x572D, 0x1CC9, 0x6F39, 0x538B, 0x3EA5, 0x7DF7, 0x6510, 0x7FFF, 0x0000},
    },
};

u8 GetPlayerOutfit(void)
{
    u16 outfit = VarGet(VAR_PLAYER_OUTFIT);

    if (outfit >= OUTFIT_RESERVED)
        return OUTFIT_ORIGINAL;
    return outfit;
}

// Swaps the colours of the player sprite that is already on screen.
static void RefreshPlayerOutfitPalette(void)
{
    u8 i;

    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        struct ObjectEvent *objEvent = &gObjectEvents[i];
        struct Sprite *sprite;
        u16 tag;

        if (!objEvent->active)
            continue;

        if (objEvent->spriteId >= MAX_SPRITES)
            continue;


        tag = GetObjectEventGraphicsInfo(objEvent->graphicsId)->paletteTag;

        if (tag != OBJ_EVENT_PAL_TAG_BRENDAN
         && tag != OBJ_EVENT_PAL_TAG_MAY)
            continue;

        sprite = &gSprites[objEvent->spriteId];

        PatchObjectPalette(tag, sprite->oam.paletteNum);
        UpdateSpritePaletteWithWeather(sprite->oam.paletteNum, FALSE);
    }
}


void SetPlayerOutfit(u8 outfit)
{
    if (outfit >= OUTFIT_COUNT)
        outfit = OUTFIT_ORIGINAL;
    VarSet(VAR_PLAYER_OUTFIT, outfit);
    RefreshPlayerOutfitPalette();
}

void SetPlayerOutfitFromResult(void)
{
    SetPlayerOutfit(gSpecialVar_Result);
}

void GetPlayerOutfitToResult(void)
{
    gSpecialVar_Result = GetPlayerOutfit();
}

const struct SpritePalette *Outfit_ApplyToSpritePalette(const struct SpritePalette *palette)
{
    static struct SpritePalette sOutfitSpritePalette;
    u8 outfit = GetPlayerOutfit();
    enum Gender gender;

    if (outfit == OUTFIT_ORIGINAL)
        return palette;

    if (palette->tag == OBJ_EVENT_PAL_TAG_BRENDAN)
        gender = MALE;
    else if (palette->tag == OBJ_EVENT_PAL_TAG_MAY)
        gender = FEMALE;
    else
        return palette;

    sOutfitSpritePalette.data = sOutfitPalettes[outfit][gender];
    sOutfitSpritePalette.tag = palette->tag;
    return &sOutfitSpritePalette;
}


// ---------------------------------------------------------------------------
// Trainer sprites (battle back pic, battle front pic, trainer card, rival...)
//
// The large Brendan / May trainer pictures use the same palette layout as the
// overworld sprites (index 10-11 = hat, 12-13 = accents, 5-8 = clothes...), so
// the outfit's colours can be reused. Wherever an outfit changes a colour from
// the original overworld palette, the trainer palette gets that colour too,
// adjusted by how much lighter or darker the trainer picture's own shade is.
// Colours the outfit does not change (hair, most skin) stay exactly as they are.
// ---------------------------------------------------------------------------

static s32 GetColorBrightness(u16 color)
{
    u32 r = color & 31;
    u32 g = (color >> 5) & 31;
    u32 b = (color >> 10) & 31;

    return (r * 77 + g * 150 + b * 29) >> 8;
}

static u16 ShiftColorBrightness(u16 color, s32 delta)
{
    s32 r = (color & 31) + delta;
    s32 g = ((color >> 5) & 31) + delta;
    s32 b = ((color >> 10) & 31) + delta;

    r = (r < 0) ? 0 : (r > 31) ? 31 : r;
    g = (g < 0) ? 0 : (g > 31) ? 31 : g;
    b = (b < 0) ? 0 : (b > 31) ? 31 : b;
    return RGB(r, g, b);
}

const u16 *Outfit_GetTrainerPalette(enum TrainerPicID trainerPic, const u16 *original)
{
    static u16 sTrainerPalettes[GENDER_COUNT][16];
    u8 outfit = GetPlayerOutfit();
    const u16 *classic;
    enum Gender gender;
    u32 i;

    if (outfit == 0 || original == NULL) // 0 = the original outfit
        return original;

    if (trainerPic == TRAINER_PIC_BRENDAN)
    {
        gender = MALE;
        classic = gObjectEventPal_Brendan;
    }
    else if (trainerPic == TRAINER_PIC_MAY)
    {
        gender = FEMALE;
        classic = gObjectEventPal_May;
    }
    else
    {
        return original;
    }

    for (i = 0; i < 16; i++)
    {
        u16 outfitColor = sOutfitPalettes[outfit][gender][i];

        if (outfitColor == classic[i])
            sTrainerPalettes[gender][i] = original[i];
        else
            sTrainerPalettes[gender][i] = ShiftColorBrightness(outfitColor, GetColorBrightness(original[i]) - GetColorBrightness(classic[i]));
    }
    return sTrainerPalettes[gender];
}
