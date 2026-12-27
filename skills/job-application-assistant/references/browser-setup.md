# Browser setup

Do this once, before intake. The user needs two things: a Chromium-based browser, and the Claude in Chrome extension connected to this session. Go through only the steps that are missing, one at a time, and wait for the user to finish each one.

## 1. Chrome

Run `python3 <skill>/scripts/check_setup.py`. If it finds no browser, first ask whether they use Brave, Arc or another Chromium browser, which the script does not look for and which also works.

If they have none, ask:

> You need Google Chrome for this, and I can't find it on your computer. Shall I open the official download page?

On a yes, open <https://www.google.com/chrome/> (`open` on macOS, `start` on Windows, `xdg-open` on Linux). The user downloads and installs it: the installer has terms to accept and may ask for their computer password. Then run the check again.

## 2. Claude in Chrome extension

If browser tools are available and list the user's tabs, the extension works: skip this step. Tools may need to be loaded first, so look for them before deciding that they are missing.

Otherwise ask:

> The Claude extension lets me fill in forms in your own browser. Shall I open its page in the Chrome Web Store?

On a yes, open this page **in Chrome**, which may not be the default browser:
<https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn>

```bash
open -a "Google Chrome" "<url>"     # macOS
start chrome "<url>"                # Windows (cmd)
google-chrome "<url>"               # Linux
```

The user then:

1. clicks **Add to Chrome** and reviews the permissions,
2. opens the extension and signs in with the same Claude account as this session.

Leave these clicks to the user, because they give access to their browser. Use only the link above or <https://claude.com/chrome>, since lookalike extensions exist.

## 3. Connect

- **Claude Code in a terminal**: start it with `claude --chrome`, or run `/chrome` to check the connection or reconnect. Claude Code may also show its own install prompt: choosing **Install extension** there does step 2.
- **Claude desktop app**: check that Claude in Chrome is turned on for the session. A new session may be needed after installing.

Confirm by listing the browser's tabs. If it still fails: restart Chrome, check that both use the same Claude account, then see <https://code.claude.com/docs/en/chrome>. The extension needs a paid Claude plan, is not supported on WSL, and an organization can turn it off.

## 4. Job sites

Suggest that the user signs in, in that same browser, to the job sites they chose: by default LinkedIn, Welcome to the Jungle, Indeed and Station F. Step 0 of `SKILL.md` has the links and what to say. They create any missing account themselves.

If the user does not want to install anything, continue in *prepare only* mode.
