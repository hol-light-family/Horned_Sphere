# Sources of the documents

The LaTeX sources of the three PDFs in `doc/`, and the script that checks the
formulas of Section 5 of the blueprint numerically.

| path | contents |
|---|---|
| `blueprint.tex`, `s0-intro.tex` to `s6-library.tex` | the blueprint, one file for each section |
| `pairs/pairs.py` | makes `pairs/definitions.tex` and `pairs/statements.tex`: every definition and statement of the blueprint next to its HOL Light text, cut out of the sources here and in `src/` |
| `pairs/definitions.tex`, `pairs/statements.tex` | what `pairs.py` makes |
| `check-example.py` | a numerical test of the formulas of Section 5 (Section 6 of the blueprint mentions it) |

To make the PDFs (with `pdflatex` and `python3`), in this directory:

```
pdflatex blueprint; pdflatex blueprint; pdflatex blueprint
cd pairs
python3 pairs.py
pdflatex definitions; pdflatex definitions
pdflatex statements; pdflatex statements
```

The blueprint comes first, because the other two refer to its numbers. Then
copy `blueprint.pdf`, `pairs/definitions.pdf` and `pairs/statements.pdf` to
`doc/`. None of the three runs gives LaTeX warnings.

`python3 check-example.py` samples points and tests the conditions (T4) to
(T9) of a template on them, in a few seconds; it ends with `all passed`. It
proves nothing, but it catches slips in the coordinates.
