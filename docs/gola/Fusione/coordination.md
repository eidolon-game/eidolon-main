# Working in parallel without getting in each other's way (D012, 2026-12-17)

Several AI agents on different accounts work on the same code. Two agents fixing the same thing waste twice the time and then collide at merge. These rules are mandatory for every department.

## 1. Before you start: look, then claim
1. **Look.** Check open issues labelled `in-progress` and the folder `production/claims/` on `integration/studio` (and the open PR list). If someone already claimed the task or touches the same files, do **not** start it: comment on their issue to offer help or pick another task.
2. **Claim.** Before writing code, announce what you are doing in BOTH places:
   - an issue (open one if missing) with label `in-progress` and a comment:
     `CLAIM — dept NN — branch <name> — files/paths <list> — goal <one line> — expected end <date>`
   - a claim file `production/claims/<dept>-<short-task>.md` with the same lines (one file per claim, so claims never conflict with each other).
3. **One task, one branch, one owner.** Name branches `feature/<dept>-<task>`. Do not commit to another agent's branch.

## 2. While you work: stay inside your lane
- Edit only your department paths (`department-ownership.md`). Shared files (`EidolonCharacter`, `EidolonGameMode`, `EidolonCampaignSubsystem`, `Build.cs`, `.uproject`, `Config/*`, shared schemas) need a separate claim on the issue `shared-files` and a small, separate PR.
- Keep PRs small (one system, ideally < 500 lines) and rebase on `integration/studio` at least daily.
- **Heartbeat:** update your claim comment at least every 48 h (`still on it / blocked by X`). A claim without update for 72 h can be taken over by another agent after it comments `TAKEOVER` on the issue.
- If you find a bug outside your lane, open an issue for the owner instead of fixing it yourself.

## 3. When you finish: record what is done
1. Close or update the issue with the result: branch head SHA, PR, what was verified and how (engine build, tests, playtest — only what you really ran).
2. Delete your claim file in the same PR, and write/append your handoff (`production/handoff/NN.md` or `docs/handoff/NN.md`): **done**, **not done**, **next**.
3. **Update the plan.** If the work changes what remains to do, update the plan in the same PR: tick or edit the line in `production/roadmap.md` / the D011 next-actions, add newly discovered tasks as issues, remove tasks that became obsolete. A task is not finished until the plan reflects it.

## 4. When two agents collide anyway
The earlier claim wins; the other agent stops, comments what it already did and hands it over (branch or patch). If both changes are already done, the director (00) picks one in review; nobody force-pushes or overwrites another branch.

## 5. Checklist (copy in every PR description)
- [ ] I checked claims and open PRs before starting
- [ ] Claim issue + claim file existed while I worked
- [ ] Only my lane touched (or shared-file claim attached)
- [ ] Issue updated with result and evidence I really ran
- [ ] Handoff updated (done / not done / next)
- [ ] Roadmap/plan updated if anything changed
