---
description: Start the job search over with a new profile and answers. A backup is kept.
argument-hint: "[all]"
disable-model-invocation: true
---

Reset the job search data in the `job-search/` folder of the working directory. Arguments: $ARGUMENTS

1. If there is no `job-search/` folder here, say so and stop. Do not search for one elsewhere.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/job-application-assistant/scripts/tracker.py" report` and tell the user in one line how many applications are recorded.
3. If the argument is `all`, that is the choice. Otherwise ask which one they want:
   - **Profile and answers only** (recommended): the application history stays, so the same offer is not applied to twice.
   - **Everything**: the history and letters go too. Say that offers already applied to could then be applied to again.
4. Get a clear yes, then run the same script with `reset`, or `reset --all` for everything.
5. Say where the backup is. Then offer to start again with the intake of the job-application-assistant skill.

Nothing is deleted: the old files move to `job-search/backups/`. This does not withdraw sent applications or change anything on the job sites. Delete a backup only if the user asks for it.
