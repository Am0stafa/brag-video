# The product brag

**Goal:** someone who has never seen the product understands everything it does, and wants it.
Every feature is on screen, in use, in the order a user meets it. The video is as long as that
takes at a good pace; there is no cap and no short version.

## Inspect fast

Most of a run's reading time goes here. Read in this order and stop reading a source once it has
given you what the video needs.

1. **The navigation is the coverage list.** Find the file that lists the menu (sidebar items,
   route tree, tab bar) before anything else; every item is a screen the video shows.
   ```bash
   grep -rln --include='*.tsx' --include='*.ts' --include='*.vue' --include='*.svelte' -iE 'nav(_|-)?items|sidebar|routes' src | head
   ls src/routes src/pages src/app 2>/dev/null
   ```
2. **The look, in five files:** the design tokens (`:root` / `[data-theme="dark"]` custom
   properties, a Tailwind theme), the default theme (a theme provider's initial value, a `dark`
   class, `prefers-color-scheme`), the font families, the logo mark (the sidebar's brand row or the
   favicon's glyph, as SVG), and the icon set (`lucide-react`, `@tabler/icons-react`, …).
3. **Each feature's page:** its title, header actions, the main component and its states (empty,
   loading, a dialog, a detail view), and the words on its buttons and empty states. These are the
   screens you rebuild, so read for layout and copy, not for logic.
4. **Docs by heading.** A product guide or catalog can be hundreds of kilobytes. List its headings
   first (`grep -n '^#' doc.md`, or the outline of a doc tool), then read only the section for each
   feature, and the "getting started" or "at a glance" part for the hook. Never read a long doc
   whole, and never paste it into context to search it: query it.
5. **Screenshots**, if the repo has them: three or four, for layout, spacing and the real data
   they show (names, counts, statuses), which the video uses by default.
6. Stop. Integrations, settings and admin pages need their title, their main control and what it
   changes, not their implementation.

**A big product** reads faster with helpers (one for navigation and pages, one for the look, one
for the docs). Helpers don't know this skill's rules, so start every helper's prompt with this:

```text
You are a read-only helper for a video about <product>, in <folder>. Read and report; change
nothing. Read with your file tools, or grep, sed, cat, head, ls, find and wc. Never run python,
node, npx, npm, perl or any script on this machine. Quote the product's own words and data
exactly, with file:line. Task: <…>. Report as: <a table>.
```

## What to write down

- **Coverage:** every navigation item, every main flow (sign in → pick a workspace → do the key
  job → see the result), every setting that changes behaviour, every integration. One row each,
  with the chapter that shows it. A row without a chapter is a gap to fix.
- **The look:** hex colours for background, surfaces, borders, text levels, brand and status; the
  theme; the fonts; the logo as simple SVG in its own colours; the icon set.
- **The hook:** the product's boldest true line, from its own copy or docs ("Find everything
  exposed behind one domain"), or the problem at scale.
- **The data:** real by default. Use the customers, hosts, counts, findings and records the
  project's docs, screenshots, fixtures, seed files or a local instance show, as they are; the
  videos are the user's own, and they decide what to share. Where a screen has no real data in
  the project, fill it with plausible values in the product's own format and say which screens in
  the delivery message.
- **Sample data only when asked** ("with dummy data", "demo data", "sample data on test.com"): use
  the domain or names the user gave, or well-known fictional ones (Acme, Globex, Initech), with
  addresses from `203.0.113.0/24`, IDs in the product's own format, and the "Sample data" label on
  screen (`LaunchUI.sample`).
- **Either way, the numbers add up** across chapters (126 assets = 39 domains + 22 IPs + 36 web +
  29 certificates, everywhere they appear). Write the data sheet into the plan once and reuse it.

## The story

```
Hook (2–3 statements, 5–9 s) → the last condenses into the bare logo, which opens into the product
→ one chapter per feature, in the order a user meets them:
     title card over the veiled product (counter + one statement naming the page and what it gives you)
     → the feature in use (3–8 s): the click, the typed field, the dialog, the result arriving
→ recap: one line over a tile per feature (4–6 s) → end card: logo, name, tagline, note (4 s)
```

- **Group with taste.** A product with 25 pages doesn't need 25 title cards: give each major
  feature its own chapter and group small related pages into one (Scheduled scans and Scan
  versions; Users, Approvals and Organizations), moving between them with a sidebar click inside
  the chapter. 12–22 chapters covers most products; a recap tile per chapter.
- **Follow one story through the product.** Pick the key job and let the chapters advance it: add
  the thing, watch it work, see the result on the dashboard, drill into it, act on it, report it.
  Numbers then grow believably from chapter to chapter.
- **Every chapter shows a result,** not only a screen: the row that arrives, the count that rises,
  the status that flips, the dialog's outcome landing on the page.
- **The statement names the page and its value.** The lit word is the page's own name as the
  sidebar says it, so a viewer can find it later: "{Assets} lists every domain, IP, website and
  certificate found"; "Each {asset page} shows ports, certificates, WHOIS and tech". Second person
  where it fits; never a stock line ("streamline your workflow").
- **Pace:** a title card takes about 0.3 s a word (the kit sizes it); a feature in use 3–8 s with
  one push-in and pull-back. A 20-chapter product lands around 3–4 minutes; that's fine.
- **Honest about limits.** If the docs say a feature needs a particular backend, plan or flag that
  production doesn't have, show the feature as the product draws it and say so in the delivery
  message; offer an on-screen note as another version.

## The plan (keep it short)

```markdown
# Brag plan: <product>
- Path: product brag · Length: <s> (<n> chapters) · Format: 1920×1080, 30 fps
- Asked for: <every explicit request, one per line>

## Coverage
| Item | Source | Chapter | Shown as |

## Style card
<theme, backdrop, accent and flicker palette, type, title cards, transitions, camera energy,
logo motion, music style/tempo/key, sound palette: one line each (style.md)>

## Data
<real (and from where) or sample (as asked); the sheet; how the numbers add up>

## Claims
| On screen | Source | grounded / requested / sample (asked) |

## Storyboard
0 Hook — <statements>
1 <page> — "<statement>" — <the interaction and its result>
…
Recap — "<line>" over <n> tiles · End card — <tagline, note>
```
