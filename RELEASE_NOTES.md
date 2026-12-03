# Elite Dangerous Rich Presence 5.14

A community-maintained update to the original Elite Dangerous Rich Presence application.

## Highlights

- Uses a separate small Rich Presence icon for Wing and Multicrew. Wing uses the connected-people icon, and Multicrew uses the green people icon.
- Keeps the game mode as the state when you are not grouped.
- During a Wing or Multicrew session, shows the group count in the classic Rich Presence state text, for example `Open (2 of 4)`. The count is capped at four.
- Tracks Wing membership through `WingJoin` and `WingAdd` journal events.
- Tracks available Multicrew membership through `JoinACrew`, `CrewMemberJoins`, `CrewMemberQuits` and `KickCrewMember` journal events.
- Keeps the configurable custom Discord Rich Presence button. The General settings use Inara News as the example link.
- Retains the expanded vessel catalogue with 50 ship identifiers, Nomad, Rhino and all six standard and Guardian fighters.
- Retains Fleet Carrier journal tracking and carrier identity in Rich Presence.
- Retains the existing startup update notification.

## Group count behavior

The Wing and Multicrew count appears as ordinary Rich Presence state text, such as `Open (2 of 4)`. This release does not use Discord's native Party Information fields or add a Join button.

Counts depend on the membership events present in the local journal. When the local journal does not report every crew member, the displayed Multicrew count can remain partial.

## Download and install

1. Download the Windows x64 ZIP asset from this release.
2. Close the previous application.
3. Extract the entire ZIP into your application folder and overwrite the old application files.
4. Keep your existing `settings.json` to preserve your settings.
5. Run `Elite Dangerous Rich Presence.exe`.

Do not move the executable out of the extracted folder. It relies on the accompanying `_internal` folder.

## Update notifications

The existing `Check for Updates` setting checks the latest published GitHub Release when the application starts. When a newer release exists, Windows displays a notification that opens the release page. Download and install the new ZIP manually. The application does not automatically replace its executable.

## Known limitations

- The six fighter types are detected from journal events. If the current journal does not contain the matching `RestockVehicle` event, the app can only show a generic fighter label.
- Frontier's public catalogue does not currently provide verified direct model-specific image-file URLs for the six fighters. They use the standard Elite Dangerous icon.
- The Scarab SRV also uses the standard icon until a direct official image-file URL can be verified.
- Automated validation and Windows packaging are used for release checks. Live in-game and Discord behavior still requires testing with an active game session.

## AI disclosure

AI assistance from OpenAI ChatGPT was used during development to help research journal identifiers, draft and modify code, prepare tests, documentation and release workflows. The project maintainer directed the work and is responsible for the released fork. See [AI_DISCLOSURE.md](AI_DISCLOSURE.md) for the full disclosure.

## Credits

This project is based on the original [Elite-Dangerous-Rich-Presence](https://github.com/VeeLume/Elite-Dangerous-Rich-Presence) created by **VeeLume**. The original MIT License and copyright notice are retained in this repository.

This fork is maintained by **ZidentZ1**. It is an independent community fork and is not an official Frontier Developments or Discord product.
