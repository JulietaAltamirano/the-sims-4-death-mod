# Game files

Verified facts about the game's internal code. See [the index](../internals.md).

## Script archives

Located in `Data/Simulation/Gameplay/` inside the game installation.

| Archive | `.pyc` files |
| --- | --- |
| `base.zip` | 420 |
| `core.zip` | 121 |
| `simulation.zip` | 2,725 |

File paths quoted in this document are relative to the archive root and prefixed with the archive name, for example
`simulation/interactions/utils/death.py`.

## Decompiled code

The decompiled code is EA's property: keep it outside this repository and do not commit it.

- Of the 3,266 files, 3,054 produce syntactically valid Python 3.7. The other 212 are partial and have a `.pyasm` disassembly next to them.
- Valid syntax does not prove that the output matches the original logic. Check a method against its bytecode before relying on it.

## Combined tuning

Read on 2026-12-17 from the files of build `1.130.87.1020`.

- The game ships its tuning as a combined tuning resource, type `0x62E94D38`.
- In `Data/Simulation/SimulationFullBuild0.package` it is plain XML. In `Data/Simulation/SimulationDeltaBuild0.package` it is a
  binary `PackedXmlDocument` (DATA format), and that is the one that applies.
- Both give the same values for the tuning compared: the age test of `death_Fire`.

## Package files

Checked on 2026-12-14 against the files of build `1.130.84.1020`. A `.package` uses the DBPF 2.1 format, and the game loads
resources compressed with zlib.

| Resource | Type | Group in a mod package | Instance |
| --- | --- | --- | --- |
| Interaction tuning | `0xE882D22F` | `0` | Tuning id |
| Pie menu category tuning | `0x03E9D964` | `0` | Tuning id |
| Pie menu category SimData | `0x545AC67A` | `0x00E9D967` | Id of its category tuning |
| String table (STBL version 5) | `0x220557DA` | `0x80000000` | Language in the top byte |

- The language byte of each table is in [Language bytes](#language-bytes).
- The game's own string tables use group `0`.
- Category names, parents and order are exported to the client (`ExportModes.All` in
  `simulation/interactions/pie_menu_category.py`), so a category needs a SimData next to its tuning.
- SimData column hashes are the FNV-1 32-bit hash of the column name in lowercase.
- The SimData and string table layouts were checked by rebuilding, byte for byte, a Spanish string table of the game and the 274
  pie menu categories that have no icons or other extras.

## Language bytes

Read on 2026-12-31 from the `Strings_*.package` files of build `1.130.87.1020`: the top byte of each table's instance is its
language. These 18 are also the languages that the game's installer lists.

| Language | Byte | Language | Byte | Language | Byte |
| --- | --- | --- | --- | --- | --- |
| `en_US` | `0x00` | `fi_FI` | `0x06` | `no_NO` | `0x0E` |
| `zh_CN` | `0x01` | `fr_FR` | `0x07` | `pl_PL` | `0x0F` |
| `zh_TW` | `0x02` | `de_DE` | `0x08` | `pt_BR` | `0x11` |
| `cs_CZ` | `0x03` | `it_IT` | `0x0B` | `ru_RU` | `0x12` |
| `da_DK` | `0x04` | `ja_JP` | `0x0C` | `es_ES` | `0x13` |
| `nl_NL` | `0x05` | `ko_KR` | `0x0D` | `sv_SE` | `0x15` |

A mod's table with the byte of `en_US`, `es_ES` or `it_IT` was confirmed in-game to be used with the game in that language. The
other bytes were not tried in-game.
