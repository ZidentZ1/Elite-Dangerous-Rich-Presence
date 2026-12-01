# Image sources and data notes

This fork continues the MIT-licensed Elite Dangerous Rich Presence project by VeeLume.

See [README.md](README.md) for the original application overview and setup guide.

Newer ship and vehicle artwork is mapped in `elite_dangerous_rich_presence/vessels.json`. The project uses direct HTTPS image URLs for Rich Presence artwork. The sources are listed in [IMAGE_SOURCES.md](IMAGE_SOURCES.md).

The bundled vessel catalogue is used as a fallback when the remote catalogue cannot be reached. The remote catalogue endpoint points to this fork's `master` branch.

The 5.11 development updates add current vessel IDs, Fleet Carrier information, and additional journal events. They do not change the upstream Discord application ID.


## Upcoming vessel watchlist

Frontier previewed the Copperhead in its 26 November 2026 developer log. It is not mapped in the live vessel catalogue yet. Add it only after release notes or a live journal capture confirms its exact journal identifier and image source. This avoids publishing a guessed ship key that would never match the journal.

Source: [Elite Dangerous November 2026 Dev Log](https://store.steampowered.com/news/app/359320/view/676264505051710421)
