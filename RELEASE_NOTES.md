# Elite Dangerous Rich Presence 5.14.1

A community-maintained patch release for the original Elite Dangerous Rich Presence application.

## Fixes

- Enables vertical scrolling in the settings window so every settings section remains accessible in the fixed-size window.
- Refreshes Discord Rich Presence as soon as the custom button name or URL is saved. You no longer need to wait for another journal event.
- Sends an explicit empty button list when the custom button is cleared or invalid, preventing an old button from being retained.
- Adds an explanation beside the custom button fields: Discord does not show Rich Presence buttons to the account that publishes the activity. Other users can see them on the profile.

## Custom button verification

Enter a button name and a valid HTTPS URL in General settings. Move focus away from the field to save it. The activity refreshes automatically. To verify the button, view your profile from another Discord account or ask a friend to check it. Discord hides the button from your own view of your activity.

## Retained features

- Separate Wing and Multicrew small images.
- Wing and Multicrew state counts, capped at four.
- Expanded ship, SRV, SLV and fighter support.
- Fleet Carrier information and hover text.
- Existing startup update notification.

## Download and install

1. Download the Windows x64 ZIP asset from this release.
2. Close the previous application.
3. Extract the entire ZIP into your application folder and overwrite the old application files.
4. Keep your existing `settings.json` to preserve your settings.
5. Run `Elite Dangerous Rich Presence.exe`.

Do not move the executable out of the extracted folder. It relies on the accompanying `_internal` folder.

## Update notifications

The existing `Check for Updates` setting checks the latest published GitHub Release when the application starts. When a newer release exists, Windows displays a notification that opens the release page. Download and install the new ZIP manually. The application does not automatically replace its executable.

## AI disclosure

AI assistance from OpenAI ChatGPT was used during development to help research journal identifiers, draft and modify code, prepare tests, documentation and release workflows. The project maintainer directed the work and is responsible for the released fork. See [AI_DISCLOSURE.md](AI_DISCLOSURE.md) for the full disclosure.

## Credits

This project is based on the original [Elite-Dangerous-Rich-Presence](https://github.com/VeeLume/Elite-Dangerous-Rich-Presence) created by **VeeLume**. The original MIT License and copyright notice are retained in this repository.

This fork is maintained by **ZidentZ1**. It is an independent community fork and is not an official Frontier Developments or Discord product.
