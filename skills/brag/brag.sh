#!/bin/bash
# /brag's one command. On this machine it only checks Docker, copies files and starts containers;
# everything that thinks, draws or renders runs inside the brag-tools image.
#
#   bash brag.sh setup                        Docker and the image (it builds the image when missing: 5-15 min, once)
#   bash brag.sh new <folder> [film|tour|compare] [landscape|portrait|square]
#                                             a film's folder, ready to edit, with its own command in it: <folder>/b
#
#   <folder>/b look | sound | check | film | fonts | shot | add     see `<folder>/b help`
#   <folder>/b edit <file> <<'EOF'            many exact replacements at once (<<<< old ==== new >>>>)
#   <folder>/b run <command …>                any command of yours inside the image, in the film's folder
#   <folder>/b stop                           stop what this film's folder has running
set -uo pipefail
IMAGE="brag-tools:0.8.91-r4"
SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fail() { echo "brag: $*" >&2; exit 1; }
docker_on() { docker info >/dev/null 2>&1 || fail "Docker is not running. Start Docker Desktop, then run this again."; }
image_on() { docker image inspect "$IMAGE" >/dev/null 2>&1; }

setup() {
  docker_on
  if image_on; then echo "ready: Docker is on and $IMAGE is here"; return; fi
  echo "building $IMAGE, once (5-15 minutes)"
  local log="${TMPDIR:-/tmp}/brag-tools-build.log"
  docker build -t "$IMAGE" "$SKILL/docker" >"$log" 2>&1 || { tail -25 "$log" >&2; fail "the image did not build; the whole log is $log"; }
  image_on && echo "ready: $IMAGE is built"
}

new() {
  local out="${1:-}" kind="${2:-film}" shape="${3:-landscape}"
  [ -n "$out" ] || fail "new needs a folder: bash brag.sh new /path/to/brag-output"
  [ -f "$SKILL/assets/launch/$kind.html" ] || fail "no starter \"$kind\": film, tour or compare"
  case "$shape" in landscape|portrait|square) ;; *) fail "no format \"$shape\": landscape, portrait or square" ;; esac
  docker_on; image_on || fail "the image is missing: run \`bash $SKILL/brag.sh setup\` first"
  mkdir -p "$out/tools" "$out/review" || fail "can't write to $out"
  out="$(cd "$out" && pwd)"
  [ -e "$out/composition" ] && fail "$out/composition is already there. For a new version of that film, edit it; for another film, name another folder."
  docker run --rm -v "$out":/out "$IMAGE" cp -R "/opt/brag/templates/$shape" /out/composition || fail "could not create the composition"
  mkdir -p "$out/composition/assets/launch"
  cp "$SKILL"/assets/launch/*.js "$SKILL"/assets/launch/*.css "$out/composition/assets/launch/"
  cp "$SKILL/assets/launch/$kind.html" "$out/composition/index.html"
  case "$shape" in
    portrait) sed -i.bak -e 's/data-width="1920" data-height="1080"/data-width="1080" data-height="1920"/' -e 's/width=1920, height=1080/width=1080, height=1920/' \
      -e 's/width: 1920px; height: 1080px/width: 1080px; height: 1920px/g' -e 's/data-resolution="landscape"/data-resolution="portrait"/' "$out/composition/index.html" ;;
    square) sed -i.bak -e 's/data-width="1920" data-height="1080"/data-width="1080" data-height="1080"/' -e 's/width=1920, height=1080/width=1080, height=1080/' \
      -e 's/width: 1920px; height: 1080px/width: 1080px; height: 1080px/g' -e 's/data-resolution="landscape"/data-resolution="square"/' "$out/composition/index.html" ;;
  esac
  rm -f "$out/composition/index.html.bak"
  printf '#!/bin/bash\n# this film'"'"'s command: ./b help\nexec bash "%s/brag.sh" in "$(cd "$(dirname "$0")" && pwd)" "$@"\n' "$SKILL" > "$out/b"
  chmod +x "$out/b"
  # in a Git repository the folder stays out of commits, without touching .gitignore
  local ex; if ex="$(git -C "$out" rev-parse --git-path info/exclude 2>/dev/null)"; then
    case "$ex" in /*) ;; *) ex="$out/$ex" ;; esac
    mkdir -p "$(dirname "$ex")"; grep -qxF 'brag-output*/' "$ex" 2>/dev/null || echo 'brag-output*/' >> "$ex"
  fi
  echo "ready: $out/composition/index.html (the $kind starter, $shape)"
  echo "its command: $out/b"
}

inside() {
  local out="$1"; shift
  local cmd="${1:-help}"; [ $# -gt 0 ] && shift
  local tag; tag="$(printf '%s' "$out" | cksum | cut -d' ' -f1)"
  case "$cmd" in
    help|-h|--help) sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; docker_on; docker run --rm -v "$SKILL":/skill:ro "$IMAGE" python3 /skill/scripts/studio.py --help | sed -n '5,24p'; return ;;
    stop) docker ps -q --filter "label=brag.film=$tag" | while read -r id; do docker stop "$id" >/dev/null && echo "stopped $id"; done; return ;;
    look|sound|check|film|fonts|add|run|edit|shot) ;;
    *) fail "no command \"$cmd\": look, edit, sound, check, film, fonts, shot, add, run or stop" ;;
  esac
  docker_on; image_on || fail "the image is missing: run \`bash $SKILL/brag.sh setup\` first"
  local opts=(--rm --shm-size=4g --label "brag.film=$tag" -v "$SKILL":/skill:ro -v "$out":/work -w /work)
  if [ "$cmd" = run ]; then
    [ $# -gt 0 ] || fail "run needs a command: b run python3 tools/mine.py"
    [ -t 0 ] || opts+=(-i)
    docker run "${opts[@]}" "$IMAGE" timeout 1800 "$@"
  elif [ "$cmd" = shot ]; then
    docker run "${opts[@]}" --add-host host.docker.internal:host-gateway "$IMAGE" timeout 180 node /skill/scripts/shot.mjs "$@" </dev/null
  elif [ "$cmd" = edit ]; then
    [ $# -eq 1 ] || fail "edit needs one file, and the edits on standard input: b edit composition/index.html <<'EOF'"
    docker run -i "${opts[@]}" "$IMAGE" python3 /skill/scripts/edit.py "$1"
  else
    docker run "${opts[@]}" "$IMAGE" timeout 3600 python3 /skill/scripts/studio.py "$cmd" "$@" </dev/null
  fi
}

case "${1:-help}" in
  setup) setup ;;
  new) shift; new "$@" ;;
  in) shift; [ -d "${1:-}" ] || fail "no such folder: ${1:-}"; inside "$@" ;;
  *) sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' ;;
esac
