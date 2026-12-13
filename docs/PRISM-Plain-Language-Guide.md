# PRISM in plain language

## What are we testing?

Can a small model write a better troubleshooting guide from examples of its own mistakes? Does a bigger model write a better guide, and is any improvement worth the extra compute?

A **harness** is the setup around a model. It controls what instructions the model sees, which tools it can use, how tool results and errors are shown, and what happens next. Skills, MCP connections, filters, validators and retry loops can all be part of a harness. Some parts are ordinary code and some can call AI models. The development tools we use to build PRISM are separate from the harness in the experiment.

PRISM edits one short instruction in that setup. Imagine a timetable tool that accepts PNQ for Pune. If a valid PNQ call fails because the service is busy, retry the same request. If a call fails because it passed Pune instead of PNQ, repair the argument. The goal is a troubleshooting rule that handles both types of failure.

In **Self**, a fresh session of the small model writes the rule. In **Guided**, a bigger model writes it offline. The same frozen small model carries out every evaluated action. Base and Fixed show how it performs with the original instruction and with a hand-written rule. A direct comparison of the small and large models as task performers would require an additional benchmark.

## What might we find?

Self might reach similar reliability for less compute. Guided might improve reliability enough to justify loading a larger model. The hand-written rule might be as effective as either learned rule for this narrow task. Either approach might also reach the time limit before we can tell. These are possible outcomes. The mock runs verify the software, and the real runs determine which outcome we observe.

## What goes into the paper?

The paper compares who writes the troubleshooting rule while the model doing the task, the examples, the evaluator and the selection process are held constant. Each proposed rule has to improve performance on fresh practice cases without worsening either type of failure. Once both arms finish, their selected rules are locked and tested on the same unseen cases.

The main result is the accuracy difference between Guided and Self, with both controls alongside it. The paper also reports correct retries and corrections, accepted and rejected edits, calls, time, tokens and why each run stopped. The conclusion applies to the tested models and the next action after these synthetic tool failures.

## What software could we release?

The software deliverable is one small harness calibration toolkit with two interchangeable ways to choose an editor. It gathers examples of failures, asks the selected editor to propose a rule, checks that rule on fresh cases, and saves the best version that passed. The calibrated small model then uses the saved rule on its own. The larger model is only needed while calibrating in Guided mode.

Both ideas therefore exist in the same toolkit. Self is a narrow self-improving harness that can revise one instruction. Guided is teacher-assisted harness editing that changes the small model's instructions while keeping its weights frozen. If Self gives similar results at lower cost, it is a natural default for the tested setup. If Guided gives a worthwhile gain, it can be an occasional calibration option. If Fixed wins, the simplest useful output may be the hand-written rule, a reproducible benchmark and evidence about when automated editing adds little.

A broader system that can revise tools, filters or workflow code is a separate follow-on project. This experiment tests the mechanism on a single editable instruction first.
