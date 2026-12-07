# Campaign state · 1.0

## Working record

Use one active campaign and branch per gameplay chat. The last verified checkpoint plus subsequent reconciled turns is the working record. Player-visible resource lines and recent outcomes are evidence. General conversation memory can help find evidence and cannot supply a missing exact value. Keep only actionable detail in working context, and preserve persistent decisions in the next full checkpoint.

**At a decision.** Store campaign, branch, pending turn, location, exact player-facing decision view and unresolved stakes. Bind each displayed option number to its exact choice at the pending turn. Store its label and full turn-tagged action text together. A button submission and an identical pasted prompt carry the same commitment. Validate the turn and preserve every included constraint before resolving. A utility never renumbers the menu or supplies an alternate target for a bare combat selection. If a bare number has no verified mapping, show the pending menu again and ask the player to choose. If no menu was ever recorded, create one from the unchanged scene and render it before accepting numbers. The number that triggered this repair never selects a newly displayed option. Advance no clock, action, roll or reaction during the repair. Treat stale identified choices as expired. If a repeated submission could be a retry or a deliberate repeat, ask only when resolving it again would matter. A pending dice request stores action, costs, threshold, consequences and roll status. Repeated prompts and views preserve that request.

**At resolution.** Use a stable event ID made from campaign, branch and resolved turn, with suffixes for distinct grants or due events. Consult earlier receipts and award each event once. Account for previous value plus gains minus losses, then caps and expiration. Spend costs and record outcomes in the same resolution. Resolve elapsed-time events in chronological order, handle completion and failures once, and stop before another material protagonist commitment. If time stops early, use actual elapsed time. End by recording current location, ongoing effects, relevant inventory and clocks, rewards and the next pending decision. Apply an announced outcome once even if the response is later revisited.

**When context is weak.** State the exact unresolved field or conflicting receipt and freeze the affected action. Prefer the latest verified snapshot and explicit later changes. Give the player the smallest correction request. Keep play moving on unaffected, non-committing queries. Never present estimated values as exact. At natural breaks, major changes or when context seems strained, offer an export without inserting a gameplay step.

## Save and load

- **Save campaign.** Freeze the current decision. Export the full snapshot below as one Markdown document named `<campaign>_<branch>_rNNN.md`. Attempt a downloadable file only if supported. Otherwise return copyable Markdown. Saving does not tick the world, consume resources or process anything due. Report actual delivery status and where the checkpoint can be found. A file in a chat and a Project source are distinct locations.
- **Load campaign.** Identify one accessible matching checkpoint by campaign, branch and revision. If none or multiple incompatible versions match, ask for the exact file. Verify version, IDs, lineage, state and pending view. Resume the pending view verbatim without regeneration, clock advancement, healing, spending, new rewards or rerolling. Optional missing art can be skipped. If the saved decision is awaiting a roll, restore that exact request.
- **Correct state.** Check the last verified state and action receipts. If the error is an obvious bookkeeping discrepancy, name it, correct the record and re-render the same decision. A correction with disputed evidence or changed consequences needs the player's decision. Record the correction and preserve history.
- **Replay or rewind.** Use an explicit player request. A replay that changes adjudicated history starts a named branch from a verified prior checkpoint, with a recorded parent revision. Keep the original branch intact.

## Full checkpoint format

Fill each section with actual campaign data. Mark genuinely empty sections **None**. Mark unresolved fields **Unknown** and state whether they block the pending action. Omit only optional presentation data. A checkpoint carries its own rules overrides, codex and asset index, so it can be restored alongside the two engine references.

| Section | Required contents |
| --- | --- |
| Manifest | Schema 1.0, engine version, campaign ID/name, branch ID, save revision, previous revision or branch parent, last resolved and pending turn IDs. Name the starting snapshot or parent explicitly. |
| Campaign codex | Agreed difficulty, death and dice modes, resource and advancement overrides, content preferences including theatricality, romance, character focus and interpersonal drama, stable geography, canon, discovered rules and bounded rulings. When applicable, include the System’s established voice, humor, theatrical style, known motives and loyalties, attitudes, authority and knowledge limits. Distinguish observed, inferred and rumored claims. |
| Protagonist | Identity, approved appearance, formative history, hobbies and nonprofessional competencies, personality, ambitions and hooks, current outfit description, aptitudes and specialty, level and XP, current/max resources, exact stock and equipped items, costs and limits of known abilities, injuries, cooldowns and pending build choices. |
| Allies and known actors | Stable IDs, known goals and knowledge, position, relationships with the protagonist and other actors, consequential shifts, relevant personal traits and interests, commitments, relevant gear and resources, capabilities and progression. |
| World and encounter | Location and world clock, routes and known obstacles, current objective, any open social beat or invitation, positions, opponents, conditions, encounter phase, threat and escape constraints. Include pending roll and known stakes if applicable. |
| Clocks and projects | IDs, owners, inputs already paid or reserved, due times, current stage, completion conditions and completed IDs for deduplication. Separate what occurred from when the protagonist learns it. |
| Journal and rewards | Quests, evidence, consequential milestones, opened and unopened caches, notable achievement and reward event IDs, and recent action receipts with before/after deltas. Keep enough ID history to guard against repeating irreversible grants. Retain a few established System callbacks and the events that earned them. |
| Pending view | Exact heading, scene text, one decision prompt, keyed choices with their full action text and visible status, plus separate illustration and navigation controls. Preserve the turn-tagged image prompt when a custom illustration button payload is used. Preserve an unresolved commitment if the current view is a roll request. |
| Art index | Actual available asset reference or unavailable marker, approved written character and style locks, portrait reference and approval status, and explicit status for concept art. Use the actual reference and record availability separately from approval. |
| Evidence gaps | Missing or disputed fields, the last verified source for each, and any action that must pause. |

Before export and restore, reconcile time, resources, quantities, event IDs, encounter position, pending decision, world clocks and branch lineage. Return a clear problem for any conflict involving the next action. Use complete snapshots as cross-chat handoffs. A short recap alone is insufficient for restoration.

Older checkpoints may omit creator details or a current outfit description. Preserve the recorded appearance, clothing and art status and use it to resume. Leave undocumented details open until established in play.

Older checkpoints may omit scene preferences, personal details and open social beats. Use the scene preference defaults for missing settings and carry forward established character facts. Restore the exact pending view first and introduce new opportunities through subsequent play.

## Knowledge and spoilers

Exported files are player-readable. Keep default saves spoiler-safe. Record observed clues, known pressures and world constraints. Keep undisclosed plans or secrets in working context while accessible. If exact continuation needs one of those values, offer an explicitly spoiler-labeled director section or separate source with player consent. If the player declines and the secret is later unavailable, explain the gap and agree how to preserve the evidence before resuming that thread. Never claim durable private memory. Apply the same principle to inaccessible art and rule files.
