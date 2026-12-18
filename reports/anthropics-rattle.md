# anthropics/rattle, audited

Commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` (17 Dec 2026). Command: `rattle-assure rattle/ --no-info` for the full picture; the section at the end repeats it with `--skip-tests`.

Context matters here: most `proved = False` targets are upstream's own test programs, and the RA2xx hits sit in test cases written to exercise those footguns. See the summary in the [README](../README.md#rattles-own-repository-audited).

---


**Verdict:** `partially-proved`. Some targets check proofs and some don't. Guarantees cover only the proved ones.

| Files | Clauses | Rattle targets | Foreign imports | High | Medium | Low | Info |
|---|---|---|---|---|---|---|---|
| 7587 | 74047 | 2277 | 308 | 627 | 224 | 300 | 0 |

## RA101 `proved-false` (high, 523)

A target sets `proved = False`: building it checks no proofs, and even safe code can corrupt memory.

- `compiler/antt/tests/BUILD.bazel:28` `antt_tests_run` (rattle_test) sets proved = False
- `compiler/backend/abi/ffi/hosted/tests/BUILD.bazel:28` `hosted_tests_run` (rattle_test) sets proved = False
- `compiler/backend/abi/layout/tests/BUILD.bazel:31` `layout_tests_run` (rattle_test) sets proved = False
- `compiler/backend/abi/tables/tests/deep/BUILD.bazel:6` `deep` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/deep_part/BUILD.bazel:6` `deep_part` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/errors/BUILD.bazel:31` `tables_errors_run` (rattle_test) sets proved = False
- `compiler/backend/abi/tables/tests/generic/BUILD.bazel:6` `generic` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/nested_openings/BUILD.bazel:6` `nested_openings` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/races/BUILD.bazel:6` `races` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/too_deep/BUILD.bazel:6` `too_deep` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/too_nested/BUILD.bazel:6` `too_nested` (program_test) sets proved = False
- `compiler/backend/abi/tables/tests/wide_fields/BUILD.bazel:7` `wide_fields` (program_test) sets proved = False
- `compiler/backend/build/lanes/tests/BUILD.bazel:30` `lanes_tests_run` (rattle_test) sets proved = False
- `compiler/backend/build/objects/tests/clash/BUILD.bazel:7` `fuel_clash` (printing_test) sets proved = False
- `compiler/backend/build/objects/tests/hooks/BUILD.bazel:7` `object_hooks` (printing_test) sets proved = False
- `compiler/backend/build/objects/tests/retries/BUILD.bazel:7` `object_retries` (printing_test) sets proved = False
- `compiler/backend/build/objects/tests/threads/BUILD.bazel:7` `fuel_threads` (printing_test) sets proved = False
- `compiler/backend/build/objects/tests/unreached/BUILD.bazel:7` `object_unreached` (printing_test) sets proved = False
- `compiler/backend/build/specializing/tests/BUILD.bazel:7` `specializing_tests` (printing_test) sets proved = False
- `compiler/backend/build/tests/BUILD.bazel:7` `backend_tests` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/beside/BUILD.bazel:8` `optimized_beside` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/copies/BUILD.bazel:8` `optimized_copies` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/corpus/BUILD.bazel:7` `program_corpus` (rattle_library) sets proved = False
- `compiler/backend/build/tests/executables/fixed/BUILD.bazel:8` `fixed_runs` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/floor/BUILD.bazel:7` `optimized_floor` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/larger/BUILD.bazel:8` `larger_runs` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/library/BUILD.bazel:8` `library_runs` (rattle_binary) sets proved = False
- `compiler/backend/build/tests/executables/lower/BUILD.bazel:7` `optimized_lower` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/reached/BUILD.bazel:8` `reached_runs` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/retries/BUILD.bazel:7` `backend_retries` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/runs/BUILD.bazel:8` `optimized_runs` (printing_test) sets proved = False
- `compiler/backend/build/tests/executables/sizes/BUILD.bazel:7` `optimized_sizes` (printing_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/byte_lanes/BUILD.bazel:7` `byte_lane_runs` (printing_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/code/BUILD.bazel:32` `x64_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/eights/BUILD.bazel:31` `x64_eights_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/fuzz/BUILD.bazel:6` `x64_fuzz` (rattle_binary) sets proved = False
- `compiler/backend/codegen/baseline/tests/gaps/BUILD.bazel:31` `x64_gap_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/placed/BUILD.bazel:31` `x64_placed_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/pools/BUILD.bazel:31` `x64_pool_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/programs/BUILD.bazel:7` `test_programs` (rattle_library) sets proved = False
- `compiler/backend/codegen/baseline/tests/repeats/BUILD.bazel:32` `x64_repeat_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/switches/BUILD.bazel:31` `x64_switch_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/tags/BUILD.bazel:33` `x64_tag_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/baseline/tests/vectors/BUILD.bazel:7` `vector_runs` (printing_test) sets proved = False
- `compiler/backend/codegen/optimizing/emit/tests/BUILD.bazel:7` `o3_emit_tests` (printing_test) sets proved = False
- `compiler/backend/codegen/optimizing/emit/tests/stack/BUILD.bazel:7` `o3_emit_stack_tests` (printing_test) sets proved = False
- `compiler/backend/codegen/optimizing/ir/equation_func/tests/BUILD.bazel:7` `equation_func_tests` (printing_test) sets proved = False
- `compiler/backend/codegen/optimizing/lowering/tests/BUILD.bazel:34` `to_mid_tests_run` (rattle_test) sets proved = False
- `compiler/backend/codegen/optimizing/passes/alloc/tests/BUILD.bazel:7` `alloc_tests` (printing_test) sets proved = False
- `compiler/backend/codegen/optimizing/passes/columns/tests/BUILD.bazel:7` `columns_tests` (printing_test) sets proved = False
- … and 473 more

Why: [rattle/docs/THREAT_MODEL.md#what-a-verified-build-guarantees](rattle/docs/THREAT_MODEL.md#what-a-verified-build-guarantees) · Rule docs: [RA101](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA101.md)

## RA106 `library-postulate` (high, 5)

The crate assumes a postulate from an AnTT library; a false one proves any contract.

- `tests/prover/axioms/BUILD.bazel:7` `logic` assumes `Postulates.digit`
- `tests/prover/axioms/classical/BUILD.bazel:6` `classical` assumes `Postulates.digit`
- `tests/prover/axioms/digits/BUILD.bazel:12` `digits` assumes `Postulates.digit`
- `tests/prover/axioms/digits/BUILD.bazel:19` `digits_test` assumes `Postulates.digit`
- `tests/prover/axioms/postulates/BUILD.bazel:6` `postulates` assumes `Postulates.digit`

Why: [rattle/docs/THREAT_MODEL_DETAILS.md#with-axioms-in-proofs](rattle/docs/THREAT_MODEL_DETAILS.md#with-axioms-in-proofs) · Rule docs: [RA106](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA106.md)

## RA107 `foreign-axiom` (high, 10)

A foreign function's contract is taken as an axiom; one false axiom voids every guarantee, memory safety included.

- `compiler/cli/rattle/BUILD.bazel:8` `rattle` assumes `antt`
- `compiler/proving/quote/tests/BUILD.bazel:24` `names.proved` assumes `antt`
- `compiler/proving/statements/tests/check/BUILD.bazel:38` `check.proved` assumes `antt`
- `tests/ffi/forged/BUILD.bazel:6` `forged` assumes `forged`
- `tests/ffi/rust/handles/BUILD.bazel:13` `handles` assumes `handles`
- `tests/ffi/verdict/BUILD.bazel:12` `verdict` assumes `verdict`
- `tests/programs/assuming/BUILD.bazel:9` `name` assumes `assuming::swap_bytes`
- `tests/programs/assuming/BUILD.bazel:9` `name` assumes `assuming::text::*`
- `tests/programs/assuming/BUILD.bazel:9` `name` assumes `numbers`
- `tests/rules/BUILD.bazel:39` `_foreign` assumes `proved_foreign`

Why: [rattle/docs/THREAT_MODEL.md#with-foreign-code](rattle/docs/THREAT_MODEL.md#with-foreign-code) · Rule docs: [RA107](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA107.md)

## RA110 `import-without-contract` (high, 84)

A `safe` import with no clause is assumed safe at any arguments, to return valid values and never exit.

- `compiler/proving/statements/tests/cases/refused.rt:380` `safe fn getpid` imported from C with no clause
- `tests/alignment/foreign.rt:9` `safe fn call_on_new_thread` imported from C with no clause
- `tests/errors/foreign/blocks.rt:38` `safe fn marked` imported from Rust with no clause
- `tests/errors/foreign/signatures.rt:15` `safe fn main` imported from C with no clause
- `tests/ffi/callbacks/src/main.rt:11` `safe fn call_here` imported from C with no clause
- `tests/ffi/callbacks/src/main.rt:13` `safe fn call_twice_on_new_thread` imported from C with no clause
- `tests/ffi/callbacks/src/main.rt:15` `safe fn call_as_this_thread_ends` imported from C with no clause
- `tests/ffi/callbacks/src/main.rt:17` `safe fn call_on_two_coroutines` imported from C with no clause
- `tests/ffi/callbacks/src/main.rt:19` `safe fn suspend` imported from C with no clause
- `tests/ffi/callbacks/src/main.rt:21` `safe fn add_to_dropped` imported from C with no clause
- `tests/ffi/called/src/main.rt:34` `safe fn call_each` imported from C with no clause
- `tests/ffi/endless/src/main.rt:7` `safe fn descend_in_c` imported from C with no clause
- `tests/ffi/environment/src/main.rt:9` `safe fn adds` imported from C with no clause
- `tests/ffi/forged/src/main.rt:15` `safe fn htons` imported from C with no clause
- `tests/ffi/large/src/main.rt:17` `safe fn last_byte` imported from C with no clause
- `tests/ffi/large_values/src/main.rt:17` `safe fn ends` imported from C with no clause
- `tests/ffi/large_values/src/main.rt:18` `safe fn with_ends` imported from C with no clause
- `tests/ffi/late_return/src/main.rt:11` `safe fn start_here` imported from C with no clause
- `tests/ffi/late_return/src/main.rt:13` `safe fn start_on_new_thread` imported from C with no clause
- `tests/ffi/late_return/src/main.rt:15` `safe fn suspend` imported from C with no clause
- `tests/ffi/late_return/src/main.rt:17` `safe fn wait_for_result` imported from C with no clause
- `tests/ffi/late_return/src/main.rt:19` `safe fn add_to_dropped` imported from C with no clause
- `tests/ffi/libc/src/main.rt:23` `safe fn abs` imported from C with no clause
- `tests/ffi/libc/src/main.rt:24` `safe fn ldexp` imported from C with no clause
- `tests/ffi/libc/src/main.rt:25` `safe fn ldexpf` imported from C with no clause
- `tests/ffi/libc/src/main.rt:28` `safe fn swap_bytes` imported from C with no clause
- `tests/ffi/libc/src/main.rt:36` `safe fn pthread_self` imported from C with no clause
- `tests/ffi/libc/src/main.rt:39` `safe fn exit` imported from C with no clause
- `tests/ffi/libc/src/main.rt:44` `safe fn abs` imported from C with no clause
- `tests/ffi/library/src/lib.rt:16` `safe fn name_length_by_import` imported from C with no clause
- `tests/ffi/main_ends/src/main.rt:7` `safe fn end_this_thread` imported from C with no clause
- `tests/ffi/probes/src/lib.rt:7` `safe fn count_on_this_thread` imported from C with no clause
- `tests/ffi/probes/src/lib.rt:9` `safe fn stack_misalignment` imported from C with no clause
- `tests/ffi/probes/src/lib.rt:11` `safe fn greet` imported from C with no clause
- `tests/ffi/probes/src/lib.rt:13` `safe fn use_stack` imported from C with no clause
- `tests/ffi/signals/src/main.rt:9` `safe fn start_timer` imported from C with no clause
- `tests/ffi/signals/src/main.rt:10` `safe fn tick_count` imported from C with no clause
- `tests/ffi/transparent/src/main.rt:27` `safe fn filled` imported from C with no clause
- `tests/ffi/two_words/src/main.rt:16` `safe fn call_on_two_coroutines` imported from C with no clause
- `tests/ffi/two_words/src/main.rt:18` `safe fn suspend` imported from C with no clause
- `tests/ffi/values/src/main.rt:34` `safe fn add_points` imported from C with no clause
- `tests/ffi/values/src/main.rt:35` `safe fn scale` imported from C with no clause
- `tests/ffi/values/src/main.rt:36` `safe fn after_five` imported from C with no clause
- `tests/ffi/values/src/main.rt:37` `safe fn reversed` imported from C with no clause
- `tests/ffi/values/src/main.rt:38` `safe fn ninth` imported from C with no clause
- `tests/ffi/values/src/main.rt:39` `safe fn negated` imported from C with no clause
- `tests/ffi/values/src/main.rt:40` `safe fn widened` imported from C with no clause
- `tests/ffi/values/src/main.rt:41` `safe fn total` imported from C with no clause
- `tests/ffi/values/src/main.rt:42` `safe fn find` imported from C with no clause
- `tests/ffi/verdict/src/main.rt:21` `safe fn reversed` imported from C with no clause
- … and 34 more

Why: [rattle/docs/THREAT_MODEL_DETAILS.md#with-foreign-code](rattle/docs/THREAT_MODEL_DETAILS.md#with-foreign-code) · Rule docs: [RA110](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA110.md)

## RA111 `raw-pointer-import-unstarred` (high, 5)

An import that takes a raw pointer and has no starred clause is assumed to touch nothing behind it.

- `tests/errors/foreign/blocks.rt:23` `generic` takes raw pointer(s) value with no `requires*`/`ensures*`
- `tests/errors/foreign/signatures.rt:23` `raw` takes raw pointer(s) pointer with no `requires*`/`ensures*`
- `tests/ffi/libc/src/main.rt:30` `strlen` takes raw pointer(s) text with no `requires*`/`ensures*`
- `tests/ffi/libc/src/main.rt:34` `free` takes raw pointer(s) block with no `requires*`/`ensures*`
- `tests/ffi/values/src/main.rt:45` `format_float` takes raw pointer(s) format with no `requires*`/`ensures*`

Why: [rattle/docs/THREAT_MODEL_DETAILS.md#with-foreign-code](rattle/docs/THREAT_MODEL_DETAILS.md#with-foreign-code) · Rule docs: [RA111](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA111.md)

## RA102 `unproved-modules` (medium, 4)

Modules listed in `unproved` are left out of the crate's theorem.

- `compiler/proving/proof-terms/tests/examples/recursion/returned/BUILD.bazel:6` `returned` leaves out: futures
- `library/alloc/BUILD.bazel:6` `alloc` leaves out: alloc-unproved, object-unproved, vec-unproved
- `library/core/BUILD.bazel:6` `core` leaves out: any-outline-unproved, mem-unproved, object-unproved, slice-disjoint-unproved
- `library/std/BUILD.bazel:6` `std` leaves out: error-unproved, object-unproved, rc-object-counts-unproved, string-unproved, sync-arc-object-counts-unproved

Why: [rattle/bazel/proofs.bzl](rattle/bazel/proofs.bzl) · Rule docs: [RA102](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA102.md)

## RA105 `classical-axiom` (medium, 6)

The crate opts into a classical axiom; AnTT's consistency with it is expected but unproved.

- `tests/prover/axioms/BUILD.bazel:7` `logic` assumes `Prim.Axiom.ac`
- `tests/prover/axioms/BUILD.bazel:7` `logic` assumes `Prim.Axiom.lem`
- `tests/prover/axioms/classical/BUILD.bazel:6` `classical` assumes `Prim.Axiom.ac`
- `tests/prover/axioms/classical/BUILD.bazel:6` `classical` assumes `Prim.Axiom.lem`
- `tests/prover/axioms/digits/BUILD.bazel:12` `digits` assumes `Prim.Axiom.lem`
- `tests/prover/axioms/digits/BUILD.bazel:19` `digits_test` assumes `Prim.Axiom.lem`

Why: [rattle/docs/THREAT_MODEL_DETAILS.md#with-axioms-in-proofs](rattle/docs/THREAT_MODEL_DETAILS.md#with-axioms-in-proofs) · Rule docs: [RA105](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA105.md)

## RA112 `import` (medium, 179)

A foreign import; its contract is an axiom that no proof checks.

- `compiler/antt/src/facade.rt:15` `new_path` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:20` `push_name` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:27` `universe` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:32` `universe_above_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:37` `universe_at` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:42` `number_of_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:47` `global_at` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:52` `universe_of_body` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:57` `own_universe` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:62` `universe_above_both_levels` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:67` `snippet` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:74` `level_number` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:79` `blank_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:84` `raise_to_logic` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:89` `raise_to_further` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:96` `new_levels` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:101` `push_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:108` `signature_above` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:113` `push_parameter` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:118` `make_optional` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:123` `leave_out_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:128` `allow_empty` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:133` `leave_out_instance` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:140` `packer_of` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:145` `push_word` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:150` `push_node` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:155` `finish` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:160` `global` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:165` `innermost` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:170` `local` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:175` `number` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:180` `variable` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:185` `apply` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:190` `lambda` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:195` `pi` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:200` `record_type` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:205` `let_instance` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:210` `let_in` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:215` `telescope` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:220` `record_value` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:225` `project_field` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:230` `or_else` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:235` `pair` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:240` `instance_pi` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:245` `opened_field` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:250` `tactic` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:255` `cases` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:260` `declared` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:265` `data_type` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:272` `new_module` imported from Rust; its contract is an axiom
- … and 129 more

Why: [rattle/compiler/backend/abi/ffi/README.md#writing-an-axiom](rattle/compiler/backend/abi/ffi/README.md#writing-an-axiom) · Rule docs: [RA112](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA112.md)

## RA113 `rattle-extern-hypothesis` (medium, 33)

An `extern "Rattle"` function's contract is a hypothesis until a later crate's verdict discharges it.

- `compiler/backend/build/objects/tests/hooks/meter/lib.rt:7` `scale` declared in `extern "Rattle"`
- `compiler/backend/build/objects/tests/hooks/meter/lib.rt:9` `offset` declared in `extern "Rattle"`
- `compiler/proving/proof-terms/tests/unsupported/data/below/src/lib.rt:69` `ends` declared in `extern "Rattle"`
- `compiler/proving/proof-terms/tests/unsupported/data/below/src/lib.rt:77` `ends` declared in `extern "Rattle"`
- `compiler/proving/proof-terms/tests/unsupported/data/below/src/lib.rt:86` `ends` declared in `extern "Rattle"`
- `compiler/proving/statements/tests/cases/refused.rt:390` `never` declared in `extern "Rattle"`
- `library/global/src/lib.rt:16` `allocate` declared in `extern "Rattle"`
- `library/global/src/lib.rt:21` `deallocate` declared in `extern "Rattle"`
- `library/global/src/lib.rt:26` `allocate_zeroed` declared in `extern "Rattle"`
- `reference/tests/helpers/declared/lib.rt:8` `add` declared in `extern "Rattle"`
- `reference/tests/helpers/declared/lib.rt:11` `read` declared in `extern "Rattle"`
- `reference/tests/verdicts/externs/defines_own.rt:6` `f` declared in `extern "Rattle"`
- `reference/tests/verdicts/externs/generic.rt:6` `f` declared in `extern "Rattle"`
- `reference/tests/verdicts/externs/safe_block.rt:6` `f` declared in `extern "Rattle"`
- `reference/tests/verdicts/externs/uses_function.rt:6` `f` declared in `extern "Rattle"`
- `tests/errors/linked/blocks.rt:6` `unmarked` declared in `extern "Rattle"`
- `tests/errors/linked/blocks.rt:10` `generic` declared in `extern "Rattle"`
- `tests/errors/linked/marks.rt:6` `misplaced` declared in `extern "Rattle"`
- `tests/errors/linked/marks.rt:9` `argued` declared in `extern "Rattle"`
- `tests/errors/linked/marks.rt:13` `both` declared in `extern "Rattle"`
- `tests/errors/linked/marks.rt:17` `inner` declared in `extern "Rattle"`
- `tests/errors/linked/marks.rt:22` `fine` declared in `extern "Rattle"`
- `tests/errors/linked/targets.rt:5` `own` declared in `extern "Rattle"`
- `tests/language/linked/low/src/lib.rt:6` `next` declared in `extern "Rattle"`
- `tests/language/linked/low/src/lib.rt:10` `read` declared in `extern "Rattle"`
- `tests/language/linked/low/src/lib.rt:13` `keep` declared in `extern "Rattle"`
- `tests/programs/noting/hooks/src/lib.rt:9` `hook` declared in `extern "Rattle"`
- `tests/prover/linked/clauses/declares/src/lib.rt:5` `quiet` declared in `extern "Rattle"`
- `tests/prover/linked/clauses/declares/src/lib.rt:9` `halve` declared in `extern "Rattle"`
- `tests/prover/linked/declares/src/lib.rt:5` `small` declared in `extern "Rattle"`
- `tests/prover/linked/heap/declares/src/lib.rt:5` `open` declared in `extern "Rattle"`
- `tests/prover/linked/heap/declares/src/lib.rt:8` `on_a_thread` declared in `extern "Rattle"`
- `tests/prover/linked/heap/declares/src/lib.rt:19` `wrap` declared in `extern "Rattle"`

Why: [rattle/compiler/backend/abi/ffi/README.md#rattle](rattle/compiler/backend/abi/ffi/README.md#rattle) · Rule docs: [RA113](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA113.md)

## RA203 `new-in-precondition` (medium, 2)

A `.new` in a precondition or invariant can make the contract empty, and this form is one the compiler's check misses.

- `compiler/proving/statements/tests/cases/refused_names.rt:488` `.new` in a precondition, in a form the compiler's check does not catch
- `compiler/proving/statements/tests/cases/refused_names.rt:518` `.new` in a precondition, in a form the compiler's check does not catch

Why: [rattle/docs/THREAT_MODEL_DETAILS.md#contracts-that-mislead](rattle/docs/THREAT_MODEL_DETAILS.md#contracts-that-mislead) · Rule docs: [RA203](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA203.md)

## RA104 `proofs-not-checked-on-build` (low, 300)

`proves_on_build = False`: only a theorem_test or a verdict checks this crate's proofs.

- `compiler/antt/BUILD.bazel:7` `antt` sets proves_on_build = False
- `compiler/antt/accepted/BUILD.bazel:7` `accepted` sets proves_on_build = False
- `compiler/antt/tests/BUILD.bazel:8` `antt_tests` sets proves_on_build = False
- `compiler/backend/abi/ffi/adapters/BUILD.bazel:7` `adapters` sets proves_on_build = False
- `compiler/backend/abi/ffi/foreign/BUILD.bazel:7` `foreign` sets proves_on_build = False
- `compiler/backend/abi/ffi/hosted/BUILD.bazel:7` `hosted` sets proves_on_build = False
- `compiler/backend/abi/ffi/hosted/tests/BUILD.bazel:8` `hosted_tests` sets proves_on_build = False
- `compiler/backend/abi/layout/BUILD.bazel:7` `layout` sets proves_on_build = False
- `compiler/backend/abi/layout/tests/BUILD.bazel:8` `layout_tests` sets proves_on_build = False
- `compiler/backend/abi/tables/BUILD.bazel:7` `tables` sets proves_on_build = False
- `compiler/backend/abi/tables/linking/BUILD.bazel:7` `table_linking` sets proves_on_build = False
- `compiler/backend/abi/tables/recipes/BUILD.bazel:7` `recipes` sets proves_on_build = False
- `compiler/backend/abi/tables/tests/errors/BUILD.bazel:8` `tables_errors` sets proves_on_build = False
- `compiler/backend/bodies/BUILD.bazel:7` `mir_library` sets proves_on_build = False
- `compiler/backend/build/BUILD.bazel:7` `backend` sets proves_on_build = False
- `compiler/backend/build/assembled/BUILD.bazel:7` `assembled` sets proves_on_build = False
- `compiler/backend/build/beside/BUILD.bazel:7` `beside` sets proves_on_build = False
- `compiler/backend/build/lanes/BUILD.bazel:7` `lanes` sets proves_on_build = False
- `compiler/backend/build/lanes/tests/BUILD.bazel:8` `lanes_tests` sets proves_on_build = False
- `compiler/backend/build/objects/BUILD.bazel:7` `objects` sets proves_on_build = False
- `compiler/backend/build/specializing/BUILD.bazel:7` `specializing` sets proves_on_build = False
- `compiler/backend/build/theory/BUILD.bazel:7` `rewrite_theory` sets proves_on_build = False
- `compiler/backend/build/theory/tests/BUILD.bazel:7` `rewrite_tests` sets proves_on_build = False
- `compiler/backend/codegen/BUILD.bazel:7` `codegen` sets proves_on_build = False
- `compiler/backend/codegen/baseline/BUILD.bazel:7` `x64_backend` sets proves_on_build = False
- `compiler/backend/codegen/baseline/refinement/BUILD.bazel:7` `x64_refinement` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/code/BUILD.bazel:8` `x64_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/eights/BUILD.bazel:8` `x64_eights_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/gaps/BUILD.bazel:8` `x64_gap_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/placed/BUILD.bazel:8` `x64_placed_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/pools/BUILD.bazel:8` `x64_pool_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/repeats/BUILD.bazel:8` `x64_repeat_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/switches/BUILD.bazel:8` `x64_switch_tests` sets proves_on_build = False
- `compiler/backend/codegen/baseline/tests/tags/BUILD.bazel:8` `x64_tag_tests` sets proves_on_build = False
- `compiler/backend/codegen/common/assembly/BUILD.bazel:7` `x64_assembly` sets proves_on_build = False
- `compiler/backend/codegen/common/graph/BUILD.bazel:7` `o3_graph` sets proves_on_build = False
- `compiler/backend/codegen/common/interface/BUILD.bazel:7` `o3_interface` sets proves_on_build = False
- `compiler/backend/codegen/common/lanes/BUILD.bazel:7` `o3_lanes` sets proves_on_build = False
- `compiler/backend/codegen/common/linking/BUILD.bazel:7` `x64_linking` sets proves_on_build = False
- `compiler/backend/codegen/common/refinement/BUILD.bazel:7` `o3_refinement` sets proves_on_build = False
- `compiler/backend/codegen/common/refinement/tests/BUILD.bazel:7` `o3_refinement_tests` sets proves_on_build = False
- `compiler/backend/codegen/common/routines/BUILD.bazel:7` `x64_routines` sets proves_on_build = False
- `compiler/backend/codegen/common/rules/BUILD.bazel:7` `o3_rules` sets proves_on_build = False
- `compiler/backend/codegen/common/tracking/BUILD.bazel:7` `o3_tracking` sets proves_on_build = False
- `compiler/backend/codegen/common/witness/BUILD.bazel:7` `o3_witness` sets proves_on_build = False
- `compiler/backend/codegen/common/words/BUILD.bazel:7` `o3_words` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/BUILD.bazel:7` `o3` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/assumed/BUILD.bazel:7` `assumed` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/assumed/tests/BUILD.bazel:7` `assumed_tests` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/emission/bytes/BUILD.bazel:7` `o3_bytes` sets proves_on_build = False
- … and 250 more

Why: [rattle/bazel/rules.bzl](rattle/bazel/rules.bzl) · Rule docs: [RA104](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA104.md)

_Generated by rattle-assure 0.1.0. Static analysis: it reads build files and source, it does not run AnTT._

---

# Without test code (`--skip-tests`)


**Verdict:** `partially-proved`. Some targets check proofs and some don't. Guarantees cover only the proved ones.

| Files | Clauses | Rattle targets | Foreign imports | High | Medium | Low | Info |
|---|---|---|---|---|---|---|---|
| 7587 | 74047 | 2277 | 308 | 9 | 131 | 203 | 0 |

## RA101 `proved-false` (high, 8)

A target sets `proved = False`: building it checks no proofs, and even safe code can corrupt memory.

- `compiler/backend/passes/prune/pass/selected/BUILD.bazel:7` `pruning_selected` (printing_test) sets proved = False
- `compiler/cli/listing/BUILD.bazel:6` `listing` (rattle_binary) sets proved = False
- `compiler/test-harness/BUILD.bazel:11` `test_harness` (rattle_library) sets proved = False
- `tools/format/cli/BUILD.bazel:7` `rattle_format` (rattle_binary) sets proved = False
- `tools/frames/cli/BUILD.bazel:7` `frames` (rattle_binary) sets proved = False
- `tools/frames/hooks/BUILD.bazel:7` `hooks` (rattle_library) sets proved = False
- `tools/frames/records/BUILD.bazel:7` `frame_records` (rattle_library) sets proved = False
- `tools/stack-depth/BUILD.bazel:7` `stack_depth` (rattle_binary) sets proved = False

Why: [rattle/docs/THREAT_MODEL.md#what-a-verified-build-guarantees](rattle/docs/THREAT_MODEL.md#what-a-verified-build-guarantees) · Rule docs: [RA101](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA101.md)

## RA107 `foreign-axiom` (high, 1)

A foreign function's contract is taken as an axiom; one false axiom voids every guarantee, memory safety included.

- `compiler/cli/rattle/BUILD.bazel:8` `rattle` assumes `antt`

Why: [rattle/docs/THREAT_MODEL.md#with-foreign-code](rattle/docs/THREAT_MODEL.md#with-foreign-code) · Rule docs: [RA107](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA107.md)

## RA102 `unproved-modules` (medium, 3)

Modules listed in `unproved` are left out of the crate's theorem.

- `library/alloc/BUILD.bazel:6` `alloc` leaves out: alloc-unproved, object-unproved, vec-unproved
- `library/core/BUILD.bazel:6` `core` leaves out: any-outline-unproved, mem-unproved, object-unproved, slice-disjoint-unproved
- `library/std/BUILD.bazel:6` `std` leaves out: error-unproved, object-unproved, rc-object-counts-unproved, string-unproved, sync-arc-object-counts-unproved

Why: [rattle/bazel/proofs.bzl](rattle/bazel/proofs.bzl) · Rule docs: [RA102](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA102.md)

## RA112 `import` (medium, 125)

A foreign import; its contract is an axiom that no proof checks.

- `compiler/antt/src/facade.rt:15` `new_path` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:20` `push_name` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:27` `universe` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:32` `universe_above_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:37` `universe_at` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:42` `number_of_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:47` `global_at` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:52` `universe_of_body` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:57` `own_universe` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:62` `universe_above_both_levels` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:67` `snippet` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:74` `level_number` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:79` `blank_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:84` `raise_to_logic` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:89` `raise_to_further` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:96` `new_levels` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:101` `push_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:108` `signature_above` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:113` `push_parameter` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:118` `make_optional` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:123` `leave_out_level` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:128` `allow_empty` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:133` `leave_out_instance` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:140` `packer_of` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:145` `push_word` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:150` `push_node` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:155` `finish` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:160` `global` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:165` `innermost` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:170` `local` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:175` `number` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:180` `variable` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:185` `apply` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:190` `lambda` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:195` `pi` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:200` `record_type` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:205` `let_instance` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:210` `let_in` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:215` `telescope` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:220` `record_value` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:225` `project_field` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:230` `or_else` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:235` `pair` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:240` `instance_pi` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:245` `opened_field` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:250` `tactic` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:255` `cases` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:260` `declared` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:265` `data_type` imported from Rust; its contract is an axiom
- `compiler/antt/src/facade.rt:272` `new_module` imported from Rust; its contract is an axiom
- … and 75 more

Why: [rattle/compiler/backend/abi/ffi/README.md#writing-an-axiom](rattle/compiler/backend/abi/ffi/README.md#writing-an-axiom) · Rule docs: [RA112](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA112.md)

## RA113 `rattle-extern-hypothesis` (medium, 3)

An `extern "Rattle"` function's contract is a hypothesis until a later crate's verdict discharges it.

- `library/global/src/lib.rt:16` `allocate` declared in `extern "Rattle"`
- `library/global/src/lib.rt:21` `deallocate` declared in `extern "Rattle"`
- `library/global/src/lib.rt:26` `allocate_zeroed` declared in `extern "Rattle"`

Why: [rattle/compiler/backend/abi/ffi/README.md#rattle](rattle/compiler/backend/abi/ffi/README.md#rattle) · Rule docs: [RA113](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA113.md)

## RA104 `proofs-not-checked-on-build` (low, 203)

`proves_on_build = False`: only a theorem_test or a verdict checks this crate's proofs.

- `compiler/antt/BUILD.bazel:7` `antt` sets proves_on_build = False
- `compiler/antt/accepted/BUILD.bazel:7` `accepted` sets proves_on_build = False
- `compiler/backend/abi/ffi/adapters/BUILD.bazel:7` `adapters` sets proves_on_build = False
- `compiler/backend/abi/ffi/foreign/BUILD.bazel:7` `foreign` sets proves_on_build = False
- `compiler/backend/abi/ffi/hosted/BUILD.bazel:7` `hosted` sets proves_on_build = False
- `compiler/backend/abi/layout/BUILD.bazel:7` `layout` sets proves_on_build = False
- `compiler/backend/abi/tables/BUILD.bazel:7` `tables` sets proves_on_build = False
- `compiler/backend/abi/tables/linking/BUILD.bazel:7` `table_linking` sets proves_on_build = False
- `compiler/backend/abi/tables/recipes/BUILD.bazel:7` `recipes` sets proves_on_build = False
- `compiler/backend/bodies/BUILD.bazel:7` `mir_library` sets proves_on_build = False
- `compiler/backend/build/BUILD.bazel:7` `backend` sets proves_on_build = False
- `compiler/backend/build/assembled/BUILD.bazel:7` `assembled` sets proves_on_build = False
- `compiler/backend/build/beside/BUILD.bazel:7` `beside` sets proves_on_build = False
- `compiler/backend/build/lanes/BUILD.bazel:7` `lanes` sets proves_on_build = False
- `compiler/backend/build/objects/BUILD.bazel:7` `objects` sets proves_on_build = False
- `compiler/backend/build/specializing/BUILD.bazel:7` `specializing` sets proves_on_build = False
- `compiler/backend/build/theory/BUILD.bazel:7` `rewrite_theory` sets proves_on_build = False
- `compiler/backend/codegen/BUILD.bazel:7` `codegen` sets proves_on_build = False
- `compiler/backend/codegen/baseline/BUILD.bazel:7` `x64_backend` sets proves_on_build = False
- `compiler/backend/codegen/baseline/refinement/BUILD.bazel:7` `x64_refinement` sets proves_on_build = False
- `compiler/backend/codegen/common/assembly/BUILD.bazel:7` `x64_assembly` sets proves_on_build = False
- `compiler/backend/codegen/common/graph/BUILD.bazel:7` `o3_graph` sets proves_on_build = False
- `compiler/backend/codegen/common/interface/BUILD.bazel:7` `o3_interface` sets proves_on_build = False
- `compiler/backend/codegen/common/lanes/BUILD.bazel:7` `o3_lanes` sets proves_on_build = False
- `compiler/backend/codegen/common/linking/BUILD.bazel:7` `x64_linking` sets proves_on_build = False
- `compiler/backend/codegen/common/refinement/BUILD.bazel:7` `o3_refinement` sets proves_on_build = False
- `compiler/backend/codegen/common/routines/BUILD.bazel:7` `x64_routines` sets proves_on_build = False
- `compiler/backend/codegen/common/rules/BUILD.bazel:7` `o3_rules` sets proves_on_build = False
- `compiler/backend/codegen/common/tracking/BUILD.bazel:7` `o3_tracking` sets proves_on_build = False
- `compiler/backend/codegen/common/witness/BUILD.bazel:7` `o3_witness` sets proves_on_build = False
- `compiler/backend/codegen/common/words/BUILD.bazel:7` `o3_words` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/BUILD.bazel:7` `o3` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/assumed/BUILD.bazel:7` `assumed` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/emission/bytes/BUILD.bazel:7` `o3_bytes` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/emission/given/BUILD.bazel:7` `o3_given` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/emission/theory/BUILD.bazel:7` `o3_emission` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/emit/BUILD.bazel:7` `o3_emit` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/homes/BUILD.bazel:7` `o3_homes` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/equation/BUILD.bazel:7` `equation` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/equation_func/BUILD.bazel:7` `equation_func` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/ids/BUILD.bazel:7` `ids` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/ids_func/BUILD.bazel:7` `ids_func` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/image/BUILD.bazel:7` `image` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/low/BUILD.bazel:7` `wide_low` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/low_func/BUILD.bazel:7` `low_func` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/low_pairs/BUILD.bazel:7` `low_pairs` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/mid/BUILD.bazel:7` `mid` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/mid_flow/BUILD.bazel:7` `mid_flow` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/mid_func/BUILD.bazel:7` `mid_func` sets proves_on_build = False
- `compiler/backend/codegen/optimizing/ir/mid_pairs/BUILD.bazel:7` `mid_pairs` sets proves_on_build = False
- … and 153 more

Why: [rattle/bazel/rules.bzl](rattle/bazel/rules.bzl) · Rule docs: [RA104](https://github.com/EuanSmith2/rattle-assure/blob/main/docs/rules/RA104.md)

_Generated by rattle-assure 0.1.0. Static analysis: it reads build files and source, it does not run AnTT._
