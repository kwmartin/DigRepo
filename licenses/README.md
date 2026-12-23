# licenses/: copyright notices and licence requirements

This folder holds everything about who owns what in DigRepo and under which terms it may be distributed.

| File | What it is |
|---|---|
| `requirements.yaml` | the register: every component whose copyright or licence matters, its holder, licence, obligations, gaps, status and actions |
| `plan.md` | the plan for meeting all requirements before DigRepo is published (12 steps) |
| `log.md` | the dated record of the work done and the decisions made |
| `COPYRIGHT` | who holds the copyright of DigRepo's own work, contributions, and product names |
| `THIRD_PARTY.md` | credits for third-party code, programs and packages; written by `tools/third_party.py` from the register |
| `symbol_swap.md`, `swap_labels/` | how a copied symbol is replaced in the schematics, and the tool that does it |

The licence summary is the top-level `LICENSE`, the licence of every file by path is `REUSE.toml`, and the full licence texts are in
`LICENSES/`.

This folder belongs to DigRepo itself: it is not copied from a source repository, so it is edited here. Licence files that belong
next to third-party code inside a copied folder (e.g. `verilogparse/pyverilog/LICENSE`) are added in the source repository and synced.
