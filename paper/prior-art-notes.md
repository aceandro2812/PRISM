# Scoped prior-art review

Current evidence supports a bounded comparison on next-action retry and
correction tasks. Avoid a novelty claim about automated harness improvement
or about comparing stronger and weaker editors generally.

- Retry, Repeat or Quit provides the closest task and feedback precedent.
  Its controlled feedback variants and valid-vs-invalid retries motivate
  the balanced classes. PRISM changes who edits a learned suffix under a
  shared acceptance and stopping rule. [Methodology](https://arxiv.org/html/2612.08648#S3)
- Better Harnesses, Smaller Models reports that swapping its meta-agent from
  Gemini Pro to Flash increased exploration opportunities while worsening
  final harnesses in the authors' experience. This is a substantive editor
  strength collision. PRISM could extend that question with a same-target
  editor, a suffix-only intervention, explicit equal wall time and measured
  calibration usage. [Search loop and §VI](https://arxiv.org/html/2607.08938)
- Self-Harness already uses the same frozen model as proposer and actor and
  screens harness changes through separate proposal validation data. Self
  in PRISM is a bounded instance of that general idea. The larger-editor
  contrast and retry/correction preservation gate are the dimensions to
  document. [§§3.3–3.4](https://arxiv.org/html/2606.09498)
- OPRO already combines different optimizer and scorer models. GEPA uses a
  reflection model and reports reflection call counts. Promptbreeder evolves
  both task and mutation prompts. TextGrad uses natural-language feedback
  within optimizer calls. [OPRO §§4–5](https://arxiv.org/html/2309.03409)
  · [GEPA method and Appendix N](https://arxiv.org/html/2507.19457)
  · [Promptbreeder method](https://arxiv.org/html/2309.16797)
  · [TextGrad Appendix A.4](https://arxiv.org/html/2406.07496)

This scoped review examined the sections recorded in prior_art.csv. A full
citation, appendix, code and version audit remains pending before public
claims. HarnessFit is documented as a repository specification.
