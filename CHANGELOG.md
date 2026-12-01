# Changelog

## 5.12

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
