# 0.19.0 (Unreleased)

## Refactor

### 1. **\[BREAKING!\]** Extract the host from RorolalaVCS

`Plinth`, `Plinth.Contract` and `PlinthHost` leave `modules/plinth-host` and sit at the repository
root, with the four `Utilities` projects, the suite and its fixture plugins. What is not the host,
which is the product, its plugins, its launcher and the command line, stays in `rorolala-vcs`.
