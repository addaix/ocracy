# About this build

This documentation was built on **2026-12-21 19:51 UTC** from commit e56dfb5 on branch main, for **ocracy 0.1.28** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.1.28) is behind the latest release on PyPI (0.1.29): `pip install ocracy` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | e56dfb545d5ded1122d40c24876149db434340df |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ocracy         |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ocracy                                                                 |
| Run          | 50884636050                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | e56dfb545d5ded1122d40c24876149db434340df (in the history of the built commit) |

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

Latest release: 0.1.29, newer than the documented version (0.1.28).

## Reproduce

```bash
git clone https://github.com/addaix/ocracy && cd ocracy
git checkout e56dfb545d5ded1122d40c24876149db434340df
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
