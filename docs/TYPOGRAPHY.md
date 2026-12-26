# Beonux typography

Beonux Sans is the system face. Its upright and italic cuts use the optical-size and weight masters from Inter 4.1, with a tailed lowercase l and a spurred capital G selected for Beonux. The optical size changes from 14 to 32 points. Beonux redraws the Latin X and x with a detached upper-right arm. The terminal follows the italic’s slant and its opening grows in the small-text cuts. Accents sit over the same base drawing. Keep the multiplication sign and visually similar Greek and Cyrillic letters on their own skeletons. Both cuts support weights from 100 to 900.

Beonux Edition carries the geometric brand lettering. Use the supplied vector wordmark for the logo. A product name within a sentence follows the type of the sentence.

| Role | Family | Size / line height | Weight |
| --- | --- | --- | --- |
| Website title | Beonux Sans | 40 / 44 px on desktop, 32 / 36 px on phones | 600 |
| Reading text | Beonux Sans | 17 / 28 px on desktop, 16 / 26 px on phones | 400 |
| Navigation and controls | Beonux Sans | 15 / 20 px on the website, theme sizes on the desktop | 500–550 |
| Clock, time zone and small hints | Beonux Sans Caption | Theme small size | 400–600 |
| Settings navigation | Beonux Sans Compact | Theme label size, with wrapping | 500 |
| Brand inscription | Beonux Edition | 28 px and above | 600–700 |
| Code and terminal | Beonux Sans Mono | User preference | 400 |

Enable automatic optical sizing on the web. Keep tracking neutral for reading and labels, and set headline tracking to −0.02 em. Use tabular figures for changing numeric values. Preserve the user's choice of desktop font and keep system fallbacks for other scripts.

## Build Beonux Sans

