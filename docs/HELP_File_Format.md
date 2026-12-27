# The MMBasic `help.txt` file format

MMBasic's `HELP` command reads its text from a plain file called `help.txt` on
the SD card or the internal flash drive. A reference file is supplied with the firmware, but you can edit
it or write your own — for a library you maintain, for your own notes, or in
another language.

This page is the complete format. It is short, because the reader in the
firmware is short, but a few of the rules are unforgiving: break them and a
topic simply never appears.

## Installing the file

`HELP` looks in two places, in this order:

1. `B:/PicoMite/help.txt` — the SD card, if configured and present.
2. `A:/help.txt` — the internal flash drive. LittleFS is case sensitive, so use
   lower case for the file name.

The SD file takes precedence for all topics. Remove or rename it to use the
reference on A: again. If neither file is available, HELP reports
`No B:/PicoMite/help.txt or A:/help.txt`.

Choose a file from this repository and name the installed copy `help.txt`.
All three versions cover the same topics.

| File | Approximate size | Contents |
|---|---|---|
| [help.txt](help.txt) | 645 KiB | Full descriptions and examples |
| [helpmin.txt](helpmin.txt) | 280 KiB | Syntax and short summaries |
| [helptiny.txt](helptiny.txt) | 110 KiB | Mainly syntax |

On a PicoCalc, create the `PicoMite` folder at the root of the SD card
and put the file there. Back up any existing help file first.

For a copy that works without the card, check the free bytes on `A:`.
Leave space for your programs and [editor drafts](FM_User_Manual.md#picocalc-drafts).
With the SD file in place, use

```basic
DRIVE "A:"
PRINT MM.INFO(FREE SPACE)
```

If the file fits and you want to install it on `A:`, use

```basic
COPY "B:/PicoMite/help.txt" TO "A:/help.txt"
```

You can also send the file over the serial link with `XMODEM RECEIVE "A:/help.txt"`
or use TFTP on a WiFi build with TFTP enabled.

## Using HELP

```basic
HELP PRINT
HELP MATH FFT
HELP MM.INFO(OPTION)
```

Quotes are not needed: everything after `HELP ` on the line is taken as the
name, spaces included.

The name must match a topic **exactly**. Use wildcards to explore.

| You type | You get |
|---|---|
| `HELP MATH*` | every topic whose name begins with MATH |
| `HELP *SPRITE*` | every topic with SPRITE anywhere in the name |
| `HELP ???` | every three-character name |
| `HELP OPTION ?????` | OPTION plus any five-character word |

`*` stands for any number of characters, `?` for exactly one. Case does not
matter. If nothing matches, nothing at all is printed — try a wildcard.

## The file format

A topic is a header line starting with `~`, followed by its text. The text runs
until the next `~`:

```
~PIXEL
PIXEL x, y [,c]

Draws a single pixel on the display at the coordinates x, y using the
colour c.  If c is not specified the current foreground colour is used.
See also: PIXEL(), LINE, BOX
```

The header is the topic **name** and nothing else — `~PIXEL`, not
`~PIXEL x, y [,c]`. The match is against the whole header, so a header that
carries the argument list can only be found by someone who types the argument
list too. Put the syntax on the first line of the body instead, where it is
printed but not matched.

Everything else is free text and is printed as written, except that each line
is re-wrapped to the width of your console or display, breaking at spaces. A
line laid out as a table will therefore re-wrap on a narrow screen; that is
normal and the reference file accepts it.

### Rules

1. **Line endings.** This reader accepts CRLF and LF. Use CRLF if the same
   file needs to work with older firmware.
2. **Keep lines under 250 characters.** The reader has a fixed 256-byte line
   buffer. Long paragraphs are fine — just break them across lines and let the
   firmware re-wrap them.
3. **Use 7-bit ASCII for topic names.** Body text may also use CP437
   box-drawing bytes `0xB3` through `0xDA`. Avoid UTF-8 punctuation and
   backticks (displayed as a degree sign).
4. **No trailing spaces on a `~` line.** `~PIXEL ` is a different name from
   `~PIXEL` and nobody will ever type it.
5. **A body line must not start with `~`.** It would be taken as the start of
   the next topic and the rest of your text would be lost. Indent it by one
   space if you need a leading tilde.
6. **One header per topic.** Two `~` lines in a row do not make an alias: if the
   first one matches, the body stops immediately at the second. To make a second
   name work, give it its own short topic pointing at the first:

   ```
   ~COLOR
   COLOR is the American spelling.

   Described under:  HELP COLOUR
   ```

### Naming topics

Name a topic after the family it belongs to, most general word first — `MATH`,
`MATH FFT`, `MATH FFT INVERSE`. That way `HELP MATH` finds the overview and
`HELP MATH*` lists the whole family. Names that begin with the argument, or
that read as a sentence, are effectively unreachable.

Long entries pause with `PRESS ANY KEY`, so a topic of one or two screens reads
best. Anything longer belongs in the User Manual, which the topic can point at.

## Regenerating the supplied file

[The generator](../tools/gen_help.py) combines the Word user manual,
supplementary guides and hand-written topics such as `CPU BOOTLOADER`.
Use Python 3 with `python-docx` installed. From the repository root, run

```
python tools/gen_help.py            # docs/help.txt      - full text
python tools/gen_help.py --short    # docs/helpmin.txt   - syntax + summary
python tools/gen_help.py --tiny     # docs/helptiny.txt  - syntax only
python tools/help_lint.py docs/help.txt
python tools/help_lint.py docs/helpmin.txt
python tools/help_lint.py docs/helptiny.txt
```

The [checker](../tools/help_lint.py) expects CRLF for compatibility.
It also lets you preview a search without a board.

```
python tools/help_lint.py docs/help.txt --lookup "MATH*"
```
