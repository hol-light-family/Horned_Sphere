# Horned_Sphere: Alexander's horned sphere in HOL Light

A complete formalization in [HOL Light](https://github.com/jrh13/hol-light) of Alexander's horned sphere, following
the blueprint

> *Alexander's horned sphere: a blueprint for a formalization in HOL Light*, 23 pp., 23 November 2026
> (`doc/blueprint.pdf`).

Alexander's horned sphere is a subset of R^3 that is homeomorphic to the 2-sphere, while the unbounded component of
its complement is not simply connected, so that no homeomorphism of R^3 onto itself takes it to the round sphere
(J. W. Alexander, *An example of a simply connected surface bounding a region which is not simply connected*,
Proc. Nat. Acad. Sci. USA 10 (1924), 8-10, doi:10.1073/pnas.10.1.8).

<a href="https://hol-light.github.io/benchmark-results/"><img src="https://img.shields.io/badge/hol%20light%20benchmark-8A2BE2" alt="Proofs are continuously checked by HOL Light Benchmarks" /></a>

## Main theorem

`THEOREM_5_12` in `src/s5-example.ml` is proved with no hypotheses, using only HOL Light's three standard axioms
(`ETA_AX`, `SELECT_AX`, `INFINITY_AX`). The development contains no unproved steps.

    |- horned = sysphere exA (genP exs exP) /\
       horned homeomorphic sphere(vec 0:real^3,&1) /\
       ~simply_connected(outside horned) /\
       ~(?h h'. homeomorphism ((:real^3),(:real^3)) (h,h') /\
                IMAGE h horned = sphere(vec 0,&1))

Here `horned` is an explicit set, defined in `src/s5-example.ml` without the choice operator:

    horned = closure(exA UNION
                     UNIONS {IMAGE (sw exs w) (exP F) UNION IMAGE (sw exs w) (exP T) |
                             w IN (:bool list)})

The first conjunct says that it is the sphere of the system given by the template of Section 5 of the blueprint.
The other three are the theorem: (A) the set is homeomorphic to the unit sphere of R^3; (B) the unbounded component
of its complement (`outside`) is not simply connected; (C) no homeomorphism of R^3 onto itself maps it onto the unit
sphere.

The development proves (A), (B) and (C) first for arbitrary systems, given only by their properties; coordinates
occur only in Section 5, which writes down one example. All of these are also proved with no hypotheses:

| theorem | statement | file |
|---|---|---|
| `THEOREM_2_6` | (A) for every system: the parametrization `paramF`, made from coherent pieces, is a homeomorphism of the standard sphere (the surface of a box) onto the sphere of the system, which is therefore homeomorphic to the unit sphere | `src/s2-systems.ml` |
| `THEOREM_3_10` | in every hooked system, a certain loop is not null-homotopic in the complement of the sphere | `src/s3-hooked.ml` |
| `THEOREM_3_11` | (B) for every hooked system whose loop meets the unbounded component of the complement of the first filled stage | `src/s3-hooked.ml` |
| `THEOREM_3_12` | (C) for every hooked system | `src/s3-hooked.ml` |
| `THEOREM_4_3` | a template gives a hooked system | `src/s4-templates.ml` |
| `THEOREM_5_11` | the explicit sets and maps of Section 5 form a template | `src/s5-example.ml` |
| `THEOREM_5_12` | the theorem above | `src/s5-example.ml` |

Each lemma and theorem of the blueprint is a theorem with the name of its number (Lemma 2.2(c) is `LEMMA_2_2_C`,
Theorem 5.12 is `THEOREM_5_12`), and a comment in the files refers to every item; other theorems are helpers.
`doc/results.tsv` lists the HOL Light names of every item.

## What has to be trusted

- **HOL Light's kernel and its three axioms.**
- **The statement.** Apart from the constant `horned`, the statements (A), (B) and (C) of `THEOREM_5_12` are
  written in the notions of HOL Light's library: `homeomorphic`, `sphere`, `simply_connected`, `outside` and
  `homeomorphism`. So nothing of the development has to be read to know that there is a wild sphere in R^3, and
  `audit/` proves that consequence, `WILD_SPHERE_EXISTS`, in which no constant of the development occurs. To know
  which set the theorem is about, one reads the definition of `horned` and the 20 definitions of the development
  that it depends on. HOL Light itself computes this list (see `audit/README.md`): the square, the maps
  `phi`, the pants with its cuffs and the side `stdA` of the standard sphere in `src/s1-standard.ml`, the
  compositions `sw` in `src/s4-templates.ml`, and the similarities, the two pieces and the first piece of the
  example in `src/s5-example.ml`.
- **An audit of the statement** is in `audit/`. It contains:
  - the theorem in the notions of the library only, both for a set (`WILD_SPHERE_EXISTS`) and in the textbook form
    for an embedding of the 2-sphere (`WILD_EMBEDDING_EXISTS`);
  - sanity theorems: the round sphere has neither of the properties (B) and (C), so that they are not vacuous;
    and the unbounded component of the complement of `horned` is nonempty and path connected, with a loop that is
    not null-homotopic with its base point fixed;
  - a check, by HOL Light itself, that the example is explicit as the blueprint asks: no definition of Sections 4
    and 5 uses the choice operator, nor does any definition of the development that they, `THEOREM_5_11` or
    `THEOREM_5_12` depend on.

