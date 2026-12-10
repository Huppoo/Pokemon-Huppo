#ifndef GUARD_OUTFIT_H
#define GUARD_OUTFIT_H

#include "sprite.h"
#include "constants/outfit.h"
#include "constants/trainers.h"

u8 GetPlayerOutfit(void);
void SetPlayerOutfit(u8 outfit);
void SetPlayerOutfitFromResult(void); // special: uses gSpecialVar_Result
void GetPlayerOutfitToResult(void);   // special: puts the outfit in gSpecialVar_Result

// Used by event_object_movement.c: returns the outfit palette instead of the
// normal one when the player's Brendan / May palette is being loaded.
const struct SpritePalette *Outfit_ApplyToSpritePalette(const struct SpritePalette *palette);

// Used by data.h: returns the outfit-coloured palette for the Brendan / May
// trainer pictures, or the original palette for every other trainer.
const u16 *Outfit_GetTrainerPalette(enum TrainerPicID trainerPic, const u16 *original);

#endif // GUARD_OUTFIT_H
