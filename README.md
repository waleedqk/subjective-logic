# subjective-logic

A subjective logic implementaion in python

## Install

```bash
python -m pip install subjective-logic --force-reinstall
```

### Developer Install

Development uses [uv](https://docs.astral.sh/uv/) through the `Makefile`. The virtual environment
is created at `~/uv_venvs/sl_venv` (override with `make VENV=/path/to/venv ...`).

```bash
make install   # create or sync the venv from uv.lock
make test      # run the tests with coverage
make notebooks # run the example notebooks
make lab       # open the notebooks in JupyterLab
make format    # format with black
make build     # build the sdist and wheel into dist/
make update    # upgrade dependencies to their latest allowed versions
make help      # list all targets
```

To run something else in the venv: `UV_PROJECT_ENVIRONMENT=~/uv_venvs/sl_venv uv run <command>`.

## Examples

The [`notebooks/`](notebooks) directory has runnable examples:

| Notebook | Shows |
|---|---|
| [01_creating_opinions](notebooks/01_creating_opinions.ipynb) | Creating opinions directly, from evidence and from JSON. Vacuous, dogmatic and absolute opinions |
| [02_fusing_opinions](notebooks/02_fusing_opinions.ipynb) | Updating opinions with cumulative and averaging fusion, and their edge cases |
| [03_trust_discounting](notebooks/03_trust_discounting.ipynb) | Deriving opinions from advisors' opinions with trust discounting, then fusing them |

Open them with `make lab`, or run them all with `make notebooks`.

## References

Audun Jøsang. “Categories of Belief Fusion”. In: _Journal of Advances in Information Fusion_ 13.2 (2018), pp. 235–254.

Audun  Jøsang. _Subjective  Logic  -  A  Formalism  for  Reasoning  Under  Uncertainty_. Artificial Intelligence: Foundations, Theory, and Algorithms. Springer, 2016
