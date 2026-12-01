#ifndef M_CHEAT_H
#define M_CHEAT_H

#include <stdint.h>

#include "d_event.h"

boolean C_Responder (event_t *ev);

/* IDs match the historical keyboard cheat table in m_cheat.c. */
enum {
    R39FC_CHAINSAW, R39FC_GOD, R39FC_KEYS, R39FC_AMMO, R39FC_NOCLIP,
    R39FC_INVULNERABILITY, R39FC_BERSERK, R39FC_INVISIBILITY,
    R39FC_RADIATION, R39FC_MAP, R39FC_LIGHT, R39FC_NEXT, R39FC_END
};
boolean C_CheatAllowed(void);
boolean C_ExecuteCheat(int16_t which);


#endif // M_CHEAT_H
