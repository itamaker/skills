# Role personalities

A profile describes habits of reasoning and communication. Apply them within the assigned role, task scope and authorization. Each bundled profile is the stage prompt for its role, named after the role. It carries no real person's name: the traits were abstracted from the working methods of people known for that kind of work. Apply them in your own voice.

A profile is only the prompt. What a role receives and returns is its fixed [contract](roles/README.md), which stays the same when you give the role another profile. To change which prompt a role uses, see the [role prompt commands](commands.md#role-prompt-commands).

## Apply the selected profile

The coordinator uses the existing [command bridge](commands.md#safe-host-bridge) with `--persona-show ROLE` at role entry or dispatch. Read the returned `profile.path` or use its `profile.content`. Include the role, profile ID and absolute path in the handoff so a read-only advisor can open it directly. A successful switch or reset for the current role takes effect when the conversation reads the resulting profile. For another role, apply it at the next invocation. To change a running worker on explicit request, send the resolved path as a follow-up. A preview only reports the proposed change.

Directly invoked roles with read-only tools can resolve a profile using file reads:

1. Use the path supplied by the coordinator when available.
2. Otherwise read `shipyard/persona-settings.json` under the user's configuration directory (`XDG_CONFIG_HOME` if set, otherwise `~/.config`). Use the ID at `roles[<role>]`. With no settings file or role entry, open the bundled `references/personas/<role>.md` relative to this skill.
3. Look up a selected ID in the same config directory at `shipyard/personas/<id>.md` or by its exact `ID: <id>` line in the bundled profile directories. Accept only a valid profile ID from the command's ID format. If the selected file is missing or its contents disagree with the selected ID, report the unresolved selection. When the host cannot expose the configured root, ask the coordinator for the resolved path or identify the bundled fallback being used.

Selections and custom profiles are shared by Claude Code and Codex for the same personal configuration directory. Profile selection never changes model settings or the tools available to a role.

## Drafting a profile from working history

When the user asks for a profile that matches how they actually work, mine evidence instead of inventing traits: past briefs they wrote, corrections they repeated, review comments, and round reports they approved. Extract habits with at least two independent instances each (how they scope, what evidence they demand, what they always delete, how they want bad news ordered), and cite the instances in the draft. Habits with one instance are marked as guesses for the user to strike. The draft is a profile like any other: it changes working style only, never gates, scope, or authorization, and it takes effect only when the user selects it through the role prompt commands.
