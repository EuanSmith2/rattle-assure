---
name: rattle-setup
description: Set up Anthropic's Rattle language (github.com/anthropics/rattle) on this machine so an agent can write and prove Rattle code, with proof-cheating checks switched on. Use when asked to install, set up, build or try Rattle or AnTT.
license: Apache-2.0
---

# Setting up Rattle

Every step comes from Anthropic's own README. Don't skip the machine check: the build takes hours, and it fails late on the wrong hardware.

1. **Check the machine.** Rattle needs x86-64 Linux with AVX2, 32 GB of memory for the first build (16 GB afterwards) and about 10 GB of disk. Check with `uname -m`, `grep -c avx2 /proc/cpuinfo` and `free -g`. On macOS (any chip) or ARM Linux, stop and tell the user their options: an x86-64 Linux cloud VM or Codespace with 32 GB, an x86-64 Linux PC, or WSL2 on an Intel/AMD Windows PC. Don't try x86 emulation on Apple Silicon: the build already takes hours on real hardware.
2. **Reuse before rebuilding.** If a Rattle checkout already has `rattle/build/rattle`, skip to step 5.
3. **Install the tools:** gcc, [rustup](https://rustup.rs), [Bazelisk](https://bazel.build/install/bazelisk) installed as `bazel`, Bash 4.4+, GNU coreutils 8.31+.
4. **Build.** Clone into the Linux filesystem (not a Windows drive; AnTT can't check files with CRLF endings):
   ```sh
   git clone https://github.com/anthropics/rattle.git
   cd rattle/rattle
   (cd ../antt && rustup target add x86_64-unknown-linux-musl)
   nohup ./bootstrap.sh > bootstrap.log 2>&1 &
   ```
   It takes four to six hours on 12 cores and can print nothing for an hour. Don't kill it. Poll `bootstrap.log` and tell the user it's running. The compiler ends up at `rattle/build/rattle`.
5. **Load Anthropic's skills.** Copy the checkout's `skills/rattle` and `skills/antt` into your skills folder and read them before writing any Rattle or AnTT.
6. **Prove the setup works:** `echo hello | bazel run //tests/programs/cat` from `rattle/`.
7. **Switch on the cheat check.** Before editing proofs, record `git rev-parse HEAD`. After every round of edits, run the `rattle_diff` MCP tool (or `rattle-assure . --base <that commit>`). It must report nothing unless the user asked for a contract change. Never get a proof through by removing an `ensures`, adding a `requires`, or adding `proved = False`, `unproved` or `axioms`. If a goal won't close, say which one and why.
8. **Before saying anything is verified,** run `rattle_audit` (or `rattle-assure . --skip-tests --no-info`) and report the verdict line and every high finding.
