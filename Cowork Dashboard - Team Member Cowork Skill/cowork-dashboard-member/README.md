> [!IMPORTANT]
> **Disclaimer:** This is not an official Microsoft Cowork skill. It is an approach to understanding your work and how Cowork enriches it. You can customize the skill to meet your requirements.

# Cowork Team Report — Member skill (self-contained)

Emails a **de-identified, table-formatted** Cowork Team Report summary to your team's Teams channel
email address, with a **privacy opt-out** so you can remove any chat/task from the pending report
before it sends. Removing a
session from the report also removes its work artifacts; it does not delete the original Cowork session.
It harvests your own Copilot
Cowork sessions from OneDrive, computes research-anchored time-saved / value / speed metrics, and
renders them as HTML tables (headline KPIs, time-by-category, value pillars, jobs-to-be-done,
work-by-business-process, roles, skills, analyzed→produced, deliverables, activity-by-day). The email
header shows your **directory Role** (job title — no country, no name); the **business processes are
grouped** into a short canonical set; each **deliverable is shown and labelled with the business
process it supported** using a de-identified descriptive name rather than its raw filename; and
metric/section titles match the **Copilot ROI Report** skill.

> **Setting this up for a team?** This skill is one half of a two-part solution. See the
> [repository guide](../../README.md) for the full picture and the easiest way to roll it out — a page
> that bakes your team's channel email address into ready-to-install downloads.

## Download

Grab the whole skill as one file: [`cowork-dashboard-member.zip`](../cowork-dashboard-member.zip) —
the generic, un-customized copy for a manual install. (For a copy with your team's channel email
address already built in, use the Installer Studio page linked in the
[repository guide](../../README.md).)

## Install — one folder, no dependencies
This skill is **self-contained**: it bundles its own analysis pipeline (`classify.py`, `compute.py`,
taxonomy data, harvest references). You do **not** need `cowork-roi-report` or any other skill.

1. Copy the whole **`cowork-dashboard-member/`** folder into your Cowork skills directory:
   `Documents/Cowork/skills/cowork-dashboard-member/`
2. Changes appear after OneDrive sync (~35 seconds).

That's it — nothing else to install, and no nested folders to flatten.

### Skill upload versus plugin upload
This bundle contains **one skill**, not a plugin package: one `SKILL.md` and 17 supporting files
(18 files total). Historical changelogs are omitted; every runtime script and reference is retained.
Do not upload this ZIP through **Customize > Plugins** or interpret supporting files as skills.
If your Cowork version exposes **Skills > Upload skill**, use that skill-upload route according
to its package requirements. UI labels and availability vary by tenant/version; support for a
specific customer's upload flow must be confirmed there. The folder layout above is for the
OneDrive-based installation route, not a guarantee of compatibility with every ZIP uploader.

Asking Cowork in chat to install an attachment is not a verified substitute for the skill-upload
route. If installation omits a runtime file or reports a missing skill, do not claim success or
run the report until the complete skill is available. Omitting changelogs does not remove a skill.
The reduced file count addresses a possible supporting-file limit; it does not prove that the
reported "20 skills" plugin error was a file-limit error.

### No automatic tests
Installation, attachment and sync are passive: they do not run scripts, tests, reports or hooks,
send test emails, or create schedules. Setup does not include a trial report. A report runs only
when requested or through an existing user-approved report schedule, and stops when finished.
Necessary inline config, privacy, exclusion-integrity and approval checks remain in place.
Additional regression/smoke tests, sample-data trials and browser test sweeps require an explicit
testing request; report schedules do not authorize them. No test schedules, background test jobs
or test hooks are created. Failures are reported rather than triggering open-ended test/repair loops.

## First-time setup — for the admin / manager / lead (one time)

Before anyone runs the skill, your team needs **one** dedicated Teams channel for these reports,
created by the manager / admin / lead and enabled to receive channel email. This is a one-time setup.

