# Know the subject

Read for three things and then stop: what a person can do because of this, the claim its maker is
proudest of, and one detail that would make an expert smile (a number, an edge case handled, a
decision in the code). Write down where each came from; everything on screen traces back to it.

## Where to look

**A product with its code.** The file that lists its menu or routes tells you everything it does;
read it before anything else. Then the pages that matter for your idea, for their layout and words
rather than their logic. Docs by heading (`grep -n '^#'`), never a long one whole. Its look is in
five places: the design tokens, the default theme, the fonts, the logo as SVG, the icon set. Its
screenshots, fixtures and seed files hold the real data.

**A repository link.** `git clone --depth 1 <url>` into the film's folder (`$OUT/source`), or where
the user's own rules put clones. README, changelog, benchmarks, examples, the demo script if it has
one. Then run the thing (below).

**A pull request, a branch, "what I just made".** Half of this film is the old way, so read the old
way from the code instead of imagining it, and never touch the user's working tree: no checkout, no
stash.

```bash
gh pr view <url or number> --json number,title,body,url,state,isDraft,baseRefName,baseRefOid,headRefOid,files,commits,closingIssuesReferences
gh pr view <pr> --comments; gh issue view <n>          # the problem, in the words of whoever had it
git fetch <remote> pull/<number>/head && HEAD_SHA=$(git rev-parse FETCH_HEAD)
git fetch <remote> <base> && BASE_SHA=$(git merge-base "<remote>/<base>" "$HEAD_SHA")
git show "${BASE_SHA}:path/to/file"                     # before;  "${HEAD_SHA}:path/to/file" is after
```

In a fork, `gh pr view 42` looks in the fork: use the URL, or `--repo owner/name`. With no clone,
`gh api "repos/<o>/<r>/contents/<path>?ref=<sha>" --jq .content | base64 -d`. For uncommitted work,
before is `HEAD` and after is the files as they are. Read `--stat` first, and skip lock files,
snapshots and generated code. Who had the problem, what it cost them, what they do now: that is the
film. Say nothing the change didn't do, and close on its number and real state (open, draft, merged).

**One feature.** Find its way in (the route, the command, the button) and follow one real use from
there to its result, through its states. `git log -S'<a name from its code>' --oneline` finds when it
arrived and what people did before. The rest of the product is only its setting.

**Something with no screen** (a command-line tool, a library, an API, a job, a speed-up). Don't dress
it as an app. Its surface is what goes in and what comes out: the command and its output, the request
and the response, the failing case and the same case passing, the log, the clock. And its subject is
often a better picture than its terminal: the thing it acts on, at its real size and in its real
number.

## Run it, and film what really happened

The best material is the thing itself at work. Run it in a container of its own, with only the
folder it needs, and keep what it printed:

```bash
docker run --rm -v "$OUT/source":/src -v "$OUT/tools":/out -w /src rust:1-slim sh -c 'cargo build --release && ./target/release/tool … > /out/run.txt 2>&1'
```

- **Give it five minutes, in the background.** Start it while you read, with the official image for its
  language, a bounded job (`timeout 900`) and the smallest real input that shows the claim: the
  project's own repository, its test data, one well-known repository of middling size. If the real
  thing needs a download of hundreds of megabytes, the published numbers already tell that story; film
  a small run for its output and quote those for the scale. Installing packages in the container
  (`apt-get`) can take longer than the run: pick an image that has what you need. Never sit and wait for it.
- Thousands of files are slow through a folder shared with the Mac: keep them in a Docker volume with a
  label of yours, and remove it at the end.
- Keep the raw output in `tools/` and draw from that file, so the film can't drift from the run.
- For a web app or a project with a site, `b shot` photographs its pages: the live site, a folder of HTML, or
  its own dev server running in a container (build.md).
- When it can't run in a container (a Mac or phone app), part of it usually can: take its rules, its patterns
  or its maths out of the source, run those on the data you show, and draw its screens from its code and its
  assets. Say in your message that the app itself wasn't run.
- A measurement belongs to the machine it was made on. Yours ran in a container on this laptop; the
  project's own published numbers usually say it better. Show one or the other, with its conditions
  in a small line, and never mix the two in one comparison.

## Numbers and names

- When two places disagree, take the newest, and say its date or version on screen.
- Don't improve a number. "Up to three times" doesn't become "three times".
- A rival on screen is named only if the project names it, with the project's own figures and the
  reason it loses this one. If the docs say when the rival wins, the film can be honest too; it makes
  the claim stronger.
- Totals add up wherever they appear. Put the figures you use in the plan once, and copy from there.
- Real data by default, from the docs, screenshots, fixtures, seeds, the run. Where a product has
  none to show, write plausible values in its own format and say so in your message. Sample data with
  a label only when asked for.
- If the docs say a feature needs a plan, a flag or a backend, show it as the product does and
  mention it in your message.

## A big codebase

Helpers read faster side by side: one for what it does, one for its look, one for its data. They
don't know this skill's rules, so begin each brief with: "You are a read-only helper for a film about
<subject>, in <folder>. Read and report; change nothing. Use grep, sed, cat, head, ls, find and wc.
Never run python, node, npx, npm, perl or any program on this machine. Quote the product's own words
and data exactly, with file:line. Task: <…>. Report as: <a table>."
