# Elite Dangerous Rich Presence 5.12

A community-maintained update to the original Elite Dangerous Rich Presence application.

## Highlights

- Adds support for newer ships: Type-11 Prospector, Caspian Explorer, Kestrel Mk II, Lynx Highliner, Anaconda Mk II, Panther Clipper Mk II, Corsair and other journal identifiers.
- Maps all 50 ship identifiers in the catalogue to ship artwork.
- Adds the Nomad ship-launched vehicle and Rhino SRV.
- Adds the three standard fighters: F63 Condor, GU-97 and Taipan.
- Adds the three Guardian fighters: XG7 Trident, XG8 Javelin and XG9 Lance.
- Identifies an active fighter by matching its ID in the RestockVehicle and LaunchFighter journal events.
- Adds Fleet Carrier name, callsign, current system and pending destination to Rich Presence.
- Bundles vessels.json with the Windows application and refreshes vessel data from this repository.

## Download and install

1. Download the Windows x64 ZIP asset from this release.
2. Extract the entire ZIP into a folder.
3. Run Elite Dangerous Rich Presence.exe.
4. Keep settings.json when updating if you want to preserve your settings.

Do not move the executable out of the extracted folder. It relies on the accompanying _internal folder.

## Source code

The source code is available in this repository. GitHub also generates source-code ZIP and tar.gz archives for the release tag. Those archives contain the same tagged source used to build this version.

## Known limitations

- The six fighter types are detected from journal events. If the current journal does not contain the matching RestockVehicle event, the app can only show a generic fighter label.
- Frontier's public catalogue does not currently provide verified direct model-specific image-file URLs for the six fighters. They use the standard Elite Dangerous icon.
- The Scarab SRV also uses the standard icon until a direct official image-file URL can be verified.
- Automated validation and Windows packaging passed. Live in-game and Discord behavior still requires testing with an active game session.

## AI disclosure

AI assistance from OpenAI ChatGPT was used during development to help research journal identifiers, draft and modify code, prepare tests, documentation and release workflows. The project maintainer directed the work and is responsible for the released fork. See [AI_DISCLOSURE.md](AI_DISCLOSURE.md) for the full disclosure.

## Credits

This project is based on the original [Elite-Dangerous-Rich-Presence](https://github.com/VeeLume/Elite-Dangerous-Rich-Presence) created by **VeeLume**. The original MIT License and copyright notice are retained in this repository.

This fork is maintained by **ZidentZ1**. It is an independent community fork and is not an official Frontier Developments or Discord product.
