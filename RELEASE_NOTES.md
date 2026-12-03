# Elite Dangerous Rich Presence 5.14.2

A corrective patch for the custom Discord Rich Presence button.

## Fix

- Prevents Discord RPC from rejecting Rich Presence updates when no custom button is configured. The app now omits the `buttons` field unless both a valid button name and HTTPS URL are present.
- Keeps the custom Inara link button available when both fields are populated.
- Retains the immediate Rich Presence refresh when button settings change.
- Retains the scrollable settings window and all v5.14.1 features.

## Custom button behavior

The Discord RPC protocol rejects an explicitly supplied empty button array. When both custom button fields are empty, or either field is invalid, this release leaves the `buttons` field out of the activity payload. When both fields are valid, it sends one button.

Discord hides Rich Presence buttons from the account that publishes the activity. Ask another Discord account or a friend to verify the button on your profile.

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
