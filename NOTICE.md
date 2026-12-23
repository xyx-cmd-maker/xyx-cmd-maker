# Attribution and changes

This repository is adapted from [`BEPb/BEPb`](https://github.com/BEPb/BEPb) at commit
`524fc29a7dbb33c61b143331bd3f0523d50b10ea` (23 December 2026). The upstream project is
by Andrej Marinchenko and is licensed under the MIT License; the original `LICENSE`
file is retained unchanged in this repository.

## Kept and adapted

- the idea of a dynamic GitHub profile with a contribution snake, 3D contribution
  calendar, badges, and GitHub statistics;
- the idea of an animated typing introduction, reimplemented as an original,
  self-hosted SVG (`assets/focus-light.svg`, `assets/focus-dark.svg`, built by
  `scripts/build_focus.py`) rather than the upstream third-party typing image;
- `.github/workflows/grid-snake.yml`, adapted from the upstream workflow with pinned
  action versions, explicit `contents: write` permission, and a concurrency group;
- `.github/workflows/profile-3d.yml`, adapted from the upstream workflow with an
  updated checkout/action version, the account's commit identity, and a no-op guard.

## Replaced or omitted

- The README copy, banner (`assets/banner-light.svg`, `assets/banner-dark.svg`),
  avatar asset, and repository prose were prepared for `xyx-cmd-maker`; the avatar
  is the public GitHub avatar of that account.
- The upstream author's name, contacts, social links, location, badges, trophies,
  visitor counters, personal statistics, and project links are not included.
- The upstream `Metrics.yml` workflow is not included: `lowlighter/metrics` requires a
  personal access token stored as a repository secret, which this adaptation does not
  create or store. GitHub Read Stats cards and repository-hosted GitHub Actions outputs
  are used instead.
- Upstream `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `simple_interest.sh`, and all
  personal image assets are not included.
