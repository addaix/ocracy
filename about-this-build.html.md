# About this build

This documentation was built on **2026-12-23 15:54 UTC** from commit 6e34441 on branch main, for **ocracy 0.1.31** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 6e34441b2a5c9e4a17f99c43d363ee2d84b01eb5 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ocracy         |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ocracy                                                                 |
| Run          | 51374261650                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 6e34441b2a5c9e4a17f99c43d363ee2d84b01eb5 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.28  |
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

Latest release: 0.1.31, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/ocracy && cd ocracy
git checkout 6e34441b2a5c9e4a17f99c43d363ee2d84b01eb5
pip install "epythet==0.2.28"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
