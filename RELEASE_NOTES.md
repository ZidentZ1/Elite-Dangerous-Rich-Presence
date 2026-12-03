# Elite Dangerous Rich Presence 5.13

A community-maintained update to the original Elite Dangerous Rich Presence application.

## Highlights

- Adds a configurable custom Discord Rich Presence button. Set its name and HTTPS link in the General settings.
- Adds a Wing and Multicrew indicator as the small Rich Presence image.
- Simplifies ship and Fleet Carrier hover text.
- Fixes version comparison in the existing startup update check. It now accepts both two-part tags such as `v5.13` and three-part tags such as `v5.13.0`.
- Retains the expanded vessel catalogue with 50 ship identifiers, the Nomad, Rhino and six standard and Guardian fighters.
- Retains Fleet Carrier journal tracking and carrier identity in Rich Presence.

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
