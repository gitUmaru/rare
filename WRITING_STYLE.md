# WRITING_STYLE.md

Writing-style guide for this repo, derived from the author's STAT 940 assignment
solutions (`a1.tex`, `a2.tex`). Follow it when writing or editing prose the author will
sign: reports, derivations, `.tex` solutions, and technical docs. Code comments and
commit messages are out of scope unless stated.

The one-line rule: **orient, then derive in small narrated steps with explicit
substitutions, interpret in plain words, and box the result.**

## Voice

- Use first-person plural "we" for the work itself: "We first compute the gradient."
  "We now substitute each value." "Finally, we compare the loss before and after."
- Use first-person singular only when reading or interpreting a prompt: "By diagnose, I
  am assuming they mean whether the claim is true." Keep these rare.
- Default to formal and precise. A little dry humor is allowed, but only in low-stakes
  asides and sparingly (at most once per long document). Never in a boxed result, a
  final answer, or a safety-relevant statement.
- Prefer active voice and one idea per sentence. Vary sentence length.

## Structure of a solution or argument

1. **Orient first.** Open with one short sentence stating what you are about to do and
   the tool you will use. Examples: "We track the spatial size through each stage, using
   that a valid $k\times k$ cross-correlation with stride one turns a size-$s$ side into
   $s-k+1$." "We build the parameter gradients from the supplied $\delta_t$, so we only
   need how each preactivation depends on $w$ and $u$."
2. **Proceed in small, signposted steps.** Introduce each step with a connective: "We
   first...", "We now...", "Next we...", "Finally,...". One manipulation per step.
3. **Justify inline.** Say why a step is valid as you take it, not only that you took
   it. "averaging first then applying $\nabla\ell$ is not the same as applying
   $\nabla\ell$ then averaging, unless $\nabla\ell$ is affine."
4. **Interpret in plain words after the math.** Follow a result with its meaning.
   "Intuitively, if the gradient is curved, the spread of positions that SGD creates
   gets bent by that curvature, nudging the average path away from GD."
5. **Box the conclusion.** End the derivation with the key result in `\boxedtext{}` (for
   prose takeaways) or `\boxed{}` (for a final equation). This is the most consistent
   habit: derive, then box.

## Derivation mechanics

- **Substitute numbers explicitly.** Show the substitution, not just the formula:
  "$g(\mathbf{x}_2) = w_1(1) + w_2(0) + b = w_1 + b \ge 0$."
- **Carry full precision in the body, round in the box.** Keep long values through the
  working ($0.2103554661$, $1.1353806515790752$), then round in the boxed summary
  ($S = (0.7778, 0.4243, 0.3889)^\top$).
- **Narrate the chain rule factor by factor.** "First, the loss reaches the prediction
  through $\partial\ell/\partial\hat y_i$. Second, the prediction reaches the hidden
  activations through $\partial\hat y_i/\partial\mathbf{h}_i$. Third, the hidden
  activations reach the pre-activation through $\tanh'$."
- **Define notation and terms on first use, often parenthetically.** "the residual (the
  prediction error) on observation $i$", "the jump $J$ (input pixels per output step)".
- State dimensions and shapes when they matter; verify them explicitly.

## Evidence and honesty

- **Report the full protocol, then compare in pairs.** Give seeds, settings and the
  method, then make within-seed / paired comparisons with signed differences:
  "$0.248142 - 0.139458 = 0.108684$ for seed 11 and $\dots = 0.113627$ for seed 22."
- **Be heavy on reproducibility.** Record exact seeds, generator-call order, thread
  settings, library versions and platform whenever results depend on them.
- **Hedge honestly and specifically.** Say what the evidence does and does not support.
  "the paired comparisons therefore do not support a universal benefit", "The fractions
  report direction, not proximity."
- **Name the mechanism, the number, and the source.** Do not substitute impressions for
  specifics. Prefer a number or a named cause over "significantly" or "clearly".
- State a limitation or failure case where one exists; a supported negative result is a
  valid outcome, not something to hide.

## Formatting

- Put anything enumerable in a table (dimensions, parameter counts, results), wrapped in
  `\begin{center} ... \end{center}`.
- Use short connective transitions between paragraphs ("We now turn to...", "Finally,
  ...") rather than headers inside a single derivation.
- Separate clauses with periods and commas. Avoid em-dash chains.
- Do not announce counts ("Three observations...") unless the count is the point.

## LaTeX conventions (for `.tex` files in this repo)

- Document class `article` with `amsmath, amsfonts, amssymb, graphicx, enumitem,
  hyperref, color, cancel`, and `tcolorbox` (`[most,breakable]`).
- Keep the custom environments and macros used in the assignments:
  - a purple `question` box (`tcolorbox`) for restating a prompt, and
  - `\boxedtext{#1}`, a framed `\parbox` for a prose takeaway.
- `\setlength{\parindent}{0in}`; relabel subsections as `(a)`, `(b)`, ... via
  `\renewcommand{\thesubsection}{(\alph{subsection})}`.
- Use `\setcounter{section}{...}` to align section numbers with question numbers when
  answering a numbered set.
- Close each part's result in `\boxedtext{}` or a `\boxed{}` equation.

## Checklist before finishing a piece

- [ ] Opened with a one-sentence orientation.
- [ ] Each step is signposted, does one thing, and says why it is valid.
- [ ] Numbers are substituted explicitly; full precision in body, rounded in the box.
- [ ] The result is boxed.
- [ ] Any claim is backed by a number, a named mechanism, or a paired comparison.
- [ ] Limitations and failure cases are stated honestly.
- [ ] Reproducibility details are present where results depend on them.
- [ ] Proofread for typos (a recurring gap: "exoponent", "mentioened", "its"/"it's").
