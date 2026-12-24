# Attribution and changes

This repository is adapted from [`BEPb/BEPb`](https://github.com/BEPb/BEPb) at commit
`524fc29a7dbb33c61b143331bd3f0523d50b10ea` (23 December 2026). The upstream project is
by Andrej Marinchenko and is licensed under the MIT License. The original `LICENSE`
file is retained unchanged in this repository.

## Profile design

- The text and research links describe Yuxuan Xia (`xyx-cmd-maker`).
- OpenAI's image generation tool produced the five-fingered robotic hand and
  rover landscapes. The SVGs add orbiting lights in `assets/orbit.svg` and a
  character-by-character title and illuminated route in `assets/trajectory.svg`.
  Both scenes are conceptual illustrations.
- The lettering uses outlines set in Manrope (© 2019 The Manrope Project Authors)
  and IBM Plex Mono (© 2017 IBM Corp.). Both fonts use the
  [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/).
  The images contain no font files, external font requests, scripts or tracking resources.
- The earlier banner, avatar, animated typing strip and their build scripts remain
  in the repository for reference. The current README uses text in place of badge
  rows and omits third-party statistics cards.

## Adapted workflows

- `.github/workflows/grid-snake.yml` generates the contribution snake with pinned
  action versions, explicit `contents: write` permission and a concurrency group.
- `.github/workflows/profile-3d.yml` generates the 3D contribution calendar with an
  updated checkout/action version, the account's commit identity and a no-op guard.

The upstream author's personal assets, contact details, project links and statistics
are omitted, as are the upstream `Metrics.yml`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`
and `simple_interest.sh`.
