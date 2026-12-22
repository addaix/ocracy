# About this build

This documentation was built on **2026-12-22 02:44 UTC** from commit c9147a4 on branch main, for **ocracy 0.1.29** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | c9147a46960e74882a9130f3f77cea138625d64f |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ocracy         |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ocracy                                                                 |
| Run          | 50956215824                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | c9147a46960e74882a9130f3f77cea138625d64f (in the history of the built commit) |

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

Latest release: 0.1.29, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/ocracy && cd ocracy
git checkout c9147a46960e74882a9130f3f77cea138625d64f
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
