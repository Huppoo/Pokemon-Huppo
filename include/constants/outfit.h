#ifndef GUARD_CONSTANTS_OUTFIT_H
#define GUARD_CONSTANTS_OUTFIT_H

// Outfit ids. Add new outfits before OUTFIT_COUNT, then add a palette row for
// them in src/outfit.c and an entry in data/scripts/outfit.inc.
#define OUTFIT_CLASSIC  0   // the normal Brendan / May colours
#define OUTFIT_OCEAN    1
#define OUTFIT_SUNSET   2
#define OUTFIT_FROST    3
#define OUTFIT_AURORA   4
#define OUTFIT_COUNT    5

// The save variable that remembers the chosen outfit.
#define VAR_PLAYER_OUTFIT VAR_UNUSED_0x4083

#endif // GUARD_CONSTANTS_OUTFIT_H
