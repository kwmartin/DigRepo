# Precompile workload for the ArchStruct sysimage (passed to create_sysimage's
# precompile_execution_file by archsim/build_sysimage.jl): exercises the whole fast pipeline on
# three stable netlists so the baked image carries compiled code for compile_fast / _compile /
# step_into! / evaluate_all! / settle_half! / fill_limbs! / the segment executors / fire_model!
# and fire_seq_*, instead of inferring them per process (~1.9 s of the 2.1 s start-up measured
# 2026-12-10 when they were not baked). Chosen coverage:
#   ldi_rsntr4   kind1 rg/dx/der registers (mid-clock D_* group), kind3 dvdr4 child, sub-cells
#   cmplx_fltr3  384-bit table buses across sub-cell boundaries (CT transfers, CopySeg copies),
#                mux selector windows, three-level hierarchy
#   km_cs_mult4  the gate-level (use_models=false) classification corner, model-only cells
# Both step_period! modes run once each. Machine-local paths, like the image itself.
# Run standalone from anywhere: julia --startup-file=no --project=<env with ArchStruct> warmup.jl

using ArchStruct

# SimLib's netlists: in a DigRepo copy the ones beside this package
const SIMLIB = let beside = joinpath(dirname(dirname(@__DIR__)), "simlib", "dsp", "")
    isdir(beside) ? beside : "/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/"
end
const WARM = (("cmplx/ldi_rsntr4.yml", true, false),
              ("cmplx/cmplx_fltr3.yml", true, false),
              ("km_signed/km_cs_mult4.yml", false, true))

for (rel, um, steps_mode) in WARM
    s = ArchStruct.Struct(SIMLIB * rel; use_models = um)
    c = ArchStruct.compile_fast(s)
    cx = ArchStruct.fast_context(c)
    for p in 1:3
        # zero inputs are enough to reach every hot method; the first period also powers up
        ArchStruct.step_period!(cx; steps_mode = steps_mode && p == 2)
    end
end
println("warmup done")