Download the matching [Inter 4.1 masters](https://github.com/rsms/inter/tree/v4.1/docs/font-files) as `InterVariable.woff2` and `InterVariable-Italic.woff2` into one directory. The builder verifies their SHA-256 digests before it writes any font for that style.

```sh
uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python scripts/build-sans-font.py ./masters /tmp/beonux-sans
```

Distribute upright and italic for Sans, Caption and Compact as TrueType for the desktop and WOFF2 for the website, wiki and press site. Caption and Compact keep weight variation from 100 to 900 and use the 14-point optical master. Caption adds spacing around letters. Compact adjusts sidebearings and the interior spans of M, W, m and w. The static cuts are for press documents. They use the text optical master for paragraphs and the display master for covers. Include the [Beonux Sans OFL notice](../mkosi.extra/usr/share/licenses/beonux-sans/OFL.txt). Proof UI copy such as “Intel”, “Illustration” and “12:08”, and French text such as “À l’œuvre”, in Dusk and Porcelain.

## Build Beonux Sans Mono

Beonux Sans Mono is the fixed-width cut for terminals and code, in Regular, Bold, Italic and Bold Italic. Every character fills one 1229-unit cell. A letter takes its heights from the wanted weight and its widths from a heavier or lighter one, so narrowed stems keep their thickness. Slabs carry i, j, l and I across the cell, and zero is slashed. Lines and blocks from U+2500 to U+259F are drawn to join between cells.

```sh
uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python scripts/build-mono-font.py mkosi.extra/usr/share/fonts/beonux-sans /tmp/beonux-sans-mono
```

## What the golden ratio governs

The recommended synthetic superscript and subscript squares in every Beonux font use one em divided by φ, rounded to the nearest font unit. This gives 618 units on the 1000-unit Display and Edition grids, and 1266 on the 2048-unit Sans grid. Native superscript glyphs and application-specific layout have their own positioning.

The horizontal cut in the Sans X and x uses letter height divided by φ⁶. Caption and Compact use height divided by φ⁵ to keep the counter open at small sizes. The grid tolerance is two font units at the measured outline masters and static cuts. The variable font interpolates between masters. The original Beonux Display and Edition brand lettering retains its own crossing.

### Reproduce the checks

From the repository root, put the Lean toolchain in `proofs/lean-toolchain`, HarfBuzz utilities and Python with fontTools and Brotli on your path.

```sh
make prove-fonts
python3 scripts/verify-sans-font.py ./masters /tmp/beonux-sans
python3 scripts/proof-system-type.py /tmp/beonux-type-proof
```

The first command extracts script sizes, the basic Latin upper- and lowercase glyph measurements, and Sans crossing coordinates from the packaged fonts. Lean proves that the nearest golden minor is unique and checks the extracted values with integer arithmetic. The extractor rejects variable script-size overrides. It accepts additional font directories to cover the shell, websites and print deliveries and rejects different files under the same release filename. The fontTools decoder and the extractor form the boundary between the font bytes and the Lean statements.

The second command shapes “BEONUX”, “Beonux” and “beonux”, accented X and x, and the Croatian capital, titlecase and lowercase digraphs. It checks precomposed and decomposed accents, tabular clock widths and independent Greek, Cyrillic and mathematical signs. The [compact-label fixture](typography-labels.tsv) uses English, German and French settings messages. It measures every label at 14 px, weight 500 and a 144 px text budget. Keep long labels free to wrap, including after users enlarge text.

### Languages and displays

Beonux Sans draws Latin, Greek and Cyrillic. Every other writing system has its own font in the family, such as Beonux Sans Arabic, Beonux Sans JP and Beonux Sans Emoji, so the main font stays small. There are 170 of them, about 97 MB, in the [beonux-fonts package](../packages/beonux-fonts/PKGBUILD). Each is adapted from the open-licensed Noto design named in its description record. [The list](../scripts/script-fonts.tsv) pins every source by address and SHA-256.

The builder leaves out what Beonux Sans already draws, matches the size to its x-height, keeps the weight axis and renames the font with its authors and licence. East Asian characters keep their full square. Tibetan and a few historic scripts come from Noto Serif, because Noto has no sans design for them.

```sh
uv run --no-project --with fonttools==4.69.1 python scripts/build-script-fonts.py fetch /tmp/designs
uv run --no-project --with fonttools==4.69.1 python scripts/build-script-fonts.py build /tmp/designs /tmp/beonux-sans-languages
```

The Linux proof uses fontconfig and Pango/Cairo to match 36 language or symbol samples in all three Sans families and render Dusk and Porcelain at 1×, 1.25×, 1.5×, 2× and 3×. Run it in a Niri session to record the attached outputs alongside the rasters.

For physical acceptance, compare the clock, accented labels and the launcher on a 1080p panel at 100%, the Intel MacBook Air Retina panel at its usual scale, and a 4K panel at 150% and 200%. Drag Settings between displays, enlarge text to 150% and 200%, switch theme and inspect the cut, diacritics, wrap and focus at normal viewing distance. Record panel model, output scale, text scale and any clipping. This pass requires real displays.

## Build Beonux Edition

The master is the original [Beonux Display variable font](../mkosi.extra/usr/share/fonts/beonux-display/beonux-display-variable.ttf). The [Edition drawing and build source](../scripts/build-edition-font.py) defines new glyphs, their positions, the weight masters and optical kerning.

From the root of this repository, run the following command with uv installed.

```sh
uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python scripts/build-edition-font.py /tmp/beonux-edition
```

Copy the TTF into the image font directory and the standalone shell's bundled fonts. Copy WOFF2 to the website, wiki and press site. The complete press kit includes the fonts and their licence. Compare each distributed file with the corresponding build output using `cmp`. Review “AVANT”, “Qu’est-ce qui change ?”, “Un cœur à l’œuvre” and “ÉÈÊËÇ Œ œ À” at phone and desktop sizes in Dusk and Porcelain.

The underlying Beonux Display family, its wordmark and the original headline scale are documented in the [Beonux Design Guidelines 0.0.4](https://cloudcdn.pro/beonux-icons/v1/documents/beonux-design-guidelines-0.0.4.pdf).
