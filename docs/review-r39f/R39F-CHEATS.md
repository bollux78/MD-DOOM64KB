# R39f-cheats

Historical R39f (e396c1c) with one additional **Cheats** entry in the existing
main menu. This derivative is deliberately identified separately from the
original ROM. Original source branches and historical binaries are preserved.

## Use

Start a game, press **Start**, select **Cheats** and press **A**.
Use the D-pad to select an action and **A** to apply it. **B** returns to the
existing main menu; **Start** closes menus and returns to the game.

- God Mode and No Clipping toggle on/off and display their current state.
- Weapons Ammo Keys grants the weapons supported by this port, full ammo,
  armour and all three keys. Weapons and Ammo leaves keys unchanged.
- Chainsaw, timed Invulnerability, Berserk, Invisibility, Radiation Suit,
  Full Map and Light Goggles reuse the original keyboard-cheat effects.
- Next Level invokes the original level-exit action and its intermission.
- Show Ending invokes the original episode finale.

Cheats require a living player in an active, non-demo game. They do not add
weapons absent from the original port. God Mode is different from the timed
Invulnerability power-up. Start a fresh game to clear grants as in the
original game; level transitions retain effects according to original rules.

## Preserved features

The 38x22 cell renderer (8x8 screen pixels per sample), original geometry,
Off/Checker/Vertical dithering, all nine episode-1 maps, soundtrack, sound
effects, title/intermission/finale art and the existing controls are retained.
Default dithering remains Checker; select Vertical in Options if desired.
No Pair-H/Pair-V or later R128 presentation has been imported.

## Validation and provenance

MANIFEST.json identifies the exact source commit, historical base, ROM size,
SHA-256 and validation result. Automated tests inject only the emulated SGDK
joypad state and operate the ordinary menus; player ABI offsets are compiled
as a separate test object and are not linked into the shipping ROM.
Runtime checks cover the title-screen guard, toggles, grants, six power-ups,
return navigation, dithering, music/SFX, intermission and episode finale.
This is a focused emulator regression, not a full campaign playthrough or a
physical-hardware certification. Test the separately named ROM on hardware.
