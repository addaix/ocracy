# About this build

This documentation was built on **2026-12-14 18:49 UTC** from commit 2b4143e on branch main, for **ocracy 0.1.27** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.1.27) is behind the latest release on PyPI (0.1.28): `pip install ocracy` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 2b4143e85a8b359a818f61429f573d61c5fc8c6d |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ocracy         |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ocracy                                                                 |
| Run          | 49364490926                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 2b4143e85a8b359a818f61429f573d61c5fc8c6d (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.26  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #7a3a80                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.1.28, newer than the documented version (0.1.27).

## Reproduce

```bash
git clone https://github.com/addaix/ocracy && cd ocracy
git checkout 2b4143e85a8b359a818f61429f573d61c5fc8c6d
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
