#!/bin/sh
# /brag's tests. Run them inside the brag-tools image, never on the host:
#
#   docker run --rm --shm-size=4g -v "$PWD":/repo -w /repo brag-tools:0.8.91-r4 sh tests/run-tests.sh
#
# For each page in tests/compositions/ and the skill's own starters, it builds a composition from
# the image's blank template with the current engine (skills/brag/assets/launch) and the Geist
# font, then checks four things:
#   1. hyperframes lint passes;
#   2. hyperframes check, sampled at every tween boundary, finds no errors and no warnings;
#   3. every statement can be read (launch_events.cjs --strict);
#   4. the same frames drawn forward, backward and shuffled look the same (seek-test.cjs).
# Pages with scenes of their own (free, film) are also looked at with `look`, whose frame-order check
# compares pixels, and a page built to fail (unsafe) must be caught by it. `studio` makes a whole film
# from the free starter: fonts, sound, look, film. `typing` holds the typing to the sound it has always
# had, and `flash` tries the flash check on small generated clips: three to catch, three to pass.
# The results stay in tests/.work/<name>/ (ignored by Git). Fonts are downloaded, so the container
# needs the network.
set -u
# One container runs many commands here. With an update check on, the pinned Hyperframes installs
# a newer version in the background as soon as no hyperframes command is running, and the next
# script fails to load its files. Keep the pinned version.
export HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1
cd "$(dirname "$0")/.."
WORK=tests/.work
SKILL=skills/brag
rm -rf "$WORK" && mkdir -p "$WORK"
if ! python3 "$SKILL/scripts/fetch_fonts.py" --font "Geist:600" --out "$WORK/fonts" >/dev/null; then
  echo "could not download the Geist font: the container needs the network"
  exit 1
fi
failed=0