`doc/definitions.pdf` and `doc/statements.pdf` print every definition and every statement of the blueprint next to
its HOL Light text, with the file in `src/` and the line where the text is.

## Building

The development needs a built HOL Light. We checked it with HOL Light commits `924faf0c` (2026-06-09) and
`7356947b` (2026-12-02), both with OCaml 4.14.1; the formalization was also checked with the opam package
`hol_light` 3.0.0 (OCaml 4.14.0, camlp5 8.03.02). Start HOL Light in the root directory of this repository. HOL
Light's load path is first the current directory and then the HOL Light directory, so `src/...` is found here and
`Multivariate/...` in HOL Light. Then:

```
loadt "make.ml";;      (* load the development *)
loadt "check.ml";;     (* load it and print the main theorems, their hypotheses and the axioms *)
```

To run non-interactively from the shell (in the repository root):

```
echo 'loadt "check.ml";;' | LINE_EDITOR=env /path/to/hol-light/hol.sh
```

(`LINE_EDITOR=env` runs the toplevel without the `ledit` line editor that `hol.sh` uses by default.)

`make.ml` first loads HOL Light's `Multivariate/moretop.ml`, then the five files of `src/`, one for each section
of the blueprint. Each file loads the one before it with `needs`, and the first loads `Multivariate/moretop.ml`,
so any file can also be loaded on its own.

Measured (CPU time) with HOL Light `7356947b` in a fresh session of the standard bytecode toplevel (one core),
peak memory about 3.7 GiB:

| stage | time |
|---|---|
| HOL Light core | 1.0 min |
| Multivariate up to `moretop.ml` | 20.5 min |
| the development (`src/`) | 4.7 min |
| **total** | **26.2 min** |

With HOL Light `924faf0c` the total was 30.4 min, of which 5.5 min for the development. `doc/timing.tsv` gives
the time for each file. The audit (`loadt "audit/check.ml";;`) adds less than a second.

## Repository layout

| path | contents |
|---|---|
| `make.ml`, `check.ml` | load the development; load it and print the main theorems |
| `src/` | the development, about 10,900 lines in five files: `s1-standard.ml` (conventions, maps of the circle, the commutator loop, the standard pants and the standard sphere), `s2-systems.ml` (systems and (A)), `s3-hooked.ml` (hooked systems, the loop, (B) and (C)), `s4-templates.ml` (a template gives a hooked system) and `s5-example.ml` (the explicit template and the final theorem) |
| `audit/` | the audit of the statement; see `audit/README.md` |
| `holtrace/` | scripts that re-check everything with HOLTrace; see `holtrace/README.md` |
| `doc/blueprint.pdf` | the blueprint that the formalization follows: every definition and statement, with proofs, the representation in HOL Light and the dependencies between the items |
| `doc/definitions.pdf`, `doc/statements.pdf` | every definition and every statement of the blueprint next to its HOL Light text |
| `doc/results.tsv` | one row per numbered item of the blueprint: its kind, title and the items it uses (from the blueprint's table of dependencies), the HOL Light names that the two PDFs give for it with their files and lines, and the helper theorems named after it |
| `doc/timing.tsv` | load time of each file |
| `doc/src/` | the LaTeX sources of the three PDFs, the script `pairs/pairs.py` that makes the two documents of pairs, and the numerical test of Section 5 that the blueprint mentions; see `doc/src/README.md` |

## Independent re-checking

HOL Light's core, Multivariate up to `moretop.ml`, the development and the audit were recorded as a
[HOLTrace](https://holtrace.cr.yp.to/) proof trace: 57,577,432 primitive inferences in a 1.55 GB file (as
written, not pruned), made with HOL Light `7356947b`.

- HOLTrace's C checker, written independently of HOL Light, accepted it.
- It was then replayed through HOL Light's kernel in a fresh session of a copy whose kernel files are unchanged,
  after the library had been loaded normally.
  - The kernel matched the trace's definitions of all 830 constants of the library against the session's.
  - It re-derived `WILD_SPHERE_EXISTS`, whose statement has only constants of the library, `THEOREM_5_12` and
    the other main theorems, each with no hypotheses and the stated conclusion; the session's axioms were the
    three standard ones.

`holtrace/README.md` gives the details and a script that reproduces the check.

## Provenance

- The formalization follows the blueprint item by item; the blueprint gives the proofs at the level of detail of
  the formalization. Its proof of Theorem 3.10 is not the classical one, which computes the fundamental group of
  the complement with the theorem of Seifert and van Kampen. It uses instead pasting of continuous maps,
  compactness, a continuous logarithm on a disk, and that the identity of the circle is not null-homotopic.
- The blueprint and the formalization were produced with Claude (Anthropic) under the direction of Freek Wiedijk.
- This repository adds to them `make.ml`, `check.ml`, the audit, the HOLTrace scripts, `doc/results.tsv`,
  `doc/timing.tsv` and this file; the files of `src/` are those of the formalization, with their `needs` lines
  adapted to this layout.
