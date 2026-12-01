# Image sources and data notes

This fork continues the MIT-licensed Elite Dangerous Rich Presence project by VeeLume.

See [README.md](README.md) for the original application overview and setup guide.

Newer ship and vehicle artwork is mapped in `elite_dangerous_rich_presence/vessels.json`. The project uses direct HTTPS image URLs for Rich Presence artwork. The sources are listed in [IMAGE_SOURCES.md](IMAGE_SOURCES.md).

The bundled vessel catalogue is used as a fallback when the remote catalogue cannot be reached. The remote catalogue endpoint points to this fork's `master` branch.

The 5.11 development updates add current vessel IDs, Fleet Carrier information, and additional journal events. They do not change the upstream Discord application ID.
