# The PR brag

**Goal:** make the difference impossible to miss, and earn it. A viewer who never opened the PR
learns who had the problem, sees the old way with its friction, watches the same frame turn into
the new way, and sees what got better. Every place the change touched gets its before and after.

Two rules run through this path:

- **Read the before from the code, never imagine it.** Half the video is the old state; rebuild it
  from the files as they were.
- **Never disturb the user's working tree.** No `checkout`, no branch switch, no stash: read old and
  new files straight out of git objects.

## Where is the change?

| The prompt says | The change is | Read it with |
|---|---|---|
| a PR link | that PR | `gh pr view <url>` (works from any folder) |
| "PR #42", "this PR", "my PR" | a PR of this repo (resolve forks, below) | `gh pr view 42 --repo <owner/name>` |
| "the PR for this branch" | the PR whose head is the current branch | `gh pr view` |
| a branch, commits, a range | that branch vs its base, those commits | `git merge-base`, `git diff A...B` |
| "the change I just made", nothing named | the current branch vs the default branch, plus uncommitted work | `git status`, `git diff` |
| several PRs | one video about all of them, led by their shared outcome | gather each |

When it's ambiguous, pick the most likely change from `git status`, `git log --oneline -10` and
`gh pr status`, write the assumption into `change-context.md`, and go on.

**Forks:** in a fork, `gh pr view 42` looks in the fork and fails. Use the URL, or `--repo
owner/name` from the remote that hosts the PR (`git remote -v`; usually `upstream`). Never run
`gh repo set-default`.

## Collect it

```bash
gh pr view <pr> --json number,title,body,author,url,state,isDraft,baseRefName,headRefName,baseRefOid,headRefOid,additions,deletions,changedFiles,files,commits,closingIssuesReferences
gh pr diff <pr> --name-only
gh pr view <pr> --comments              # reviewers often describe the behaviour best
gh issue view <n> --repo <owner/name>   # each linked issue: the problem in the requester's words
git fetch <remote-or-url> pull/<number>/head && HEAD_SHA=$(git rev-parse FETCH_HEAD)   # no branch is created
git fetch <remote> <base> && BASE_SHA=$(git merge-base "<remote>/<base>" "$HEAD_SHA")
git show "${BASE_SHA}:path/to/file.tsx"   # before
git show "${HEAD_SHA}:path/to/file.tsx"   # after
```

- Capture `FETCH_HEAD` at once; the next fetch overwrites it. The *before* is the merge base, not
  today's tip of main. Brace variables before the colon (zsh).
- No clone of that repo: `gh api "repos/<o>/<r>/contents/<path>?ref=<sha>" --jq .content | base64 -d`.
- Uncommitted work: the before is `HEAD`, the after is the working tree.
- **Big diffs:** read `--stat` first; set aside lock files, snapshots, generated and vendored code.
  Read in full, at both points, every file that changes what a user can see or do.

## Find the problem

In order of trust: the linked issue, the PR's "why" and its review comments, the commit messages,
the code itself (what did a user have to do before?), the user's prompt. Then answer, concretely:

```
What changed, in product words      "Filters now survive a page reload."
Who had the problem                 "Support agents working a queue all day."
What it cost them                   "Re-entering five filters after every refresh."
Before, exactly                     the old screen, message, steps or number, from the before code
After, exactly                      the new one, from the after code
Every place it touched              each screen, state, edge case: the coverage list
The proof moment                    the beat where a viewer goes "oh, that's better"
What got better, provably           counted (3 steps → 1) or shown; numbers only if measured
Must not claim                      anything adjacent the change did not do
```

**Changes with no screen** still have a real surface; find it rather than dressing a backend
change as UI: an API → the request and response typing in; a CLI → the command and its real
output; performance → the measured numbers, or the spinner that's gone; a bug fix → the failing
case, then the same case passing; a schema → the old payload beside the new; CI → red to green.
Use the real strings from the diff. A pure refactor or a dependency bump may have nothing to show:
say so, and offer a product brag instead.

## The story

```
The problem (one or two statements, in the user's words)                       4–6 s
→ before: the old screen in its frame, the friction shown and held a beat     4–8 s
→ the change named (a title card over the veiled screen)                       3 s
→ the switch: the same frame, a divider sweeping from before to after          2–4 s
→ after, in use: the new behaviour doing its job                               4–10 s
   (repeat switch → after for every other place the change touched)
→ what got better: a counted difference, or both halves held side by side      3–6 s
→ the close: the feature's name, the logo, "#42 · in review" or "#42 · merged" 3–4 s
```

- **Same frame.** Build the before and the after as two versions of one screen, laid over each
  other in the same box, at the same size and crop, so the only thing that moves is the change.
  `LaunchTour.compare` sweeps a divider across with Before / After labels riding it; `split: 0.5`
  holds both halves when the change spans the width, and the camera should frame the changed part
  when it doesn't (build.md).
- **Show the friction honestly.** The real old flow: the extra clicks, the error, the wait, the
  empty state after a reload. Never a blurred or uglier "before" than the code had.
- **Real data by default.** Fill both screens with the records the change's tests, fixtures, seed
  files, docs or issue show, as they are. "Brag about PR #42 with dummy data" switches to sample
  data (product.md, "What to write down"), labelled on screen.
- **Every changed place** gets its own switch, or one comparison that shows them all at once.
  Small side changes go in a quick run before the close.
- **Several PRs** make one video: lead with the shared outcome, give each change its beat, and list
  every number in the close (`#42 · #43 · #47`).
- **The close says the state:** open PRs are "in review", drafts "draft", merged ones "merged".

## change-context.md

```markdown
# Change: #42 — <title>
- Source: <URL / branch / commits> · Repo: <org/repo> · State: <open / draft / merged>
- Before: <merge-base sha> · After: <head sha> · Size: +a / −d in n files
- The problem: <who, what it cost, the workaround, with where each fact came from>
- What changed: <one sentence in product words>
- Before → after: <exact old behaviour> → <exact new behaviour>; proof moment: <…>
- Everything it does: <every behaviour and place; the coverage list>
- Must not claim: <…> · Requested by the user: <…>
```

Then the plan, as in product.md, with the coverage list taken from "Everything it does".

## Delivery for a PR

The share copy is for the team: the outcome first, the PR reference last. Posting to the PR is
outward-facing: never do it yourself. Give the user the command, and tell them GitHub only takes a
video dragged into the comment box:

```bash
gh pr comment <pr> --body-file <output-dir>/share-copy.txt
```
