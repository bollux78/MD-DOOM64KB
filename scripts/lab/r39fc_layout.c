#include "compiler.h"
#include "d_player.h"
#include <stddef.h>
/* Test-only object: compiled separately and NEVER linked into the ROM. */
const uint16_t r39fc_layout[] = {
    offsetof(player_t, mo), offsetof(player_t, playerstate),
    offsetof(player_t, health), offsetof(player_t, armorpoints),
    offsetof(player_t, armortype), offsetof(player_t, powers),
    offsetof(player_t, cards), offsetof(player_t, backpack),
    offsetof(player_t, weaponowned), offsetof(player_t, ammo),
    offsetof(player_t, maxammo), offsetof(player_t, cheats),
    sizeof(player_t), sizeof(boolean), sizeof(playerstate_t),
    NUMPOWERS, NUMCARDS, NUMWEAPONS, NUMAMMO,
    offsetof(mobj_t, x), offsetof(mobj_t, y), offsetof(mobj_t, flags)
};
