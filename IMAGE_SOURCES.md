# Image sources

The five newly added ships and two newer vehicles use direct, public HTTPS image URLs in `vessels.json`. Discord's Gateway Activity Asset Image documentation allows an external image URL as the value of `large_image` or `small_image`. Discord proxies the image. The source must remain publicly accessible and return an image file.

This application uses the original upstream Discord Application ID. Existing upstream asset keys remain unchanged. The new artwork is externally hosted, so it does not need to be uploaded to the Discord Developer Portal. Change a URL in `SHIP_IMAGES` to replace an image. For a private/custom setup, host the file at a public HTTPS URL.

| Vessel | Image source |
| --- | --- |
| Type-11 Prospector | [Bastion press image](https://www.mynewsdesk.com/uk/bastion-uk/news/brace-for-impact-the-lakon-type-11-prospector-launches-today-in-arx-early-access-501568) |
| Caspian Explorer | [Elite Dangerous on X](https://x.com/EliteDangerous/status/2037219312327385113) |
| Kestrel Mk II | [Gizmodo coverage](https://es.gizmodo.com/velocidad-fuego-y-riesgo-asi-es-la-kestrel-mk-ii-de-elite-dangerous-2000223195) |
| Lynx Highliner | [Elite Dangerous official X artwork](https://x.com/EliteDangerous/status/2050277601785118865) |
| Anaconda Mk II | [Elite Dangerous release video](https://www.youtube.com/watch?v=SNUBEG6GQJ8) |
| Nomad | [Elite Dangerous Steam announcement](https://store.steampowered.com/news/app/359320/view/694271289525796947) |
| Rhino SRV | [Elite Dangerous Rhino update](https://store.steampowered.com/news/app/359320/view/694271289525796947) |

The Lynx image uses a clean official ship render without the large release-trailer title overlay. The image host controls availability and may change its URLs. If an image stops loading, replace its URL in `SHIP_IMAGES` with another public HTTPS image URL.

## References

- [Discord Gateway Events: Activity Asset Image](https://discord.com/developers/docs/events/gateway-events#activity-object-activity-asset-image)
- [PyPresence](https://github.com/qwertyquerty/pypresence)
- [Original project and MIT license](https://github.com/VeeLume/Elite-Dangerous-Rich-Presence)
