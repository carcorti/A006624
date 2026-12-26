# A006624 · Zarankiewicz thresholds

**Carlo Corti** · [PDF](paper/A006624.pdf) · [LaTeX](paper/A006624.tex) · [Terms](data/b006624.txt) · [Extremal matrices](data/a006624.txt)

How many ones force two rows to share at least four occupied columns?
For an `n` by `n+3` binary matrix the least such number is `a(n)`.
Equivalently, `a(n) = Z(n,n+3;2,4) + 1`, where Z is the largest weight
avoiding an all-one submatrix on two rows and four columns.

| Index | Threshold | Evidence |
| --- | --- | --- |
| 2–9 | 9, 14, 20, 27, 33, 41, 49, 57 | [OEIS A006624, revision 24](https://oeis.org/history/view?seq=A006624&v=24) |
| 10–13 | 65, 75, 85, 94 | [Andrew Kay, Appendix A.3, p. 37](https://andrewkay.name/maths/Efficient_algorithms_for_the_Zarankiewicz_problem.pdf#page=37), maxima 64, 74, 84, 93 plus one |
| 14 | **103** | Weight 102 and a reduction to five compatibility graphs |
| 15 | **114** | Weight 113 and a counting proof using eighteen columns |

In Kay's table read the row count along the horizontal axis and the column
count along the vertical axis. The article proves the last two thresholds
independently of that table. The b-file lists consecutive pairs `n a(n)`.
Each a-file block starts with `n a(n) W` followed by the binary rows of
a matrix of weight `W = a(n)-1`. These witnesses establish the lower
bounds. The article gives the upper bounds.

The first matrix was found with Codex assistance. Claude supplied the
second during review. Deleting original rows 2 and 4 successively gives
weights 106 and 99 at fixed width 18. These auxiliary examples do not
extend the sequence. See the article for the full contribution statement.

## Reproduce the checks

Use a clean checkout or extract the source ZIP and enter the directory
containing this README. Preserve LF endings. All inputs are plain files.
Use Python 3.10 or later (tested with CPython 3.12.3, standard library only).
The driver executes the Python listing from the article, so use trusted sources.

```sh
python3 -B verify.py
```

Expect `PASS: A006624 (Lean not run)`. A mismatch exits with an error.
The new package driver checks [SHA-256 hashes](checks.sha256) and the file
inventory, excluding the manifest itself and a root .git directory.
Keep build output outside this tree. The hashes detect changes relative
to the supplied manifest. To check hashes alone, run `sha256sum -c checks.sha256`.

- The driver compares the historical terms with transcribed values.
  It does not retrieve the references or recompute Kay's table.
- It compares both witnesses across the article, a-file and Lean supports,
  checks every four-column subset, and verifies the deletion weights.
- The original embedded listing gives clique numbers `7, 8, 8, 6, 8`.
  Each falls short of nine. The driver also checks pair costs by dynamic
  programming and tests the cyclic example.
- The two original supplementary enumerations share mathematical
  assumptions and generate the cases in different ways. To inspect their
  output separately run `python3 -B src/screen.py` (row construction,
  27 graphs) and `python3 -B src/audit.py` (column construction,
  including 15 extensions in the six-row case). Keep [w102.txt](src/w102.txt)
  beside the latter script. It holds the first matrix in the required format.

### Lean

Install [elan](https://github.com/leanprover/elan) and the toolchain pinned
in [formal/lean-toolchain](formal/lean-toolchain). Only the standard library
is needed. With Lean on PATH, run the combined check from the root.

```sh
elan toolchain install leanprover/lean4:v4.36.0
python3 -B verify.py --lean
```

Expect `PASS: A006624 including Lean`. To inspect just the declarations,
run `(cd formal && lean Bounds624.lean && lean Eighteen.lean)`.
Lean checks two witnesses and eight conditional arithmetic results.
The combinatorial reductions and completeness arguments are in the article.

### LaTeX

The article contains its bibliography, matrices and Python listing.
Use pdfLaTeX with Latin Modern, geometry, AMS packages, booktabs, microtype
and hyperref (TeX Live). Rebuild the PDF outside the source tree as follows.

```sh
(
  set -e
  build=$(mktemp -d)
  echo "$build"
  for pass in 1 2 3; do
    pdflatex -interaction=nonstopmode -halt-on-error \
      -output-directory="$build" paper/A006624.tex
  done
)
```

The output is `A006624.pdf` in the printed directory. No separate BibTeX
run is needed. The manifest covers the distributed PDF. A fresh build
may differ in timestamps or other metadata.

## Citation and license

[GitHub](https://github.com/carcorti/A006624) · **v1.0.1** ·
[Zenodo series DOI](https://doi.org/10.5281/zenodo.25658664)

[CITATION.cff](CITATION.cff) gives the preferred article citation.
The DOI identifies the full series of releases. See [LICENSE](LICENSE)
for the MIT + NO CLAUDE License (MITNC-1.0).
