# Build the PackageCompiler sysimage for the fast ArchStruct simulator (handoff plan section 5,
# file 6): bakes the hot loop into machine code so `julia --project=archsim archsim/run.jl`
# starts in well under a second instead of paying the ~9 s per-process JIT (measured without the
# image, 2026-12-10; bare julia itself starts in ~0.13 s).
#
# Run from anywhere:
#   julia --startup-file=no -t 2 archsim/build_sysimage.jl [OUTPUT_SO]
# OUTPUT_SO defaults to archsim/archstruct_sysimage.so. First run installs PackageCompiler
# (network + General registry); the build takes several minutes. The image is a machine-local
# binary artifact (git-ignored); lib/julia_struct.py picks it up automatically when present.
#
# Slim-image recipe: two environments - a tools env holding only PackageCompiler, and a bake
# env holding only ArchStruct (developed) plus its own deps (JSON, YAML). create_sysimage is
# pointed at the bake env with `project=`, so the baked closure excludes PackageCompiler and
# its dependencies (the first build, made from one env holding both, came out at 310 MiB and a
# 2.1 s start-up; bare julia starts in ~0.13 s, so the image dominated).
using Pkg

const ROOT = dirname(@__DIR__)                   # the TwosCmpltLib root (@__DIR__ = archsim/)
const PROJ = joinpath(ROOT, "archsim")
const SYSSO = length(ARGS) >= 1 ? ARGS[1] : joinpath(PROJ, "archstruct_sysimage.so")

tools_env = mktempdir(prefix="pc_tools_")
bake_env = mktempdir(prefix="pc_bake_")
Pkg.activate(tools_env)
Pkg.add("PackageCompiler")
using PackageCompiler

Pkg.activate(bake_env)
Pkg.develop(PackageSpec(path=PROJ))
using ArchStruct

# The hot methods are baked through archsim/warmup.jl, handed to create_sysimage as the
# precompile-execution workload: running them here in the build process alone (an earlier
# iteration did) leaves them to be inferred per process - measured 2026-12-10, a 1-period
# request still cost ~1.9 s of first-call inference on top of the 0.16 s start-up.
PackageCompiler.create_sysimage([:ArchStruct];
                                sysimage_path = SYSSO,
                                project = bake_env,
                                precompile_execution_file = joinpath(PROJ, "warmup.jl"))

println("sysimage written: ", SYSSO, " (", round(filesize(SYSSO) / 2^20; digits=1), " MiB)")