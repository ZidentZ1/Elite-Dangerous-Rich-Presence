<!-- Improved compatibility of back to top link: See: https://github.com/othneildrew/Best-README-Template/pull/73 -->
<a name="readme-top"></a>


<!-- PROJECT SHIELDS -->
<!--
*** I'm using markdown "reference style" links for readability.
*** Reference links are enclosed in brackets [ ] instead of parentheses ( ).
*** See the bottom of this document for the declaration of the reference variables
*** for contributors-url, forks-url, etc. This is an optional, concise syntax you may use.
*** https://www.markdownguide.org/basic-syntax/#reference-style-links
-->
[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![MIT License][license-shield]][license-url]



<!-- PROJECT LOGO -->
<!-- <br />
<div align="center">
  <a href="https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence">
    <img src="images/logo.png" alt="Logo" width="80" height="80">
  </a>
-->

<h3 align="center">Elite Dangerous Rich Presence</h3>

  <p align="center">
    A community-maintained Discord Rich Presence application for Elite Dangerous, based on VeeLume’s original project.
    <br />
    <a href="https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/blob/master/README.md"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/issues">Report Bug</a>
    ·
    <a href="https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/issues">Request Feature</a>
  </p>
</div>



<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>



<!-- ABOUT THE PROJECT -->
## About The Project
<p align="middle">
  <img src="https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/blob/master/images/presence.jpg?raw=true">
  <img src="https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/blob/master/images/settings.png?raw=true" height=600px>
</p>

<p align="right">(<a href="#readme-top">back to top</a>)</p>



### Built With

* [![pypresence][pypresence]][pypresence-url]
* [![flet][flet]][flet-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>





## Fork updates
### Where to edit ships and images

The vessel list is maintained in [vessels.json](https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/blob/feature/2026-ships-and-presence/elite_dangerous_rich_presence/vessels.json). It is source data, so you will not see it beside the `.exe` unless you open the packaged app's `_internal/elite_dangerous_rich_presence` folder. The Windows build now bundles this file and also refreshes it from this repository when the app starts.

Ship journal IDs and display names live under `SHIPS`. SRVs live under `SRVS`, ship-launched vehicles under `SLVS`, fighters under `FIGHTERS`, suits under `SUITS`, and image URLs under `SHIP_IMAGES`. The image mapping key must match the journal ID.

The six ship-launched fighters are identified from journal events. The app matches a fighter's ID from `LaunchFighter` to the model recorded earlier by `RestockVehicle`. The current journal file must contain that restock event. If it does not, the app displays a generic fighter label. The six fighters do not yet have verified model-specific direct image URLs from Frontier, so they use the standard Elite Dangerous icon.


This fork adds support for the following newer vessels:

- Ships: Type-11 Prospector, Caspian Explorer, Kestrel Mk II, Lynx Highliner and Anaconda Mk II.
- Vehicles: Rhino SRV, Nomad ship-launched vessel and the six standard/Guardian ship-launched fighters.
- Fleet Carrier presence: name, callsign, current system and pending jump destination.
- Local vessel catalogue fallback, with remote refresh from this repository.
- External vessel artwork URLs for the added ships and vehicles.

See [CHANGELOG.md](CHANGELOG.md) for the full change list and [IMAGE_SOURCES.md](IMAGE_SOURCES.md) for artwork links and setup notes.

The project started as [VeeLume/Elite-Dangerous-Rich-Presence](https://github.com/VeeLume/Elite-Dangerous-Rich-Presence), created by **VeeLume**. The original MIT License and copyright notice are retained. This fork is independently maintained by **ZidentZ1**.

## Credits and AI disclosure

This is a community fork, not an official Frontier Developments or Discord product. AI assistance from OpenAI ChatGPT was used during development for journal research, code changes, tests, documentation and release workflow preparation. The project maintainer directed the work and is responsible for the released fork. See [AI_DISCLOSURE.md](AI_DISCLOSURE.md) for details.

Version 5.12 passed automated Windows validation and packaging checks. Live in-game and Discord testing is still required.

<!-- GETTING STARTED -->
## Getting Started

To only use the app, unpack the latest release and run the Elite Dangerous Rich Presence.exe. To keep your settings between updates copy the settings.json file.

If you want to modify and build your own app, then follow the installation and usage guide.

### Prerequisites

* [uv](https://docs.astral.sh/uv/#getting-started)
  ```powershell
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- USAGE EXAMPLES -->
## Publishing a release

Maintainers can publish a Windows release from the GitHub Actions tab:

1. Open Actions and select `Publish Windows Release`.
2. Select the `master` branch.
3. Enter a release tag such as `v5.12.0`.
4. Run the workflow.

The workflow builds the Windows x64 app, verifies that the executable and `vessels.json` are packaged, creates the Git tag if needed, and publishes the release with the Windows ZIP. GitHub automatically provides source-code ZIP and tar.gz archives for the tag.

## Usage

<!-- Use this space to show useful examples of how a project can be used. Additional screenshots, code examples and demos work well in this space. You may also link to more resources. -->

To run the app without building an executable:
```powershell
uv run python -m elite_dangerous_rich_presence
```
To build the executable:
```powershell
./build.bat
```

<!-- _For more examples, please refer to the [Documentation](https://example.com)_ -->

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- ROADMAP -->
## Roadmap

There are currently no features planned, if you have a feature that is missing please [open an issue](https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/issues)

See the [open issues](https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/issues) for a full list of proposed features (and known issues).

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTRIBUTING -->
## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

If you have a suggestion that would make this better, please fork the repo and create a pull request. You can also simply open an issue with the tag "enhancement".
Don't forget to give the project a star! Thanks again!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- LICENSE -->
## License

Distributed under the MIT License. See `LICENSE` for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- CONTACT -->
## Contact

Project Link: [https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence](https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence)

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

* [Best-README-Template](https://github.com/othneildrew/Best-README-Template)
* [Elite Dangerous Assets](https://github.com/Venefilyn/EDAssets)

<p align="right">(<a href="#readme-top">back to top</a>)</p>



<!-- MARKDOWN LINKS & IMAGES -->
<!-- https://www.markdownguide.org/basic-syntax/#reference-style-links -->
[contributors-shield]: https://img.shields.io/github/contributors/ZidentZ1/Elite-Dangerous-Rich-Presence.svg?style=for-the-badge
[contributors-url]: https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/ZidentZ1/Elite-Dangerous-Rich-Presence.svg?style=for-the-badge
[forks-url]: https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/network/members
[stars-shield]: https://img.shields.io/github/stars/ZidentZ1/Elite-Dangerous-Rich-Presence.svg?style=for-the-badge
[stars-url]: https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/stargazers
[issues-shield]: https://img.shields.io/github/issues/ZidentZ1/Elite-Dangerous-Rich-Presence.svg?style=for-the-badge
[issues-url]: https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/issues
[license-shield]: https://img.shields.io/github/license/ZidentZ1/Elite-Dangerous-Rich-Presence.svg?style=for-the-badge
[license-url]: https://github.com/ZidentZ1/Elite-Dangerous-Rich-Presence/blob/master/LICENSE
[product-screenshot]: images/screenshot.png
[pypresence]: https://img.shields.io/badge/pypresence-00bb88.svg?style=for-the-badge&logo=discord&logoWidth=20
[pypresence-url]: https://github.com/qwertyquerty/pypresence
[flet]: https://img.shields.io/badge/flet-db0f49.svg?style=for-the-badge
[flet-url]: https://flet.dev/
