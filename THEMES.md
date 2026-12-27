# Theme configuration

Default: **Green Phosphor** — foreground `#39FF14`, background `#050905`.

| Theme | Foreground | Background |
|---|---|---|
| Green Phosphor | `#39FF14` | `#050905` |
| Amber Terminal | `#FFBF00` | `#0B0802` |
| Ice Blue | `#7DF9FF` | `#03090D` |
| Rose Terminal | `#FF4F87` | `#0D0308` |

To switch themes, replace the foreground/background values in `scripts/update_profile.py` and all starter SVGs. The generated SVGs inherit the script palette; `assets/terminal-header.svg` is hand-authored, so update its filter, scanline, text and stroke colors separately. Search the repository for `#39FF14` and `#050905` to update all palette references. Preserve high contrast.
