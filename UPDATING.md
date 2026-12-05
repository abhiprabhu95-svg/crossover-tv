# Updating Crossover-TV

The skill grows one episode at a time. Keep every change small, dated and in the right place.

## After an episode

1. **Log it.** Add the episode to `skills/crossover-tv/reference/lessons-log.md`: a dated heading
   (`## YYYY-MM · <Guest> x <Show>`), then one line per lesson, rule first, then what happened. Quote the
   director's words when they set the rule.
2. **File the rule** where it will be read at the right moment:

   | Kind of lesson | File |
   |---|---|
   | taste, jokes, structure, delivery | `reference/writing.md` |
   | a new show, or a show detail | `reference/shows/<show>.md`, `reference/show-adaptation.md` |
   | faces, looks, voices | `reference/references.md` |
   | rooms, eyelines, plates, staging | `reference/continuity.md` |
   | a model's price, limit or quirk | `reference/models.md` |
   | prompt wording | `reference/prompts.md`; a whole proven prompt in `prompts-proven.md` |
   | something that broke in a take | the break-and-fix table in `reference/review.md` |
   | edit, sound, captions, grade | `reference/assembly.md` |
   | covers | `reference/covers.md` |
   | a rule that must never be re-learned | "Rules that are never re-learned" in `SKILL.md` |

3. **Replace, don't stack.** If the lesson overturns an older rule, edit the old text and note it in the log.
4. **CHANGELOG.md:** one line under a new version. Patch for wording and lessons, minor for a new show pack or
   script, major for a pipeline change. Bump `.claude-plugin/plugin.json` to match.
5. **Commit and push.**

## Keep it portable

No machine paths, account names, social handles, keys, emails, view counts or media. Episodes are described by
guest and show. People are "the director". Run this before every push:

```bash
git grep -n -i -E "C:\\\\Users|/Users/|api[_-]?key *=|@gmail|password" -- . ':!UPDATING.md'
```

## Scripts

Standard library plus the packages in `requirements.txt`. Every script prints its usage with `-h`. Test with
`python -m py_compile skills/crossover-tv/scripts/*.py` and run the script on one real file before committing.