# build_page <name> <page>: the blank template with the current engine, the font and the page, in $dir
build_page() {
  name=$1 page=$2
  dir="$WORK/$name"
  cp -R /opt/brag/templates/landscape "$dir"
  mkdir -p "$dir/assets/launch" "$dir/assets/fonts"
  cp "$SKILL"/assets/launch/*.js "$SKILL"/assets/launch/*.css "$dir/assets/launch/"
  cp "$WORK/fonts/geist-600-normal-latin.woff2" "$dir/assets/fonts/"
  cp "$page" "$dir/index.html"
}

test_page() {
  seconds=$3
  build_page "$1" "$2"
  if [ -n "$seconds" ]; then
    # the example plays a music bed and a typing track: silent files of the right length
    mkdir -p "$dir/assets/music" "$dir/assets/sfx"
    ffmpeg -v error -f lavfi -i anullsrc=r=48000:cl=stereo -t "$seconds" -y "$dir/assets/music/score-ducked.wav"
    cp "$dir/assets/music/score-ducked.wav" "$dir/assets/sfx/typing.wav"
  fi
  echo "== $name"
  if (cd "$dir" && hyperframes lint > lint.txt 2>&1); then echo "   lint: ok"; else echo "   lint: FAILED"; cat "$dir/lint.txt"; failed=$((failed + 1)); fi
  (cd "$dir" && hyperframes check --json --at-transitions > check.json 2> check.err)
  python3 "$SKILL/scripts/check_summary.py" "$dir/check.json" > "$dir/check.txt"
  if head -1 "$dir/check.txt" | grep -q "0 errors, 0 warnings"; then echo "   $(head -1 "$dir/check.txt")"
  else echo "   check: FAILED"; cat "$dir/check.txt"; failed=$((failed + 1)); fi
  if node "$SKILL/scripts/launch_events.cjs" "$dir/index.html" --strict > "$dir/reading.txt" 2>&1; then echo "   reading time: $(grep -E 'statements' "$dir/reading.txt" | tail -1)"
  else echo "   reading time: FAILED"; cat "$dir/reading.txt"; failed=$((failed + 1)); fi
  if node tests/seek-test.cjs "$dir/index.html" 0.2 > "$dir/seek.txt" 2>&1; then echo "   frame order: $(tail -1 "$dir/seek.txt")"
  else echo "   frame order: FAILED"; tail -30 "$dir/seek.txt"; failed=$((failed + 1)); fi
}

# the film's folder the way brag.sh makes it: composition/, tools/, and `b` replaced by studio.py itself
studio() { (cd "$1" && shift && python3 "$OLDPWD/$SKILL/scripts/studio.py" "$@"); }
as_film() { rm -rf "$WORK/$1-film"; mkdir -p "$WORK/$1-film/tools"; cp -R "$WORK/$1" "$WORK/$1-film/composition"; }

# a page with a canvas or WebGL: its frames compared by pixels, which seek-test.cjs can't see
test_look() {
  as_film "$1"
  if studio "$WORK/$1-film" look --strict > "$WORK/$1/look.txt" 2>&1; then echo "   look: $(grep '^order' "$WORK/$1/look.txt"); $(grep '^took' "$WORK/$1/look.txt")"
  else echo "   look: FAILED"; cat "$WORK/$1/look.txt"; failed=$((failed + 1)); fi
}

# the page built to fail: passing it is the failure
test_unsafe() {
  build_page unsafe tests/compositions/unsafe.html
  echo "== unsafe (must be caught)"
  as_film unsafe
  studio "$WORK/unsafe-film" look --strict > "$dir/look.txt" 2>&1
  if [ $? -eq 1 ] && grep -q "^ORDER" "$dir/look.txt"; then echo "   look: caught a canvas that remembers its last frame"
  else echo "   look: ORDER NOT CAUGHT"; cat "$dir/look.txt"; failed=$((failed + 1)); fi
  if grep -q "SHORT by" "$dir/look.txt" && grep -q "One half.*NEVER WHOLE" "$dir/look.txt"; then echo "   look: caught both texts nobody could read"
  else echo "   look: READING NOT CAUGHT"; cat "$dir/look.txt"; failed=$((failed + 1)); fi
  if grep -q "One half.*NEVER WHOLE: .*opacity\|One half.*NEVER WHOLE: .*never all shown\|One half.*NEVER WHOLE: .*in the frame" "$dir/look.txt"; then echo "   look: said why"
  else echo "   look: DID NOT SAY WHY"; failed=$((failed + 1)); fi
  studio "$WORK/unsafe-film" film > "$dir/film.txt" 2>&1
  if [ $? -ne 0 ] && grep -q "not rendered" "$dir/film.txt" && [ ! -f "$WORK/unsafe-film/brag.mp4" ]; then echo "   film: refused to render it"
  else echo "   film: DID NOT REFUSE"; cat "$dir/film.txt"; failed=$((failed + 1)); fi
}

# a film whose drawing throws an error for a third of a second: seen by look, refused by film
test_broken() {
  echo "== broken (must be caught)"
  dir="$WORK/broken"; mkdir -p "$dir/tools"
  cp -R /opt/brag/templates/landscape "$dir/composition"
  mkdir -p "$dir/composition/assets/launch"
  cp "$SKILL"/assets/launch/*.js "$SKILL"/assets/launch/*.css "$dir/composition/assets/launch/"
  # the Film() call in a file of its own, loaded before the page has a root element: it has to wait for it
  sed -n '/^      Film({/,/^      });/p' "$SKILL/assets/launch/film.html" | sed 's/film.draw((t) => {/film.draw((t) => { if (t > 4 \&\& t < 4.33) nothing.here = 1;/' > "$dir/composition/main.js"
  sed -e '/^      Film({/,/^      });/d' -e 's#  </head>#    <script src="main.js"></script>\n  </head>#' "$SKILL/assets/launch/film.html" > "$dir/composition/index.html"
  studio "$dir" look --strict > "$dir/look.txt" 2>&1
  if [ $? -eq 1 ] && grep -q "^ERROR .*film.draw failed at 4" "$dir/look.txt" && grep -q "The words are {typed}" "$dir/look.txt"; then echo "   look: caught the error, in a film that starts from a file of its own"
  else echo "   look: ERROR NOT CAUGHT"; cat "$dir/look.txt"; failed=$((failed + 1)); fi
  studio "$dir" film > "$dir/film.txt" 2>&1
  if [ $? -ne 0 ] && grep -q "not rendered: fix the errors" "$dir/film.txt" && [ ! -f "$dir/brag.mp4" ]; then echo "   film: refused to render it"
  else echo "   film: DID NOT REFUSE"; cat "$dir/film.txt"; failed=$((failed + 1)); fi
}

# a whole film from the free starter, the way an agent makes one
test_studio() {
  echo "== studio"
  dir="$WORK/studio"; mkdir -p "$dir/tools"
  cp -R /opt/brag/templates/landscape "$dir/composition"
  mkdir -p "$dir/composition/assets/launch"
  cp "$SKILL"/assets/launch/*.js "$SKILL"/assets/launch/*.css "$dir/composition/assets/launch/"
  cp "$SKILL/assets/launch/film.html" "$dir/composition/index.html"
  cp tests/studio-sound.json "$dir/tools/sound.json"
  ok=1
  cp tests/studio-data.json "$dir/composition/assets/data.json"
  (cd "$dir" && python3 "$OLDPWD/$SKILL/scripts/edit.py" composition/index.html < "$OLDPWD/tests/studio-edits.txt") > "$dir/edit.txt" 2>&1 || ok=0
  studio "$dir" fonts "Geist:600" > "$dir/fonts.txt" 2>&1 || ok=0
  sed -i 's/--lt-font: sans-serif/--lt-font: "Geist"/' "$dir/composition/index.html"
  studio "$dir" sound > "$dir/sound.txt" 2>&1 || ok=0
  studio "$dir" look > "$dir/look.txt" 2>&1 || ok=0
  studio "$dir" film --out plain.mp4 --quality draft > "$dir/plain.txt" 2>&1 || ok=0
  studio "$dir" film --poster 4.5 > "$dir/film.txt" 2>&1 || ok=0
  if [ "$ok" -eq 1 ] && python3 tests/studio-check.py "$dir"; then :; else echo "   studio: FAILED"; cat "$dir"/*.txt; failed=$((failed + 1)); fi
}

# a script can't hold the words "</script": the renderer puts it inside the page, and they would end it there
test_kit_files() {
  echo "== kit files"
  if grep -l '</script' "$SKILL"/assets/launch/*.js; then echo "   FAILED: a </script> inside the files above"; failed=$((failed + 1)); else echo "   no </script> inside them: ok"; fi
}

# the typing is the owner's signature: the same events must keep giving the same sound
test_typing() {
  echo "== typing"
  dir="$WORK/typing"; mkdir -p "$dir"
  python3 "$SKILL/scripts/typing_track.py" --one "$dir/key.wav" > /dev/null
  python3 "$SKILL/scripts/typing_track.py" tests/typing-events.json --out "$dir/typing.wav" > "$dir/typing.txt"
  node tests/typing-rhythm.cjs "$SKILL" > "$dir/rhythm.txt" 2>&1
  (cd "$dir" && sha256sum key.wav typing.wav rhythm.txt) > "$dir/now.txt"
  if cmp -s "$dir/now.txt" tests/typing.sha256; then echo "   the key, a track of keys and the words' rhythm: unchanged"
  else echo "   typing: CHANGED"; diff tests/typing.sha256 "$dir/now.txt"; failed=$((failed + 1)); fi
}

# the flash check on clips with a known answer: <name> <caught|ok> <brightness of each pixel, or red>
test_flash() {
  dir="$WORK/flash"; mkdir -p "$dir"
  echo "== flash"
  gray() { ffmpeg -v error -y -f lavfi -i "color=c=black:s=640x360:r=30:d=3" -vf "geq=lum='$2':cb=128:cr=128" -pix_fmt yuv420p "$dir/$1.mp4"; }
  gray full-6hz "if(lt(mod(N,5),2.5),235,16)"
  gray corner-6hz "if(lt(X,200)*lt(Y,115)*lt(mod(N,5),2.5),235,16)"
  gray full-2hz "if(lt(mod(N,15),7.5),235,16)"
  gray tiny-6hz "if(lt(X,60)*lt(Y,40)*lt(mod(N,5),2.5),235,16)"
  gray faint-6hz "if(lt(mod(N,5),2.5),60,45)"
  ffmpeg -v error -y -f lavfi -i "color=c=0x202020:s=640x360:r=30:d=3" -f lavfi -i "color=c=0xc00000:s=640x360:r=30:d=3" \
    -filter_complex "[0][1]overlay=enable='lt(mod(n,6),3)'" -pix_fmt yuv420p "$dir/red-5hz.mp4"
  for c in full-6hz:1 corner-6hz:1 red-5hz:1 full-2hz:0 tiny-6hz:0 faint-6hz:0; do
    python3 "$SKILL/scripts/flash_check.py" "$dir/${c%:*}.mp4" > "$dir/${c%:*}.txt" 2>&1
    got=$?
    if [ "$got" -eq "${c#*:}" ]; then echo "   ${c%:*}: $( [ "$got" -eq 1 ] && echo caught || echo passes ): $(tail -1 "$dir/${c%:*}.txt")"
    else echo "   ${c%:*}: WRONG (exit $got)"; cat "$dir/${c%:*}.txt"; failed=$((failed + 1)); fi
  done
}

# `sh tests/run-tests.sh marks backdrops` runs only the pages named; with no names, all of them
ONLY=" $* "
wanted() { case "$ONLY" in "  "|*" $1 "*) return 0 ;; *) return 1 ;; esac; }
run_page() { if wanted "$1"; then test_page "$@"; fi; }

run_page kit tests/compositions/kit.html ""
run_page transitions tests/compositions/transitions.html ""
run_page marks tests/compositions/marks.html ""
run_page backdrops tests/compositions/backdrops.html ""
run_page tour "$SKILL/assets/launch/tour.html" ""
run_page compare "$SKILL/assets/launch/compare.html" ""
run_page free tests/compositions/free.html ""
if wanted free; then
  test_look free
  # the label's lines are separate blocks: they must not run together into one word
  if grep -qE "^ +1 .* 4 +[0-9.]+ +[0-9.]+ +[0-9.]+ +ok +Fourteen birds, one wire" "$WORK/free/reading.txt"; then echo "   word count: ok"
  else echo "   word count: FAILED"; cat "$WORK/free/reading.txt"; failed=$((failed + 1)); fi
fi
if wanted studio; then test_studio; fi
if wanted typing; then test_typing; fi
if wanted files; then test_kit_files; fi
if wanted unsafe; then test_unsafe; fi
if wanted broken; then test_broken; fi
if wanted flash; then test_flash; fi

if [ "$failed" -eq 0 ]; then echo "all tests passed"; else echo "$failed test(s) failed"; fi
exit "$failed"
