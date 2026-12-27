# Job application assistant

A skill for Claude that finds jobs matching your keywords and applies to them in your own browser, with a cover letter adapted to each offer.

When a form asks something it doesn't know, it doesn't guess and doesn't stop: it parks the application, carries on, and asks you the open questions at the end, a few at a time. Then it goes back and finishes the parked applications.

**Sites:** LinkedIn, Welcome to the Jungle, Indeed and Station F by default, plus the company career sites they link to. You can add other job sites by pasting their links, or replace these. Sites you add have no dedicated guide, so results may vary.

## How it works

1. You give it your CV and a generic cover letter, and answer six short questions: jobs and places, contract types, salary, start date, work authorization, and whether to review each application. It reads the rest from your CV.
2. It reads each offer in full, and applies, skips with a reason, or parks it. It keeps going until you stop it, or until there are no more results.
3. You answer the few questions that only you can answer, or skip them. Each answer is saved, so you are asked only once.
4. It finishes the parked applications and gives you a report.

By default you approve each application before it is sent. You can switch that off.

## Requirements

- Claude Code or the Claude desktop app, with a paid Claude plan
- [Google Chrome](https://www.google.com/chrome/) and the [Claude in Chrome extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn). If either is missing, the skill offers to open the install page and guides you through it
- Recommended: be signed in to the job sites you want to use in that same Chrome. The skill reminds you at the start and skips any site that needs a sign-in you haven't done
- Python 3.10+

## Install

In Claude Code:

```
/plugin marketplace add Mourad149/job-application-assistant
/plugin install job-application-assistant@job-application-assistant
```

Or copy the folder by hand:

```bash
git clone https://github.com/Mourad149/job-application-assistant.git
mkdir -p ~/.claude/skills
cp -r job-application-assistant/skills/job-application-assistant ~/.claude/skills/
```

## Use

Open a new Claude Code session in the folder where you want to keep your job search. In a terminal, start it with `claude --chrome`. Then type this in the message box:

```
/job-application-assistant:job-application-assistant
```

You can add what you want after it:

```
/job-application-assistant:job-application-assistant apply to product engineer jobs in Lyon
```

If you copied the folder by hand, the command is `/job-application-assistant`.

A normal sentence works too:

> Apply to product engineer and full-stack AI jobs in France for me. Here are my CV and my cover letter.

Use the same folder next time, so that it finds your history and saved answers.

## Start over

In Claude Code, type:

```
/job-application-assistant:reset
```

It resets your profile and answers and keeps your application history, so you don't apply twice to the same offer. Add `all` to reset everything. The old files are moved to `job-search/backups/`, not deleted. If you copied the folder by hand, ask Claude to "reset my job search" instead.

## Your data

Your profile, answers and application history are stored in a `job-search/` folder in your working directory. The folder ignores itself in git, and the scripts send nothing over the network. What Claude reads is handled by Claude as in any conversation, and applications go to the sites you apply on.

## What it won't do

- Invent experience, motivation or answers
- Solve CAPTCHAs or tick "I'm not a robot" boxes. It fills in the rest of the form and tells you where to click
- Create accounts or enter passwords
- Get around daily limits or bot checks

## Before you use it

Job sites may restrict automation. LinkedIn's user agreement in particular restricts automated activity, and an account can be limited. Use it with moderate volume, review what is sent, and use it at your own risk. This project is not affiliated with any of the sites it names.

Site interfaces change often. If a guide in [`references/`](skills/job-application-assistant/references) is out of date, a pull request is welcome.

## License

[MIT](LICENSE)
