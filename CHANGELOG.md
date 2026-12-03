# Changelog

## Unreleased

- Show a generic `Fleet Carrier` label in Discord hover text when carrier location is known but the carrier name has not yet arrived. Replace the fallback with the actual name when `CarrierStats` or a rename event provides it.

## 5.14.2

- Fix Discord RPC errors when no custom button is configured. Omit the buttons field instead of sending an empty list.
- Keep custom buttons enabled when both a valid name and HTTPS URL are configured.

## 5.14.1

- Fix settings content being clipped by enabling vertical scrolling in the settings window.
- Refresh Discord Rich Presence immediately after the custom button name or URL changes, without waiting for another journal event.
- Explain in General settings that Discord hides Rich Presence buttons from the account publishing the activity. Other users can see them.

## 5.14

- Use a distinct small Rich Presence icon for Wing and Multicrew. Wing uses the connected-people icon, while Multicrew uses the green people icon.
- Show the game mode normally when not grouped. During a Wing or Multicrew session, append the current group count, capped at four, to the state text.
- Track Wing membership from WingJoin and WingAdd journal events.
- Track available Multicrew membership from JoinACrew, CrewMemberJoins, CrewMemberQuits and KickCrewMember events.
- Preserve the configurable custom Discord Rich Presence button and Inara News example.
- Preserve expanded ship, vehicle, fighter and Fleet Carrier support.

## 5.13

- Add a configurable custom Discord Rich Presence button with a user-defined label and HTTPS URL.
- Add the Wing and Multicrew indicator as the small Rich Presence image.
- Simplify ship and Fleet Carrier hover text.
- Improve release version comparison so the existing startup check accepts both two-part and three-part tags.
- Preserve all 5.12 vessel, fighter, and Fleet Carrier functionality.

## 5.12

- Add the three standard ship-launched fighters and three Guardian fighters to the vessel catalogue.
- Identify the active player-controlled fighter by matching RestockVehicle and LaunchFighter journal IDs.
- Use a generic fighter label and the standard icon when the fighter type or its official artwork is unavailable.
- Map every ship journal ID to official Frontier ship artwork, plus Nomad, Scorpion and Rhino vehicle artwork.
- Use the standard Elite Dangerous presence icon when a direct vessel image is not mapped. The Scarab awaits a verified direct official image URL.
- Fix the Windows build workflow ZIP filename so the 5.12 artifact uploads correctly.
- Include `vessels.json` inside the Windows application package.
- Load the current vessel catalogue from the active development branch.
- Replace the Lynx Highliner trailer thumbnail with clean official artwork.
- Add an automated build check for the packaged vessel catalogue.

## 5.11

- Added Type-11 Prospector, Caspian Explorer, Kestrel Mk II, Lynx Highliner and Anaconda Mk II.
- Added Nomad as a ship-launched vessel (SLV), separate from SRVs, and added Rhino SRV support and image mappings.
- Added externally hosted vessel artwork for the new ships and vehicles.
- Added Fleet Carrier name, callsign, location and pending jump destination to Rich Presence.
- Added a Carrier Info setting.
- Added CarrierBuy, CarrierStats, CarrierLocation, CarrierJumpRequest, CarrierJumpCancelled and carrier rename journal events.
- Improved journal field handling and unknown SRV fallbacks.
- Made the bundled vessel database available when the remote catalogue cannot be reached.
- Moved release and vessel-data URLs to the fork.
