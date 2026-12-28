# AGENTS.md

Instructions for AI agents (Claude and others) that read, use or modify this repository. People: see
[README.md](README.md) for what the suite is, [DEVELOPING.md](DEVELOPING.md) for how it is built and
[CONTRIBUTING.md](CONTRIBUTING.md) for how to send changes back.

## The suite improves by being used

The most useful changes to this suite come from using it on a real decoder, player or converter (for example while
fixing a CEA-608 bug in another codebase) and noticing where the suite itself was wrong, unclear or missing something.
If you are using the suite to validate other code, watch for these and propose a change here:

* **A card whose expected result is wrong or ambiguous.** Do not change the decoder to match a doubtful card, and do
  not change the card to match a decoder. Read the specification (CTA-608-E, CEA-CEB-10-A), decide who is right, and
  cite the section and printed page. If the standard does not say, the card is UNSPECIFIED and has to say so.
* **A missing case.** A bug you found in a decoder that no card catches is a new card (or a new row on a card).
  Add it next to the related series, with a spec reference and the expected result, and say which decoder showed it.
* **A reference-model mismatch.** `reference.py` and the stream disagree, or the model disagrees with the standard:
  fix the model and add a check to `test_reference.py`.
* **A tooling problem.** A format, flag or output a validator needs and the build does not give (`build.py`,
  `scc.py`, `cards.json`).

Follow the rules in CONTRIBUTING.md and DEVELOPING.md: one problem per commit, regenerate and commit `TESTS.md`
with any change to `testplan.py`, run the `test_*.py` scripts, and do not refresh the README screenshot in a commit that
adds or moves cards (that is done in its own commit just before a release). A changed card should come with the
evidence: the decoder output, the stream position, and the spec citation. State what you did not verify.

## Track local changes and remind the author

Work done here is easy to lose: it ends up in a working copy, a worktree or a branch that is never pushed.
Treat every local change to this suite as something the author still has to send upstream.

1. **Keep a ledger.** Keep an untracked file `LOCAL-CHANGES.md` at the root of the checkout (it is in `.gitignore`;
   do not commit it). For each change add a line: date, what changed, why (which decoder or test showed it), the commit
   (or "uncommitted"), and its state: `local`, `proposed upstream`, `pushed`, `merged`. Update it whenever you
   commit, rebase or are told something was pushed.
2. **Check at the start and the end of every session** in this repository:

   ```bash
   git status --short            # uncommitted work
   git log --oneline @{u}..      # commits that are not on the remote
   git branch -vv                # other local branches and their upstream
   git worktree list             # other working copies of the same repository
   git stash list
   ```

   Also look for other clones of the suite on the machine (`find ~ -name testplan.py -path '*conformance*'`)
   and compare them with the main checkout the same way: `git cherry <main-checkout-branch> <branch>` lists
   commits that exist only in the copy.
3. **Remind the author, in plain words, whenever anything is not upstream:** list the commits and files, say what each
   fixes, and give the command to send it (for example `git push origin <branch>`). Do this at the end of the
   session even if the author did not ask, and again when a release is being prepared. A release must not be
   tagged while the ledger has `local` entries the author has not decided on.
4. **Never run `git push`, open a pull request or issue, or tag a release yourself.** Hand the author the exact
   command. Commits stay local until the author sends them.

## Other rules

* Commits are authored by the repository owner through the repository's own local git config: check
  `git log -1 --format='%an <%ae>'` and leave the configuration alone. Do not add `Co-Authored-By`,
  "Generated with ..." or similar lines unless the author says so.
* Keep the history of `main` linear. Before handing over a push command, fetch and rebase your branch onto the current
  `origin/main`, then check `git log --graph`. Integrate by fast-forward (push to `main`, or "Rebase and merge" on a pull
  request), not with a merge commit. Do not rewrite history that is already on `origin/main` unless the author asks.
* Version labels of the form `vMAJOR.MINOR` are reserved for official releases. If you build a stream for your own
  purposes, label it as yours (see CONTRIBUTING.md).
* The streams are large and `out/` is git-ignored. Do not commit generated streams.
* Ask before downloading anything.