**Recommend a private channel** when available and compatible with channel email, but **do not
require one**. If your organization disables private channels or they are unsuitable, use an
approved standard channel such as **Cowork Report**, with channel email enabled. Its members can
read the report; de-identification does not make the destination private.

1. **Create a Teams channel** named `Cowork Report - {your team}` (for example, `Cowork Report - ROI Advisors`).
2. **Invite everyone who will be measured** and add them as **owners** of the channel.
3. **Keep the channel data-only** — nobody should hold manual conversations in it, since stray messages can
   break the downstream rollup.
4. **Copy the channel email address** — open the channel's **⋯ More options** menu, choose
   **Get email address**, and configure the channel's email security settings to allow messages from
   your team members.
5. **Build the team-specific bundle** — put that address in `config/team_channel.json` as
   `channel_email`, or use the Installer Studio page from the
   [repository guide](../../README.md) to bake it into the download.

## Use it
Ask Cowork: **"email my Cowork Team Report stats to the team channel."** The skill will:
1. Ask whether to run **once** or **automate biweekly (every other Monday)** — this prompt appears on your **first run**, not at install.
2. Read the Teams channel email address already configured in the team-specific bundle.
3. Harvest your last-15-days Cowork sessions.
4. Show the **privacy opt-out** picker — every session is individually selectable; pick any to exclude.
5. Compute + render the table email and send it to the configured channel address (with the
   platform's approval dialog as the final gate).

On a **scheduled** run there's no one to answer the picker, so it **emails you** that the report is
ready and asks you to open the task chat to exclude sessions and send — it never auto-sends the
report to the channel.

## Before you share / first run
- **Team channel email (configured in the bundle):** the installer generator fills
  `config/team_channel.json` `channel_email` for each team. The member is never asked to choose a
  recipient. If it is missing or invalid, the skill stops instead of guessing or falling back to a
  Teams API post. Your team's admin/manager/lead must create the channel, enable its email address,
  and configure allowed senders first — see *First-time setup* above.
- **Per-user memory.** Keep the owner-stamped taxonomy registry in host-provided private, writable
  durable storage, separate from the read-only installed skill, using `--registry <path>`.
  The legacy `/mnt/user-config/.claude` default is not guaranteed writable or persistent.
  A first run starts from the user's own sessions; another owner's registry is ignored. No seed ships.
  If durable storage is unavailable, the skill asks before using `--run-only`: this mode reads/writes
  no durable registry, still writes private per-run overrides, and may give processes different
  names on later runs. No silent fallback, permission changes or elevated access.
  Scheduled runs require interactive resolution unless run-only mode was explicitly approved
  for that schedule. Other read/write failures are surfaced rather than silently resetting memory.
- **Runtime paths.** Resolve scripts relative to the loaded skill's actual folder, not a hard-coded
  mount. Run commands from the host's private writable task workspace; keep `working/` and state
  outside the installed skill.
- **`scripts/process_overrides.json` ships empty (`{}`) and is vestigial** — the real per-run overrides
  are written to `working/process_overrides.json` at runtime, never into the bundle.
  `scripts/process_overrides.example.json` shows the format.
- The skill contains **no personal data** — no session names, prompts, harvested history, seed, or
  populated overrides. **Never** add any of those before sharing/zipping.

## Privacy
Before sending, you can remove any session you do not want included. That session and all of its work
artifacts are removed from the pending report before metrics are computed or anything is sent. This does
not delete the original session from Cowork.

Your individual identity, person name, prompts, and **country** never leave the machine, and raw file
names are replaced with de-identified descriptive labels.
The email carries aggregates — totals, categories, value pillars, roles, skills, deliverable/IO counts, and
the process / jobs-to-be-done tables (which may carry customer/account names) — plus your directory **Role**
(job title, a de-identified attribute) and only the sessions you kept. Retained work artifacts can appear
under de-identified descriptive names rather than raw filenames. When listing sessions to remove, the tool
reminds you to leave out anything personal or non-work, including artifact descriptions, that you
are not comfortable emailing to the channel.

## Optional hooks — capture chat-only sessions automatically

An existing authorized Stop hook can run `scripts/mine_session.py` from this skill's actual
installation folder (or the sibling `cowork-roi-report` copy). Use one capture hook, not two.
Its durable log must be in host-provided private writable durable storage, not the installed skill.
The normal report can capture the live session into private `working/session_telemetry.json`
without `--log`; durable logging is separate and must not be silently claimed or enabled.

**First-run telemetry hook check:** inspect only host-provided readable hook settings (legacy:
`/mnt/user-config/settings.json`). If settings are unavailable or no hook points to an existing
`mine_session.py`, report that active capture cannot be confirmed. Do not modify hook settings.
Merely installing the script does not enable the hook.

Capture reads the current Copilot `events.jsonl` (legacy Claude transcripts still work) and is
**forward-only**. OneDrive holds only file artifacts: past chat-only sessions require a separate,
optional backfill from the Cowork app's left-nav list. The skill asks once, reads **titles and dates
only — never chat contents or prompts** — and sends the added sessions through the normal privacy
picker before computing anything. Without browser access or consent, the report preview states the
coverage gap rather than guessing. Undated sidebar entries are skipped; they do not block
privacy review and reporting for independently dated, in-window folder/telemetry sessions.
If there are no verified in-window sessions, the skill stops with an explicit explanation.
Hook execution itself depends on runtime support/activation.

## Version history

Historical changelog files are omitted from the install bundle to keep it under 20 files.
Release summaries are retained below, newest first.

| Version | Highlights |
|---|---|
| **v28** _(current)_ | Classifier aligned with `cowork-roi-report` v48: one category per session · email / Teams final-output rules · skill work → code · research needs ≥3 gathered sources · outside-M365 systems → Specialized · final output format breaks ties |
| **v27** | Email delivery to the configured Teams channel email address · no Teams API posting or first-run link prompt |
| **v26** | Restored current-runtime chat-only capture · legacy parser retained · consent-based historical title/date backfill before the privacy picker · first-run hook check |
| **v25** | Grouped business processes into a short canonical set · curated ~30-skill vocabulary · runner's **Role** shown in the header (no country/name) · every deliverable made visible and labelled by business process · verified that excluding a session removes its deliverables · privacy nudge at the exclude step · metric/section titles aligned to the **Copilot ROI Report** skill |
| **v24** | Per-user, owner-scoped taxonomy memory — fixes cross-user leakage; no seed ships; per-run overrides moved out of the bundle (`process_overrides.json` ships empty `{}`) |
| v1–v23 | Shared lineage with the sibling **`cowork-roi-report`** skill (harvest, classifier, research-anchored two-clock methodology, value pillars). |

> **Downstream consumers.** The de-identified report this skill emails into Teams is read by two sibling skills:
> the **`cowork-roi-report-aggregated`** table report and the manager-side **`cowork-dashboard-team-dashboard`**
> rollup (which breaks out a Role only when ≥3 contributors share it). The **Role** attribute, the
> grouped **business-process** labels, the curated **skills** list, and the **deliverable → process**
> link are a shared contract — keep them in step with `cowork-roi-report`'s copies when you change them.

## What's inside
```
cowork-dashboard-member/
├── SKILL.md
├── README.md
├── scripts/
│   ├── prune_sessions.py          # privacy opt-out (list + drop sessions)
│   ├── mine_session.py            # live-session telemetry hook (exec_min, tool intensity, per-category runs)
│   ├── format_member_message.py   # renders the HTML table email
│   ├── classify.py                # one-category-per-session classifier + process overrides + grouping
│   ├── compute.py                 # research-anchored two-clock model (+ pct_time, role, deliverable→process)
│   ├── apqc_taxonomy.json         # fallback business-process taxonomy
│   ├── process_groups.json        # canonical business-process grouping (shared w/ cowork-roi-report)
│   ├── roles_taxonomy.json        # professional-roles keyword fallback
│   ├── skills_vocabulary.json     # curated ~30-skill controlled vocabulary
│   ├── process_overrides.json     # ships empty {} (vestigial; real overrides go to working/)
│   └── process_overrides.example.json
└── references/
    ├── classification-methodology.md  # ordered task-category rules (shared w/ cowork-roi-report v48)
    ├── map-my-work-playbook.md    # derive process / pillar / JTBD per session
    └── value-pillars.md
```

## Updates in v28

_Shared classifier: `cowork-roi-report` v44–v48._

- Each session now gets exactly **one** task category, and its time saved is credited to that category only.
- Work that ends in an email (or inbox triage) → **Email workflows**; posting to Teams or mainly Teams synthesis → **Communication workflows**.
- Skill build / attach / install / review → **Write or debug code**.
- Research intent plus ≥3 gathered sources → **Analysis & Research**, even when it ends in a deck or doc.
- Work in systems outside Microsoft 365 (CRM, ServiceNow, Jira, etc.) → **Specialized workflows** candidate; when several categories fit, the **final output's format** decides.
- The harvest records each output's `created` time so the final deliverable can be identified.

## Updates in v27

- Send the rendered HTML report through email to the Teams channel's configured email address.
- Read `channel_email` from `config/team_channel.json`; team-specific installers populate it.
- Remove the first-run channel-link prompt, Teams ID parsing, channel memory, and Teams API posting.
- Keep the mandatory interactive privacy review and platform approval before delivery.
- Keep scheduled runs review-only: they notify the member but do not send the report to the channel.

## Updates in v26

_Shared capture fix: `cowork-roi-report` v42._

- Discover the current `.copilot-state/*/session-state/*/events.jsonl` and parse its session id,
  first-user-message title, wall-clock duration, turns, tool starts, and output artifact evidence.
- Normalize current `server-Tool` names before applying the existing app/category rules.
- Add the optional, title/date-only historical backfill (§3b), with no fabricated transcript evidence
  and the same mandatory privacy picker. This release does **not** backfill history by itself.
- Document current installed script paths and check that the forward-capture hook exists.

## Updates in v25

_Aligned with `cowork-roi-report` v25._

This release acts on team-lead review feedback. Nothing about the harvest, the mandatory privacy
opt-out, the fixed team channel, the per-user taxonomy memory, or the research-anchored
methodology changed — only the post's content and de-identification.

**Added**
- **Privacy nudge at the exclude step.** When sessions are listed for exclusion, the skill reminds you
  to leave out anything personal or non-work you're not comfortable sharing — each session's
  deliverables go out with it.
- **Deliverables made visible & labelled by process.** The post now shows every deliverable
  (**Type · Date · Business process · Skills · Hours · Value**, no file names), followed by the
  by-type rollup.
- **Your Role in the header.** The runner's directory job title (e.g. "Business Value Advisor –
  Analytics") is shown. **No country, no name, no prompts; deliverables appear as de-identified
  descriptions, not raw file names.**

**Fixed / verified**
- **Excluding a session removes its deliverables.** The exclude step now proves it — it reports the
  deliverable count removed and verifies no remaining deliverable references an excluded session.

**Changed**
- **Grouped business processes** into one short canonical set (e.g. all skill/automation variants →
  *Skill Development*; finance + analytics/reporting → *Business Value & ROI Analytics*). Your per-user
  memory and Jobs-to-be-done stay granular — only the process label is grouped.
- **Curated skills** to a canonical, industry-relevant ~30 (18 domain + 12 tech).
- **Titles aligned to the Copilot ROI Report skill** — "Roles Cowork assembled for me",
  "Deliverables & the skills behind them", and headline metrics *Expert-equivalent hours /
  Professional-services value / Speed multiplier / Active days*.

**Keep in sync when you change these:** the **Role** attribute, the grouped **business-process**
labels, the curated **skills** list, and the **deliverable → process** link are shared with
`cowork-roi-report` (byte-identical taxonomy files) and read downstream by
`cowork-roi-report-aggregated` and the manager-side `cowork-dashboard-team-dashboard`.
