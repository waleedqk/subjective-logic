# CLAUDE.md

Python implementation of Subjective Logic (Jøsang). Current scope: **binomial opinions** only
(`src/subjective_logic/binomial_opinion.py`).

## Source of truth

The math must match the formalism exactly. The references are:

- Audun Jøsang, *Subjective Logic: A Formalism for Reasoning Under Uncertainty*, Springer, 2016 (“the book”).
- Audun Jøsang, “Categories of Belief Fusion”, *Journal of Advances in Information Fusion* 13.2 (2018).

**No guesswork.** If a formula, an edge case (u = 0, u = 1, zero evidence, ...) or a convention is
not clear from the code, the issue or these references, stop and ask the maintainer. Phrase the
question so it can be answered from the book or paper: name the operator, the case, and the
equation or section you think applies. Do not pick an interpretation and carry on.

## Every change must

1. **Have tests** in `tests/`. Cover the normal case and every edge case the change touches:
   vacuous (u = 1), dogmatic (u = 0), absolute (b = 1 or d = 1), zero evidence. Prefer expected values
   from worked examples in the book, and cite them (`# Book Eq 12.14`, `# Book Example ...`).
2. **Be simple.** Plain formulas, one step per line, names that match the book (`b`, `d`, `u`, `a`,
   `r`, `s`, `W`). No abstractions the change does not need.
3. **Be commented.** Each formula cites its equation number in the book. Each special case
   explains why it exists (for example: "both opinions are dogmatic, so the general formula divides
   by zero; the book defines this case separately in Eq ...").
4. **Have an example notebook** in `notebooks/` when it adds or changes user-facing functionality
   (for example multinomial opinions or a new operator). Show typical usage and the edge cases, with
   short markdown cells that explain the formalism and cite the book. Extend an existing notebook when
   the change fits it, or add a new numbered one (`04_...ipynb`). This is in addition to the tests, not
   instead of them.
5. **Update `CHANGELOG.md`.**

## Notation

| Symbol | Meaning |
|---|---|
| `b`, `d`, `u` | belief, disbelief, uncertainty, with `b + d + u = 1` |
| `a` | base rate (prior probability) |
| `P = b + a·u` | projected probability |
| `r`, `s` | positive and negative evidence |
| `W` | non-informative prior weight (2 for binomial opinions) |
| vacuous | `u = 1` (no evidence) |
| dogmatic | `u = 0` (infinite evidence) |

## Commands

Use the Makefile (uv; the venv is at `~/uv_venvs/sl_venv`, never `.venv` in the repo):

```bash
make test              # sync the venv and run the tests with coverage
make notebooks         # run every notebook and save its outputs (fails on any error)
make lab               # open the notebooks in JupyterLab
make format            # black
make update            # upgrade locked dependencies (commit the new uv.lock)
```

Add dependencies with `UV_PROJECT_ENVIRONMENT=~/uv_venvs/sl_venv uv add <pkg>` (`--dev` for dev tools).

## Workflow

Work is tracked as GitHub issues under the epic "Binomial opinion: conform to the formalism".
One branch and one PR per issue. Do not start an issue that still has unanswered open questions.
