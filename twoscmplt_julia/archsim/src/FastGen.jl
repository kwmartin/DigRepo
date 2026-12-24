# ===================== AUTO-GENERATED - DO NOT EDIT =====================
# Produced by archsim/gen_code.jl (codegen-v2) from the compiled plans of the netlists
# listed in archsim/gen_set.txt. Regenerate:
#   julia --startup-file=no --project=archsim archsim/gen_code.jl <YML...>
# then rebuild the sysimage (archsim/build_sysimage.jl) so the image carries these registrations.
# One straight-line evaluator per level, mirroring ArchStruct.interpret_evaluate_all!
# operation-for-operation with every block id, slot, mask, position and width literal; per-index
# loops unrolled. Formulas transcribed from FastModels.jl (itself from lib/arch_netlist.py).
# The correctness reference stays the interpreter; ARCHJL_NOGEN=1 disables resolution.
FPK(hexstr::String)::UInt64 = parse(UInt64, hexstr; base=16)

# ======== /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml ========

# ---- level: cmplx_fltr3.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 84571b7d35a750a3
function cmplx_fltr3_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # moore FLTR -> CMPLX_FLTR_CORE3 (subs[2]), region size 138
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # FLTR[1]
        step_into!(sub, cur, off + 276, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 32, 0, 21, 0, 20)
        copysg_seg!(nv, sub.netval, 34, 0, 22, 0, 20)
        copysg_seg!(nv, sub.netval, 36, 0, 23, 0, 20)
        copysg_seg!(nv, sub.netval, 37, 0, 24, 0, 20)
        copysg_seg!(nv, sub.netval, 38, 0, 25, 0, 20)
        copysg_seg!(nv, sub.netval, 40, 0, 26, 0, 20)
        copysg_seg!(nv, sub.netval, 43, 0, 27, 0, 20)
        copysg_seg!(nv, sub.netval, 45, 0, 28, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell GENR (kind 3) -> KM_COEFF_GEN6 (subs[1]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # GENR[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[2] >>> 0) & 0x1)
        pv[2] = ((nv[18] >>> 0) & 0xfffff)
        pv[3] = ((nv[4] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 12, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 13, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 14, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 15, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 16, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 17, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 20, 0, 1)
    # subcell GENQ (kind 3) -> KM_COEFF_GEN6 (subs[1]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # GENQ[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[2] >>> 0) & 0x1)
        pv[2] = ((nv[11] >>> 0) & 0xfffff)
        pv[3] = ((nv[4] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 139, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 6, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 7, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 8, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 9, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 10, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 19, 0, 1)
end
_gen_reg!(FPK("84571b7d35a750a3"), cmplx_fltr3_yml)
function cmplx_fltr3_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_fltr3_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cmplx_fltr3_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("84571b7d35a750a3"), cmplx_fltr3_yml_settle, cmplx_fltr3_yml_final)

# ---- level: km_coeff_gen6.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint f2af7302ba99c51c
function km_coeff_gen6_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq X1 (SEQ mid 108), n=1, regs at off+2+i
        # X1[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        nv[7] = (nv[7] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # seq RG1 (SEQ mid 108), n=1, regs at off+3+i
        # RG1[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        nv[1] = (nv[1] & 0xffff000000ffffff) | (((ov[1] >>> 0) & 0xffffff) << 24)
    # seq RG0 (SEQ mid 108), n=1, regs at off+4+i
        # RG0[1]
        _stv = cx.fpres[3] ? cx.forced[3] : nxt[off + 4]
        ov[1] = _stv
        nv[22] = (nv[22] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # seq RG2 (SEQ mid 108), n=1, regs at off+5+i
        # RG2[1]
        _stv = cx.fpres[4] ? cx.forced[4] : nxt[off + 5]
        ov[1] = _stv
        scatter_seg!(nv, 1, 48, 24, 0, ov[1])
    # seq RG3 (SEQ mid 108), n=1, regs at off+6+i
        # RG3[1]
        _stv = cx.fpres[5] ? cx.forced[5] : nxt[off + 6]
        ov[1] = _stv
        nv[2] = (nv[2] & 0xffffffff000000ff) | (((ov[1] >>> 0) & 0xffffff) << 8)
    # seq RG5 (SEQ mid 108), n=1, regs at off+7+i
        # RG5[1]
        _stv = cx.fpres[6] ? cx.forced[6] : nxt[off + 7]
        ov[1] = _stv
        scatter_seg!(nv, 2, 56, 24, 0, ov[1])
    # seq RG6 (SEQ mid 108), n=1, regs at off+8+i
        # RG6[1]
        _stv = cx.fpres[7] ? cx.forced[7] : nxt[off + 8]
        ov[1] = _stv
        nv[3] = (nv[3] & 0xffffff000000ffff) | (((ov[1] >>> 0) & 0xffffff) << 16)
    # seq RG7 (SEQ mid 108), n=1, regs at off+9+i
        # RG7[1]
        _stv = cx.fpres[8] ? cx.forced[8] : nxt[off + 9]
        ov[1] = _stv
        nv[3] = (nv[3] & 0xffffffffff) | (((ov[1] >>> 0) & 0xffffff) << 40)
    # seq RG4 (SEQ mid 108), n=1, regs at off+10+i
        # RG4[1]
        _stv = cx.fpres[9] ? cx.forced[9] : nxt[off + 10]
        ov[1] = _stv
        nv[2] = (nv[2] & 0xff000000ffffffff) | (((ov[1] >>> 0) & 0xffffff) << 32)
    # seq RG9 (SEQ mid 108), n=1, regs at off+11+i
        # RG9[1]
        _stv = cx.fpres[10] ? cx.forced[10] : nxt[off + 11]
        ov[1] = _stv
        nv[4] = (nv[4] & 0xffff000000ffffff) | (((ov[1] >>> 0) & 0xffffff) << 24)
    # seq RG10 (SEQ mid 108), n=1, regs at off+12+i
        # RG10[1]
        _stv = cx.fpres[11] ? cx.forced[11] : nxt[off + 12]
        ov[1] = _stv
        scatter_seg!(nv, 4, 48, 24, 0, ov[1])
    # seq RG11 (SEQ mid 108), n=1, regs at off+13+i
        # RG11[1]
        _stv = cx.fpres[12] ? cx.forced[12] : nxt[off + 13]
        ov[1] = _stv
        nv[5] = (nv[5] & 0xffffffff000000ff) | (((ov[1] >>> 0) & 0xffffff) << 8)
    # seq RG8 (SEQ mid 108), n=1, regs at off+14+i
        # RG8[1]
        _stv = cx.fpres[13] ? cx.forced[13] : nxt[off + 14]
        ov[1] = _stv
        nv[4] = (nv[4] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # seq RG13 (SEQ mid 108), n=1, regs at off+15+i
        # RG13[1]
        _stv = cx.fpres[14] ? cx.forced[14] : nxt[off + 15]
        ov[1] = _stv
        scatter_seg!(nv, 5, 56, 24, 0, ov[1])
    # seq RG14 (SEQ mid 108), n=1, regs at off+16+i
        # RG14[1]
        _stv = cx.fpres[15] ? cx.forced[15] : nxt[off + 16]
        ov[1] = _stv
        nv[6] = (nv[6] & 0xffffff000000ffff) | (((ov[1] >>> 0) & 0xffffff) << 16)
    # seq RG15 (SEQ mid 108), n=1, regs at off+17+i
        # RG15[1]
        _stv = cx.fpres[16] ? cx.forced[16] : nxt[off + 17]
        ov[1] = _stv
        nv[6] = (nv[6] & 0xffffffffff) | (((ov[1] >>> 0) & 0xffffff) << 40)
    # seq RG12 (SEQ mid 108), n=1, regs at off+18+i
        # RG12[1]
        _stv = cx.fpres[17] ? cx.forced[17] : nxt[off + 18]
        ov[1] = _stv
        nv[5] = (nv[5] & 0xff000000ffffffff) | (((ov[1] >>> 0) & 0xffffff) << 32)
    # seq D_0 (SEQ mid 106), n=1, regs at off+19+i
        # D_0[1]
        _stv = cx.fpres[18] ? cx.forced[18] : nxt[off + 19]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[19] = (nv[19] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
    # seq D_1 (SEQ mid 106), n=1, regs at off+20+i
        # D_1[1]
        _stv = cx.fpres[19] ? cx.forced[19] : nxt[off + 20]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xfffffffffffffffd) | (((ov[2] >>> 0) & 0x1) << 1)
        nv[19] = (nv[19] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
    # seq D_2 (SEQ mid 106), n=1, regs at off+21+i
        # D_2[1]
        _stv = cx.fpres[20] ? cx.forced[20] : nxt[off + 21]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xfffffffffffffffb) | (((ov[2] >>> 0) & 0x1) << 2)
        nv[19] = (nv[19] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
    # seq D_3 (SEQ mid 106), n=1, regs at off+22+i
        # D_3[1]
        _stv = cx.fpres[21] ? cx.forced[21] : nxt[off + 22]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xfffffffffffffff7) | (((ov[2] >>> 0) & 0x1) << 3)
        nv[19] = (nv[19] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
    # seq D_4 (SEQ mid 106), n=1, regs at off+23+i
        # D_4[1]
        _stv = cx.fpres[22] ? cx.forced[22] : nxt[off + 23]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xffffffffffffffef) | (((ov[2] >>> 0) & 0x1) << 4)
        nv[19] = (nv[19] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
    # seq D_5 (SEQ mid 106), n=1, regs at off+24+i
        # D_5[1]
        _stv = cx.fpres[23] ? cx.forced[23] : nxt[off + 24]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xffffffffffffffdf) | (((ov[2] >>> 0) & 0x1) << 5)
        nv[19] = (nv[19] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
    # seq D_6 (SEQ mid 106), n=1, regs at off+25+i
        # D_6[1]
        _stv = cx.fpres[24] ? cx.forced[24] : nxt[off + 25]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xffffffffffffffbf) | (((ov[2] >>> 0) & 0x1) << 6)
        nv[19] = (nv[19] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
    # seq D_7 (SEQ mid 106), n=1, regs at off+26+i
        # D_7[1]
        _stv = cx.fpres[25] ? cx.forced[25] : nxt[off + 26]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[19] = (nv[19] & 0xffffffffffffff7f) | (((ov[2] >>> 0) & 0x1) << 7)
        nv[19] = (nv[19] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
    # model TILO[23:0] (TI_LO, mid 6), n=24, ng=0
        # TILO[23:0][1]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # TILO[23:0][2]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # TILO[23:0][3]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # TILO[23:0][4]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # TILO[23:0][5]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # TILO[23:0][6]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # TILO[23:0][7]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # TILO[23:0][8]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # TILO[23:0][9]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # TILO[23:0][10]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # TILO[23:0][11]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # TILO[23:0][12]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # TILO[23:0][13]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # TILO[23:0][14]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # TILO[23:0][15]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # TILO[23:0][16]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # TILO[23:0][17]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # TILO[23:0][18]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # TILO[23:0][19]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # TILO[23:0][20]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # TILO[23:0][21]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # TILO[23:0][22]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # TILO[23:0][23]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # TILO[23:0][24]
        ov[1] = zero(UInt64)
        nv[1] = (nv[1] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
    # model TILO_Z (TI_LO, mid 6), n=1, ng=0
        # TILO_Z[1]
        ov[1] = zero(UInt64)
        nv[25] = (nv[25] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_S (BUF4_1X1, mid 4), n=1, ng=1
        # BUF_S[1]
        pv[1] = ((nv[7] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFFR_[4:0] (BUF20_1X1, mid 4), n=5, ng=1
        # BUFFR_[4:0][1]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUFFR_[4:0][2]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUFFR_[4:0][3]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUFFR_[4:0][4]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUFFR_[4:0][5]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFI_[1:0] (BUF20_1X1, mid 4), n=2, ng=1
        # BUFI_[1:0][1]
        pv[1] = ((nv[16] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUFI_[1:0][2]
        pv[1] = ((nv[16] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell X4 (kind 3) -> KM_DVDR4 (subs[1]), region size 10
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # X4[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[17] >>> 0) & 0x1)
        pv[2] = ((nv[10] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        step_into!(sub, cur, off + 127, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 24, 0, 1)
        copysg_seg!(nv, sub.netval, 9, 0, 20, 0, 4)
        copysg_seg!(nv, sub.netval, 10, 0, 21, 0, 4)
    # model CLA1 (CLA24, mid 26), n=1, ng=3
        # CLA1[1]
        pv[1] = ((nv[7] >>> 0) & 0xfffff) | (((nv[8] >>> 0) & 0x1) << 20) | (((nv[8] >>> 0) & 0x1) << 21) | (((nv[8] >>> 0) & 0x1) << 22) | (((nv[8] >>> 0) & 0x1) << 23)
        pv[2] = ((nv[22] >>> 0) & 0xffffff)
        pv[3] = ((nv[25] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[12] = (nv[12] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[15] = (nv[15] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[18] = (nv[18] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[23] = (nv[23] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model S2DIFF (SE2DIFF_1X2, mid 14), n=1, ng=2
        # S2DIFF[1]
        pv[1] = one(UInt64)
        pv[2] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[2]
        _r2 = pv[1]
        ov[1] = ((_r2 != 0) ? _r1 : zero(UInt64))
        ov[2] = ((_r2 != 0) ? (~_r1 & one(UInt64)) : one(UInt64))
        nv[11] = (nv[11] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[14] = (nv[14] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
end
_gen_reg!(FPK("f2af7302ba99c51c"), km_coeff_gen6_yml)
function km_coeff_gen6_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[7]
    _ic2 = cx.comp.insts[9]
    _ic3 = cx.comp.insts[10]
    _ic4 = cx.comp.insts[11]
    _ic5 = cx.comp.insts[12]
    _ic6 = cx.comp.insts[13]
    _ic7 = cx.comp.insts[14]
    _ic8 = cx.comp.insts[15]
    _ic9 = cx.comp.insts[16]
    _ic10 = cx.comp.insts[17]
    _ic11 = cx.comp.insts[18]
    _ic12 = cx.comp.insts[19]
    _ic13 = cx.comp.insts[20]
    _ic14 = cx.comp.insts[21]
    _ic15 = cx.comp.insts[22]
    _ic16 = cx.comp.insts[23]
    _ic17 = cx.comp.insts[24]
    _ic18 = cx.comp.insts[26]
    _ic19 = cx.comp.insts[27]
    _ic20 = cx.comp.insts[28]
    _ic21 = cx.comp.insts[29]
    _ic22 = cx.comp.insts[30]
    _ic23 = cx.comp.insts[31]
    _ic24 = cx.comp.insts[32]
    _ic25 = cx.comp.insts[33]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_coeff_gen6_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[1] || forced[1] != 0)   # X1[1] clear
            forced[1] = zero(UInt64); fpres[1] = true; changed = true
        end
        if !loaded[1] && cprevf[1] == 1 && ((nv[24] >>> 0) & 0x1) == 0   # X1[1] derived clock fell
            pv[1] = dprevf[1]
            pv[2] = dprevf[2]
            pv[3] = dprevf[3]
            nxt[off + 2] = fire_seq_nxt(108, pv, _ic1.nslot, nxt[off + 2], _ic1.wids)
            loaded[1] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[2] || forced[2] != 0)   # RG1[1] clear
            forced[2] = zero(UInt64); fpres[2] = true; changed = true
        end
        if !loaded[2] && cprevf[2] == 1 && ((nv[19] >>> 1) & 0x1) == 0   # RG1[1] derived clock fell
            pv[1] = dprevf[4]
            pv[2] = dprevf[5]
            pv[3] = dprevf[6]
            nxt[off + 3] = fire_seq_nxt(108, pv, _ic2.nslot, nxt[off + 3], _ic2.wids)
            loaded[2] = true; changed = true
        end
        if ((nv[24] >>> 0) & 0x1) != 0 && (!fpres[3] || forced[3] != 0)   # RG0[1] clear
            forced[3] = zero(UInt64); fpres[3] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[4] || forced[4] != 0)   # RG2[1] clear
            forced[4] = zero(UInt64); fpres[4] = true; changed = true
        end
        if !loaded[4] && cprevf[4] == 1 && ((nv[19] >>> 2) & 0x1) == 0   # RG2[1] derived clock fell
            pv[1] = dprevf[10]
            pv[2] = dprevf[11]
            pv[3] = dprevf[12]
            nxt[off + 5] = fire_seq_nxt(108, pv, _ic4.nslot, nxt[off + 5], _ic4.wids)
            loaded[4] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[5] || forced[5] != 0)   # RG3[1] clear
            forced[5] = zero(UInt64); fpres[5] = true; changed = true
        end
        if !loaded[5] && cprevf[5] == 1 && ((nv[19] >>> 3) & 0x1) == 0   # RG3[1] derived clock fell
            pv[1] = dprevf[13]
            pv[2] = dprevf[14]
            pv[3] = dprevf[15]
            nxt[off + 6] = fire_seq_nxt(108, pv, _ic5.nslot, nxt[off + 6], _ic5.wids)
            loaded[5] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[6] || forced[6] != 0)   # RG5[1] clear
            forced[6] = zero(UInt64); fpres[6] = true; changed = true
        end
        if !loaded[6] && cprevf[6] == 1 && ((nv[19] >>> 5) & 0x1) == 0   # RG5[1] derived clock fell
            pv[1] = dprevf[16]
            pv[2] = dprevf[17]
            pv[3] = dprevf[18]
            nxt[off + 7] = fire_seq_nxt(108, pv, _ic6.nslot, nxt[off + 7], _ic6.wids)
            loaded[6] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[7] || forced[7] != 0)   # RG6[1] clear
            forced[7] = zero(UInt64); fpres[7] = true; changed = true
        end
        if !loaded[7] && cprevf[7] == 1 && ((nv[19] >>> 6) & 0x1) == 0   # RG6[1] derived clock fell
            pv[1] = dprevf[19]
            pv[2] = dprevf[20]
            pv[3] = dprevf[21]
            nxt[off + 8] = fire_seq_nxt(108, pv, _ic7.nslot, nxt[off + 8], _ic7.wids)
            loaded[7] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[8] || forced[8] != 0)   # RG7[1] clear
            forced[8] = zero(UInt64); fpres[8] = true; changed = true
        end
        if !loaded[8] && cprevf[8] == 1 && ((nv[19] >>> 7) & 0x1) == 0   # RG7[1] derived clock fell
            pv[1] = dprevf[22]
            pv[2] = dprevf[23]
            pv[3] = dprevf[24]
            nxt[off + 9] = fire_seq_nxt(108, pv, _ic8.nslot, nxt[off + 9], _ic8.wids)
            loaded[8] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[9] || forced[9] != 0)   # RG4[1] clear
            forced[9] = zero(UInt64); fpres[9] = true; changed = true
        end
        if !loaded[9] && cprevf[9] == 1 && ((nv[19] >>> 4) & 0x1) == 0   # RG4[1] derived clock fell
            pv[1] = dprevf[25]
            pv[2] = dprevf[26]
            pv[3] = dprevf[27]
            nxt[off + 10] = fire_seq_nxt(108, pv, _ic9.nslot, nxt[off + 10], _ic9.wids)
            loaded[9] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[10] || forced[10] != 0)   # RG9[1] clear
            forced[10] = zero(UInt64); fpres[10] = true; changed = true
        end
        if !loaded[10] && cprevf[10] == 1 && ((nv[19] >>> 9) & 0x1) == 0   # RG9[1] derived clock fell
            pv[1] = dprevf[28]
            pv[2] = dprevf[29]
            pv[3] = dprevf[30]
            nxt[off + 11] = fire_seq_nxt(108, pv, _ic10.nslot, nxt[off + 11], _ic10.wids)
            loaded[10] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[11] || forced[11] != 0)   # RG10[1] clear
            forced[11] = zero(UInt64); fpres[11] = true; changed = true
        end
        if !loaded[11] && cprevf[11] == 1 && ((nv[19] >>> 10) & 0x1) == 0   # RG10[1] derived clock fell
            pv[1] = dprevf[31]
            pv[2] = dprevf[32]
            pv[3] = dprevf[33]
            nxt[off + 12] = fire_seq_nxt(108, pv, _ic11.nslot, nxt[off + 12], _ic11.wids)
            loaded[11] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[12] || forced[12] != 0)   # RG11[1] clear
            forced[12] = zero(UInt64); fpres[12] = true; changed = true
        end
        if !loaded[12] && cprevf[12] == 1 && ((nv[19] >>> 11) & 0x1) == 0   # RG11[1] derived clock fell
            pv[1] = dprevf[34]
            pv[2] = dprevf[35]
            pv[3] = dprevf[36]
            nxt[off + 13] = fire_seq_nxt(108, pv, _ic12.nslot, nxt[off + 13], _ic12.wids)
            loaded[12] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[13] || forced[13] != 0)   # RG8[1] clear
            forced[13] = zero(UInt64); fpres[13] = true; changed = true
        end
        if !loaded[13] && cprevf[13] == 1 && ((nv[19] >>> 8) & 0x1) == 0   # RG8[1] derived clock fell
            pv[1] = dprevf[37]
            pv[2] = dprevf[38]
            pv[3] = dprevf[39]
            nxt[off + 14] = fire_seq_nxt(108, pv, _ic13.nslot, nxt[off + 14], _ic13.wids)
            loaded[13] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[14] || forced[14] != 0)   # RG13[1] clear
            forced[14] = zero(UInt64); fpres[14] = true; changed = true
        end
        if !loaded[14] && cprevf[14] == 1 && ((nv[19] >>> 13) & 0x1) == 0   # RG13[1] derived clock fell
            pv[1] = dprevf[40]
            pv[2] = dprevf[41]
            pv[3] = dprevf[42]
            nxt[off + 15] = fire_seq_nxt(108, pv, _ic14.nslot, nxt[off + 15], _ic14.wids)
            loaded[14] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[15] || forced[15] != 0)   # RG14[1] clear
            forced[15] = zero(UInt64); fpres[15] = true; changed = true
        end
        if !loaded[15] && cprevf[15] == 1 && ((nv[19] >>> 14) & 0x1) == 0   # RG14[1] derived clock fell
            pv[1] = dprevf[43]
            pv[2] = dprevf[44]
            pv[3] = dprevf[45]
            nxt[off + 16] = fire_seq_nxt(108, pv, _ic15.nslot, nxt[off + 16], _ic15.wids)
            loaded[15] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[16] || forced[16] != 0)   # RG15[1] clear
            forced[16] = zero(UInt64); fpres[16] = true; changed = true
        end
        if !loaded[16] && cprevf[16] == 1 && ((nv[19] >>> 15) & 0x1) == 0   # RG15[1] derived clock fell
            pv[1] = dprevf[46]
            pv[2] = dprevf[47]
            pv[3] = dprevf[48]
            nxt[off + 17] = fire_seq_nxt(108, pv, _ic16.nslot, nxt[off + 17], _ic16.wids)
            loaded[16] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[17] || forced[17] != 0)   # RG12[1] clear
            forced[17] = zero(UInt64); fpres[17] = true; changed = true
        end
        if !loaded[17] && cprevf[17] == 1 && ((nv[19] >>> 12) & 0x1) == 0   # RG12[1] derived clock fell
            pv[1] = dprevf[49]
            pv[2] = dprevf[50]
            pv[3] = dprevf[51]
            nxt[off + 18] = fire_seq_nxt(108, pv, _ic17.nslot, nxt[off + 18], _ic17.wids)
            loaded[17] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[18] || forced[18] != 0)   # D_0[1] clear
            forced[18] = zero(UInt64); fpres[18] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[19] || forced[19] != 0)   # D_1[1] clear
            forced[19] = zero(UInt64); fpres[19] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[20] || forced[20] != 0)   # D_2[1] clear
            forced[20] = zero(UInt64); fpres[20] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[21] || forced[21] != 0)   # D_3[1] clear
            forced[21] = zero(UInt64); fpres[21] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[22] || forced[22] != 0)   # D_4[1] clear
            forced[22] = zero(UInt64); fpres[22] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[23] || forced[23] != 0)   # D_5[1] clear
            forced[23] = zero(UInt64); fpres[23] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[24] || forced[24] != 0)   # D_6[1] clear
            forced[24] = zero(UInt64); fpres[24] = true; changed = true
        end
        if ((nv[17] >>> 0) & 0x1) != 0 && (!fpres[25] || forced[25] != 0)   # D_7[1] clear
            forced[25] = zero(UInt64); fpres[25] = true; changed = true
        end
        changed || break
    end
    cprevf[1] = ((nv[24] >>> 0) & 0x1)   # X1[1] frame
    dprevf[1] = ((nv[17] >>> 0) & 0x1)
    dprevf[2] = ((nv[13] >>> 0) & 0xfffff)
    dprevf[3] = ((nv[24] >>> 0) & 0x1)
    cprevf[2] = ((nv[19] >>> 1) & 0x1)   # RG1[1] frame
    dprevf[4] = ((nv[17] >>> 0) & 0x1)
    dprevf[5] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[6] = ((nv[19] >>> 1) & 0x1)
    cprevf[3] = ((nv[10] >>> 0) & 0x1)   # RG0[1] frame
    dprevf[7] = ((nv[24] >>> 0) & 0x1)
    dprevf[8] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[9] = ((nv[10] >>> 0) & 0x1)
    cprevf[4] = ((nv[19] >>> 2) & 0x1)   # RG2[1] frame
    dprevf[10] = ((nv[17] >>> 0) & 0x1)
    dprevf[11] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[12] = ((nv[19] >>> 2) & 0x1)
    cprevf[5] = ((nv[19] >>> 3) & 0x1)   # RG3[1] frame
    dprevf[13] = ((nv[17] >>> 0) & 0x1)
    dprevf[14] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[15] = ((nv[19] >>> 3) & 0x1)
    cprevf[6] = ((nv[19] >>> 5) & 0x1)   # RG5[1] frame
    dprevf[16] = ((nv[17] >>> 0) & 0x1)
    dprevf[17] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[18] = ((nv[19] >>> 5) & 0x1)
    cprevf[7] = ((nv[19] >>> 6) & 0x1)   # RG6[1] frame
    dprevf[19] = ((nv[17] >>> 0) & 0x1)
    dprevf[20] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[21] = ((nv[19] >>> 6) & 0x1)
    cprevf[8] = ((nv[19] >>> 7) & 0x1)   # RG7[1] frame
    dprevf[22] = ((nv[17] >>> 0) & 0x1)
    dprevf[23] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[24] = ((nv[19] >>> 7) & 0x1)
    cprevf[9] = ((nv[19] >>> 4) & 0x1)   # RG4[1] frame
    dprevf[25] = ((nv[17] >>> 0) & 0x1)
    dprevf[26] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[27] = ((nv[19] >>> 4) & 0x1)
    cprevf[10] = ((nv[19] >>> 9) & 0x1)   # RG9[1] frame
    dprevf[28] = ((nv[17] >>> 0) & 0x1)
    dprevf[29] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[30] = ((nv[19] >>> 9) & 0x1)
    cprevf[11] = ((nv[19] >>> 10) & 0x1)   # RG10[1] frame
    dprevf[31] = ((nv[17] >>> 0) & 0x1)
    dprevf[32] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[33] = ((nv[19] >>> 10) & 0x1)
    cprevf[12] = ((nv[19] >>> 11) & 0x1)   # RG11[1] frame
    dprevf[34] = ((nv[17] >>> 0) & 0x1)
    dprevf[35] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[36] = ((nv[19] >>> 11) & 0x1)
    cprevf[13] = ((nv[19] >>> 8) & 0x1)   # RG8[1] frame
    dprevf[37] = ((nv[17] >>> 0) & 0x1)
    dprevf[38] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[39] = ((nv[19] >>> 8) & 0x1)
    cprevf[14] = ((nv[19] >>> 13) & 0x1)   # RG13[1] frame
    dprevf[40] = ((nv[17] >>> 0) & 0x1)
    dprevf[41] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[42] = ((nv[19] >>> 13) & 0x1)
    cprevf[15] = ((nv[19] >>> 14) & 0x1)   # RG14[1] frame
    dprevf[43] = ((nv[17] >>> 0) & 0x1)
    dprevf[44] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[45] = ((nv[19] >>> 14) & 0x1)
    cprevf[16] = ((nv[19] >>> 15) & 0x1)   # RG15[1] frame
    dprevf[46] = ((nv[17] >>> 0) & 0x1)
    dprevf[47] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[48] = ((nv[19] >>> 15) & 0x1)
    cprevf[17] = ((nv[19] >>> 12) & 0x1)   # RG12[1] frame
    dprevf[49] = ((nv[17] >>> 0) & 0x1)
    dprevf[50] = ((nv[23] >>> 0) & 0xffffff)
    dprevf[51] = ((nv[19] >>> 12) & 0x1)
    cprevf[18] = ((nv[11] >>> 0) & 0x1)   # D_0[1] frame
    dprevf[52] = ((nv[17] >>> 0) & 0x1)
    dprevf[53] = ((nv[19] >>> 7) & 0x1)
    dprevf[54] = ((nv[11] >>> 0) & 0x1)
    cprevf[19] = ((nv[11] >>> 0) & 0x1)   # D_1[1] frame
    dprevf[55] = ((nv[17] >>> 0) & 0x1)
    dprevf[56] = ((nv[19] >>> 8) & 0x1)
    dprevf[57] = ((nv[11] >>> 0) & 0x1)
    cprevf[20] = ((nv[11] >>> 0) & 0x1)   # D_2[1] frame
    dprevf[58] = ((nv[17] >>> 0) & 0x1)
    dprevf[59] = ((nv[19] >>> 9) & 0x1)
    dprevf[60] = ((nv[11] >>> 0) & 0x1)
    cprevf[21] = ((nv[11] >>> 0) & 0x1)   # D_3[1] frame
    dprevf[61] = ((nv[17] >>> 0) & 0x1)
    dprevf[62] = ((nv[19] >>> 10) & 0x1)
    dprevf[63] = ((nv[11] >>> 0) & 0x1)
    cprevf[22] = ((nv[11] >>> 0) & 0x1)   # D_4[1] frame
    dprevf[64] = ((nv[17] >>> 0) & 0x1)
    dprevf[65] = ((nv[19] >>> 11) & 0x1)
    dprevf[66] = ((nv[11] >>> 0) & 0x1)
    cprevf[23] = ((nv[11] >>> 0) & 0x1)   # D_5[1] frame
    dprevf[67] = ((nv[17] >>> 0) & 0x1)
    dprevf[68] = ((nv[19] >>> 12) & 0x1)
    dprevf[69] = ((nv[11] >>> 0) & 0x1)
    cprevf[24] = ((nv[11] >>> 0) & 0x1)   # D_6[1] frame
    dprevf[70] = ((nv[17] >>> 0) & 0x1)
    dprevf[71] = ((nv[19] >>> 13) & 0x1)
    dprevf[72] = ((nv[11] >>> 0) & 0x1)
    cprevf[25] = ((nv[11] >>> 0) & 0x1)   # D_7[1] frame
    dprevf[73] = ((nv[17] >>> 0) & 0x1)
    dprevf[74] = ((nv[19] >>> 14) & 0x1)
    dprevf[75] = ((nv[11] >>> 0) & 0x1)
    return nothing
end
function km_coeff_gen6_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[7]
    _ic2 = cx.comp.insts[9]
    _ic3 = cx.comp.insts[10]
    _ic4 = cx.comp.insts[11]
    _ic5 = cx.comp.insts[12]
    _ic6 = cx.comp.insts[13]
    _ic7 = cx.comp.insts[14]
    _ic8 = cx.comp.insts[15]
    _ic9 = cx.comp.insts[16]
    _ic10 = cx.comp.insts[17]
    _ic11 = cx.comp.insts[18]
    _ic12 = cx.comp.insts[19]
    _ic13 = cx.comp.insts[20]
    _ic14 = cx.comp.insts[21]
    _ic15 = cx.comp.insts[22]
    _ic16 = cx.comp.insts[23]
    _ic17 = cx.comp.insts[24]
    _ic18 = cx.comp.insts[26]
    _ic19 = cx.comp.insts[27]
    _ic20 = cx.comp.insts[28]
    _ic21 = cx.comp.insts[29]
    _ic22 = cx.comp.insts[30]
    _ic23 = cx.comp.insts[31]
    _ic24 = cx.comp.insts[32]
    _ic25 = cx.comp.insts[33]
    # X1[1]
    nxt[off + 2] = fpres[1] ? forced[1] : nxt[off + 2]
    nxt[off + 27] = cprevf[1]
    nxt[off + 53] = dprevf[1]
    nxt[off + 54] = dprevf[2]
    nxt[off + 55] = dprevf[3]
    # RG1[1]
    nxt[off + 3] = fpres[2] ? forced[2] : nxt[off + 3]
    nxt[off + 28] = cprevf[2]
    nxt[off + 56] = dprevf[4]
    nxt[off + 57] = dprevf[5]
    nxt[off + 58] = dprevf[6]
    # RG0[1]
    pv[1] = ((nv[24] >>> 0) & 0x1)
    pv[2] = ((nv[23] >>> 0) & 0xffffff)
    pv[3] = ((nv[10] >>> 0) & 0x1)
    nxt[off + 4] = fire_seq_nxt(108, pv, _ic3.nslot, fpres[3] ? forced[3] : nxt[off + 4], _ic3.wids)
    # RG2[1]
    nxt[off + 5] = fpres[4] ? forced[4] : nxt[off + 5]
    nxt[off + 30] = cprevf[4]
    nxt[off + 62] = dprevf[10]
    nxt[off + 63] = dprevf[11]
    nxt[off + 64] = dprevf[12]
    # RG3[1]
    nxt[off + 6] = fpres[5] ? forced[5] : nxt[off + 6]
    nxt[off + 31] = cprevf[5]
    nxt[off + 65] = dprevf[13]
    nxt[off + 66] = dprevf[14]
    nxt[off + 67] = dprevf[15]
    # RG5[1]
    nxt[off + 7] = fpres[6] ? forced[6] : nxt[off + 7]
    nxt[off + 32] = cprevf[6]
    nxt[off + 68] = dprevf[16]
    nxt[off + 69] = dprevf[17]
    nxt[off + 70] = dprevf[18]
    # RG6[1]
    nxt[off + 8] = fpres[7] ? forced[7] : nxt[off + 8]
    nxt[off + 33] = cprevf[7]
    nxt[off + 71] = dprevf[19]
    nxt[off + 72] = dprevf[20]
    nxt[off + 73] = dprevf[21]
    # RG7[1]
    nxt[off + 9] = fpres[8] ? forced[8] : nxt[off + 9]
    nxt[off + 34] = cprevf[8]
    nxt[off + 74] = dprevf[22]
    nxt[off + 75] = dprevf[23]
    nxt[off + 76] = dprevf[24]
    # RG4[1]
    nxt[off + 10] = fpres[9] ? forced[9] : nxt[off + 10]
    nxt[off + 35] = cprevf[9]
    nxt[off + 77] = dprevf[25]
    nxt[off + 78] = dprevf[26]
    nxt[off + 79] = dprevf[27]
    # RG9[1]
    nxt[off + 11] = fpres[10] ? forced[10] : nxt[off + 11]
    nxt[off + 36] = cprevf[10]
    nxt[off + 80] = dprevf[28]
    nxt[off + 81] = dprevf[29]
    nxt[off + 82] = dprevf[30]
    # RG10[1]
    nxt[off + 12] = fpres[11] ? forced[11] : nxt[off + 12]
    nxt[off + 37] = cprevf[11]
    nxt[off + 83] = dprevf[31]
    nxt[off + 84] = dprevf[32]
    nxt[off + 85] = dprevf[33]
    # RG11[1]
    nxt[off + 13] = fpres[12] ? forced[12] : nxt[off + 13]
    nxt[off + 38] = cprevf[12]
    nxt[off + 86] = dprevf[34]
    nxt[off + 87] = dprevf[35]
    nxt[off + 88] = dprevf[36]
    # RG8[1]
    nxt[off + 14] = fpres[13] ? forced[13] : nxt[off + 14]
    nxt[off + 39] = cprevf[13]
    nxt[off + 89] = dprevf[37]
    nxt[off + 90] = dprevf[38]
    nxt[off + 91] = dprevf[39]
    # RG13[1]
    nxt[off + 15] = fpres[14] ? forced[14] : nxt[off + 15]
    nxt[off + 40] = cprevf[14]
    nxt[off + 92] = dprevf[40]
    nxt[off + 93] = dprevf[41]
    nxt[off + 94] = dprevf[42]
    # RG14[1]
    nxt[off + 16] = fpres[15] ? forced[15] : nxt[off + 16]
    nxt[off + 41] = cprevf[15]
    nxt[off + 95] = dprevf[43]
    nxt[off + 96] = dprevf[44]
    nxt[off + 97] = dprevf[45]
    # RG15[1]
    nxt[off + 17] = fpres[16] ? forced[16] : nxt[off + 17]
    nxt[off + 42] = cprevf[16]
    nxt[off + 98] = dprevf[46]
    nxt[off + 99] = dprevf[47]
    nxt[off + 100] = dprevf[48]
    # RG12[1]
    nxt[off + 18] = fpres[17] ? forced[17] : nxt[off + 18]
    nxt[off + 43] = cprevf[17]
    nxt[off + 101] = dprevf[49]
    nxt[off + 102] = dprevf[50]
    nxt[off + 103] = dprevf[51]
    # D_0[1]
    nxt[off + 19] = fpres[18] ? forced[18] : nxt[off + 19]
    # D_1[1]
    nxt[off + 20] = fpres[19] ? forced[19] : nxt[off + 20]
    # D_2[1]
    nxt[off + 21] = fpres[20] ? forced[20] : nxt[off + 21]
    # D_3[1]
    nxt[off + 22] = fpres[21] ? forced[21] : nxt[off + 22]
    # D_4[1]
    nxt[off + 23] = fpres[22] ? forced[22] : nxt[off + 23]
    # D_5[1]
    nxt[off + 24] = fpres[23] ? forced[23] : nxt[off + 24]
    # D_6[1]
    nxt[off + 25] = fpres[24] ? forced[24] : nxt[off + 25]
    # D_7[1]
    nxt[off + 26] = fpres[25] ? forced[25] : nxt[off + 26]
    return nothing
end
_gen_reg_settle!(FPK("f2af7302ba99c51c"), km_coeff_gen6_yml_settle, km_coeff_gen6_yml_final)

# ---- level: km_dvdr4.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 92d98d61ff3c2c42
function km_dvdr4_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq D0 (SEQ mid 102), n=1, regs at off+2+i
        # D0[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # seq T1 (SEQ mid 107), n=1, regs at off+3+i
        # T1[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[9] = (nv[9] & 0xfffffffffffffffd) | (((ov[2] >>> 0) & 0x1) << 1)
        nv[10] = (nv[10] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
    # seq T2 (SEQ mid 107), n=1, regs at off+4+i
        # T2[1]
        _stv = cx.fpres[3] ? cx.forced[3] : nxt[off + 4]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[9] = (nv[9] & 0xfffffffffffffffb) | (((ov[2] >>> 0) & 0x1) << 2)
        nv[10] = (nv[10] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
    # seq T3 (SEQ mid 107), n=1, regs at off+5+i
        # T3[1]
        _stv = cx.fpres[4] ? cx.forced[4] : nxt[off + 5]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[9] = (nv[9] & 0xfffffffffffffff7) | (((ov[2] >>> 0) & 0x1) << 3)
        nv[10] = (nv[10] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
    # model NAND3 (NAND2_2X1, mid 12), n=1, ng=2
        # NAND3[1]
        pv[1] = ((nv[9] >>> 2) & 0x1)
        pv[2] = ((nv[9] >>> 3) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (~(_r1 & _r2) & one(UInt64))
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model NOR5 (NOR2_2X1, mid 13), n=1, ng=2
        # NOR5[1]
        pv[1] = ((nv[10] >>> 1) & 0x1)
        pv[2] = ((nv[6] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (~(_r1 | _r2) & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model NAND4 (NAND2_2X1, mid 12), n=1, ng=2
        # NAND4[1]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        pv[2] = ((nv[7] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (~(_r1 & _r2) & one(UInt64))
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model INV_0 (INV4_1X1, mid 5), n=1, ng=1
        # INV_0[1]
        pv[1] = ((nv[8] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[3] = (nv[3] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model X2 (BUF4_1X1, mid 4), n=1, ng=1
        # X2[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model NOR6 (NOR2_2X1, mid 13), n=1, ng=2
        # NOR6[1]
        pv[1] = ((nv[10] >>> 1) & 0x1)
        pv[2] = ((nv[10] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (~(_r1 | _r2) & one(UInt64))
        nv[11] = (nv[11] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model NAND5 (NAND2_2X1, mid 12), n=1, ng=2
        # NAND5[1]
        pv[1] = ((nv[9] >>> 1) & 0x1)
        pv[2] = ((nv[9] >>> 2) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (~(_r1 & _r2) & one(UInt64))
        nv[5] = (nv[5] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model NOR7 (NOR2_2X1, mid 13), n=1, ng=2
        # NOR7[1]
        pv[1] = ((nv[10] >>> 0) & 0x1)
        pv[2] = ((nv[5] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (~(_r1 | _r2) & one(UInt64))
        nv[12] = (nv[12] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
end
_gen_reg!(FPK("92d98d61ff3c2c42"), km_dvdr4_yml)
function km_dvdr4_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[6]
    _ic2 = cx.comp.insts[7]
    _ic3 = cx.comp.insts[9]
    _ic4 = cx.comp.insts[12]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_dvdr4_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[4] >>> 0) & 0x1) != 0 && (!fpres[1] || forced[1] != 0)   # D0[1] clear
            forced[1] = zero(UInt64); fpres[1] = true; changed = true
        end
        if ((nv[4] >>> 0) & 0x1) != 0 && (!fpres[2] || forced[2] != 0)   # T1[1] clear
            forced[2] = zero(UInt64); fpres[2] = true; changed = true
        end
        if ((nv[4] >>> 0) & 0x1) != 0 && (!fpres[3] || forced[3] != 0)   # T2[1] clear
            forced[3] = zero(UInt64); fpres[3] = true; changed = true
        end
        if ((nv[4] >>> 0) & 0x1) != 0 && (!fpres[4] || forced[4] != 0)   # T3[1] clear
            forced[4] = zero(UInt64); fpres[4] = true; changed = true
        end
        changed || break
    end
    cprevf[1] = ((nv[2] >>> 0) & 0x1)   # D0[1] frame
    dprevf[1] = ((nv[4] >>> 0) & 0x1)
    dprevf[2] = ((nv[9] >>> 0) & 0x1)
    dprevf[3] = ((nv[2] >>> 0) & 0x1)
    return nothing
end
function km_dvdr4_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[6]
    _ic2 = cx.comp.insts[7]
    _ic3 = cx.comp.insts[9]
    _ic4 = cx.comp.insts[12]
    # D0[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[9] >>> 0) & 0x1)
    pv[3] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(102, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # T1[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[9] >>> 0) & 0x1)
    nxt[off + 3] = fire_seq_nxt(107, pv, _ic2.nslot, fpres[2] ? forced[2] : nxt[off + 3], _ic2.wids)
    # T2[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[11] >>> 0) & 0x1)
    nxt[off + 4] = fire_seq_nxt(107, pv, _ic3.nslot, fpres[3] ? forced[3] : nxt[off + 4], _ic3.wids)
    # T3[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[12] >>> 0) & 0x1)
    nxt[off + 5] = fire_seq_nxt(107, pv, _ic4.nslot, fpres[4] ? forced[4] : nxt[off + 5], _ic4.wids)
    return nothing
end
_gen_reg_settle!(FPK("92d98d61ff3c2c42"), km_dvdr4_yml_settle, km_dvdr4_yml_final)

# ---- level: cmplx_fltr_core3.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 78834ef26ca243e
function cmplx_fltr_core3_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # moore CXRG1 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # CXRG1[1]
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 36, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 37, 0, 20)
    # moore RG2 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # RG2[1]
        step_into!(sub, cur, off + 34, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 38, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 40, 0, 19)
        copysg_seg!(nv, sub.netval, 25, 19, 42, 0, 1)
    # moore CXRG3 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # CXRG3[1]
        step_into!(sub, cur, off + 66, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 43, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 45, 0, 20)
    # moore CXRG0 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # CXRG0[1]
        step_into!(sub, cur, off + 98, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 32, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 34, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_XR (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_XR[1]
        pv[1] = ((nv[57] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[58] = (nv[58] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_XQ (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_XQ[1]
        pv[1] = ((nv[55] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[56] = (nv[56] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_8 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_8[1]
        pv[1] = ((nv[45] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[46] = (nv[46] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_9 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_9[1]
        pv[1] = ((nv[43] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[44] = (nv[44] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_11 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_11[1]
        pv[1] = ((nv[38] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[39] = (nv[39] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_12 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_12[1]
        pv[1] = ((nv[32] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[33] = (nv[33] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_13 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_13[1]
        pv[1] = ((nv[34] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[35] = (nv[35] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_14 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_14[1]
        pv[1] = ((nv[42] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[40] = (nv[40] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
    # model BUF_10 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_10[1]
        pv[1] = ((nv[40] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[41] = (nv[41] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell CXCS1 (kind 3) -> CX_CSA2MC2 (subs[2]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # CXCS1[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[34] >>> 0) & 0xfffff)
        pv[2] = ((nv[37] >>> 0) & 0xfffff)
        pv[3] = ((nv[40] >>> 0) & 0xfffff)
        pv[4] = ((nv[32] >>> 0) & 0xfffff)
        pv[5] = ((nv[36] >>> 0) & 0xfffff)
        pv[6] = ((nv[38] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 130, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 20)
        copysg_seg!(nv, sub.netval, 3, 0, 6, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 28, 0, 20)
        copysg_seg!(nv, sub.netval, 23, 0, 29, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 49, 0, 20)
        copysg_seg!(nv, sub.netval, 26, 0, 50, 0, 20)
    # subcell CXCS2 (kind 3) -> CX_CSADD2 (subs[3]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # CXCS2[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[29] >>> 0) & 0xfffff)
        pv[2] = ((nv[6] >>> 0) & 0xfffff)
        pv[3] = ((nv[57] >>> 2) & 0x3ffff) | (((nv[58] >>> 0) & 0x1) << 18) | (((nv[58] >>> 0) & 0x1) << 19)
        pv[4] = ((nv[28] >>> 0) & 0xfffff)
        pv[5] = ((nv[5] >>> 0) & 0xfffff)
        pv[6] = ((nv[55] >>> 2) & 0x3ffff) | (((nv[56] >>> 0) & 0x1) << 18) | (((nv[56] >>> 0) & 0x1) << 19)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 132, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 7, 0, 20)
        copysg_seg!(nv, sub.netval, 5, 0, 8, 0, 20)
        copysg_seg!(nv, sub.netval, 17, 0, 51, 0, 20)
        copysg_seg!(nv, sub.netval, 18, 0, 52, 0, 20)
        copysg_seg!(nv, sub.netval, 19, 0, 30, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 31, 0, 20)
    # subcell CXCS3 (kind 3) -> CX_CSA2M2 (subs[4]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[4])
        # CXCS3[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[45] >>> 0) & 0xfffff)
        pv[2] = ((nv[40] >>> 2) & 0x3ffff) | (((nv[41] >>> 0) & 0x1) << 18) | (((nv[41] >>> 0) & 0x1) << 19)
        pv[3] = ((nv[45] >>> 2) & 0x3ffff) | (((nv[46] >>> 0) & 0x1) << 18) | (((nv[46] >>> 0) & 0x1) << 19)
        pv[4] = ((nv[43] >>> 0) & 0xfffff)
        pv[5] = ((nv[38] >>> 2) & 0x3ffff) | (((nv[39] >>> 0) & 0x1) << 18) | (((nv[39] >>> 0) & 0x1) << 19)
        pv[6] = ((nv[43] >>> 2) & 0x3ffff) | (((nv[44] >>> 0) & 0x1) << 18) | (((nv[44] >>> 0) & 0x1) << 19)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 134, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 3, 0, 20)
        copysg_seg!(nv, sub.netval, 5, 0, 4, 0, 20)
        copysg_seg!(nv, sub.netval, 17, 0, 53, 0, 20)
        copysg_seg!(nv, sub.netval, 18, 0, 54, 0, 20)
        copysg_seg!(nv, sub.netval, 19, 0, 26, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 27, 0, 20)
    # subcell CXCS0 (kind 3) -> CX_CSA2M2 (subs[4]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[4])
        # CXCS0[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[57] >>> 2) & 0x3ffff) | (((nv[58] >>> 0) & 0x1) << 18) | (((nv[58] >>> 0) & 0x1) << 19)
        pv[2] = ((nv[34] >>> 0) & 0xfffff)
        pv[3] = ((nv[40] >>> 2) & 0x3ffff) | (((nv[41] >>> 0) & 0x1) << 18) | (((nv[41] >>> 0) & 0x1) << 19)
        pv[4] = ((nv[55] >>> 2) & 0x3ffff) | (((nv[56] >>> 0) & 0x1) << 18) | (((nv[56] >>> 0) & 0x1) << 19)
        pv[5] = ((nv[32] >>> 0) & 0xfffff)
        pv[6] = ((nv[38] >>> 2) & 0x3ffff) | (((nv[39] >>> 0) & 0x1) << 18) | (((nv[39] >>> 0) & 0x1) << 19)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 136, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 1, 0, 20)
        copysg_seg!(nv, sub.netval, 5, 0, 2, 0, 20)
        copysg_seg!(nv, sub.netval, 17, 0, 47, 0, 20)
        copysg_seg!(nv, sub.netval, 18, 0, 48, 0, 20)
        copysg_seg!(nv, sub.netval, 19, 0, 24, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 25, 0, 20)
end
_gen_reg!(FPK("78834ef26ca243e"), cmplx_fltr_core3_yml)
function cmplx_fltr_core3_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_fltr_core3_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cmplx_fltr_core3_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("78834ef26ca243e"), cmplx_fltr_core3_yml_settle, cmplx_fltr_core3_yml_final)

# ---- level: cmplx_reg2.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint d94ea9ef1aa536b9
function cmplx_reg2_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq REGR (SEQ mid 103), n=1, regs at off+2+i
        # REGR[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[24] = (nv[24] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[25] = (nv[25] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # seq REGQ (SEQ mid 103), n=1, regs at off+3+i
        # REGQ[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[21] = (nv[21] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[22] = (nv[22] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # model BUFC (BUF20_1X1, mid 4), n=1, ng=1
        # BUFC[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model TILO[19:0] (TI_LO, mid 6), n=20, ng=0
        # TILO[19:0][1]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # TILO[19:0][2]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # TILO[19:0][3]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # TILO[19:0][4]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # TILO[19:0][5]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # TILO[19:0][6]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # TILO[19:0][7]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # TILO[19:0][8]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # TILO[19:0][9]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # TILO[19:0][10]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # TILO[19:0][11]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # TILO[19:0][12]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # TILO[19:0][13]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # TILO[19:0][14]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # TILO[19:0][15]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # TILO[19:0][16]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # TILO[19:0][17]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # TILO[19:0][18]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # TILO[19:0][19]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # TILO[19:0][20]
        ov[1] = zero(UInt64)
        nv[26] = (nv[26] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
    # subcell MLT (kind 3) -> KM_CMPLX_MULT4 (subs[1]), region size 18
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # MLT[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[23] >>> 0) & 0xfffff)
        pv[2] = ((nv[20] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        lim[2] = pv[2]
        scatterbits_seg!(lim, 3, 0, 64, ((nv[14] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[15] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[16] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[17] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[18] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 8, 0, 64, ((nv[19] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 9, 0, 64, ((nv[8] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 10, 0, 64, ((nv[9] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 11, 0, 64, ((nv[10] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 12, 0, 64, ((nv[11] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 13, 0, 64, ((nv[12] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 14, 0, 64, ((nv[13] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 14, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 13, 0, 4, 0, 24)
        copysg_seg!(nv, sub.netval, 14, 0, 5, 0, 24)
        copysg_seg!(nv, sub.netval, 15, 0, 6, 0, 1)
        copysg_seg!(nv, sub.netval, 16, 0, 7, 0, 1)
end
_gen_reg!(FPK("d94ea9ef1aa536b9"), cmplx_reg2_yml)
function cmplx_reg2_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[4]
    _ic2 = cx.comp.insts[5]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_reg2_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[3] >>> 0) & 0x1) != 0   # REGR[1] async load
            _lv = ((nv[26] >>> 0) & 0xfffff)
            if !fpres[1] || forced[1] != _lv
                forced[1] = _lv; fpres[1] = true; changed = true
            end
        end
        if ((nv[3] >>> 0) & 0x1) != 0   # REGQ[1] async load
            _lv = ((nv[26] >>> 0) & 0xfffff)
            if !fpres[2] || forced[2] != _lv
                forced[2] = _lv; fpres[2] = true; changed = true
            end
        end
        changed || break
    end
    cprevf[1] = ((nv[2] >>> 0) & 0x1)   # REGR[1] frame
    dprevf[1] = ((nv[3] >>> 0) & 0x1)
    dprevf[2] = ((nv[26] >>> 0) & 0xfffff)
    dprevf[3] = ((nv[5] >>> 3) & 0xfffff)
    dprevf[4] = ((nv[2] >>> 0) & 0x1)
    cprevf[2] = ((nv[2] >>> 0) & 0x1)   # REGQ[1] frame
    dprevf[5] = ((nv[3] >>> 0) & 0x1)
    dprevf[6] = ((nv[26] >>> 0) & 0xfffff)
    dprevf[7] = ((nv[4] >>> 3) & 0xfffff)
    dprevf[8] = ((nv[2] >>> 0) & 0x1)
    return nothing
end
function cmplx_reg2_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[4]
    _ic2 = cx.comp.insts[5]
    # REGR[1]
    pv[1] = ((nv[3] >>> 0) & 0x1)
    pv[2] = ((nv[26] >>> 0) & 0xfffff)
    pv[3] = ((nv[5] >>> 3) & 0xfffff)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(103, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # REGQ[1]
    pv[1] = ((nv[3] >>> 0) & 0x1)
    pv[2] = ((nv[26] >>> 0) & 0xfffff)
    pv[3] = ((nv[4] >>> 3) & 0xfffff)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 3] = fire_seq_nxt(103, pv, _ic2.nslot, fpres[2] ? forced[2] : nxt[off + 3], _ic2.wids)
    return nothing
end
_gen_reg_settle!(FPK("d94ea9ef1aa536b9"), cmplx_reg2_yml_settle, cmplx_reg2_yml_final)

# ---- level: km_cmplx_mult4.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 15a798401fafa677
function km_cmplx_mult4_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # subcell MULT_AC (kind 3) -> KM_CS_MULT3 (subs[1]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # MULT_AC[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[40] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[29] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[30] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[31] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[32] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[33] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[34] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 1, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 2, 0, 24)
    # subcell MULT_BD (kind 3) -> KM_CS_MULT3 (subs[1]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # MULT_BD[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[39] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[19] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[20] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[21] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[22] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[23] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[24] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 6, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 7, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 8, 0, 24)
    # subcell MULT_AD (kind 3) -> KM_CS_MULT3 (subs[1]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # MULT_AD[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[40] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[19] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[20] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[21] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[22] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[23] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[24] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 10, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 3, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 4, 0, 24)
    # subcell MULT_BC (kind 3) -> KM_CS_MULT3 (subs[1]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # MULT_BC[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[39] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[29] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[30] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[31] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[32] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[33] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[34] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 14, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 6, 0, 24)
    # model TILO_Z (TI_LO, mid 6), n=1, ng=0
        # TILO_Z[1]
        ov[1] = zero(UInt64)
        nv[41] = (nv[41] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model CSR0 (CSA24_A2S1, mid 24), n=1, ng=3
        # CSR0[1]
        pv[1] = ((nv[2] >>> 0) & 0xffffff)
        pv[2] = ((nv[1] >>> 0) & 0xffffff)
        pv[3] = ((nv[8] >>> 0) & 0xffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = (~_r3 & 0xffffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[35] = (nv[35] & 0xfffffffffe000000) | (((ov[2] >>> 0) & 0x1ffffff) << 0)
        nv[37] = (nv[37] & 0xfffffffffe000000) | (((ov[1] >>> 0) & 0x1ffffff) << 0)
    # model CSR1 (CSA24_A2S1, mid 24), n=1, ng=3
        # CSR1[1]
        pv[1] = ((nv[37] >>> 0) & 0xffffff)
        pv[2] = ((nv[35] >>> 0) & 0xffffff)
        pv[3] = ((nv[7] >>> 0) & 0xffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = (~_r3 & 0xffffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[36] = (nv[36] & 0xfffffffffe000000) | (((ov[2] >>> 0) & 0x1ffffff) << 0)
        nv[38] = (nv[38] & 0xfffffffffe000000) | (((ov[1] >>> 0) & 0x1ffffff) << 0)
    # model CPAR (CLA24, mid 26), n=1, ng=3
        # CPAR[1]
        pv[1] = ((nv[38] >>> 0) & 0xffffff)
        pv[2] = ((nv[36] >>> 0) & 0xffffff)
        pv[3] = ((nv[41] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[12] = (nv[12] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[18] = (nv[18] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[14] = (nv[14] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model CSQ0 (CSA24_A3, mid 23), n=1, ng=3
        # CSQ0[1]
        pv[1] = ((nv[4] >>> 0) & 0xffffff)
        pv[2] = ((nv[3] >>> 0) & 0xffffff)
        pv[3] = ((nv[6] >>> 0) & 0xffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[25] = (nv[25] & 0xfffffffffe000000) | (((ov[2] >>> 0) & 0x1ffffff) << 0)
        nv[27] = (nv[27] & 0xfffffffffe000000) | (((ov[1] >>> 0) & 0x1ffffff) << 0)
    # model CSQ1 (CSA24_A3, mid 23), n=1, ng=3
        # CSQ1[1]
        pv[1] = ((nv[27] >>> 0) & 0xffffff)
        pv[2] = ((nv[25] >>> 0) & 0xffffff)
        pv[3] = ((nv[5] >>> 0) & 0xffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[26] = (nv[26] & 0xfffffffffe000000) | (((ov[2] >>> 0) & 0x1ffffff) << 0)
        nv[28] = (nv[28] & 0xfffffffffe000000) | (((ov[1] >>> 0) & 0x1ffffff) << 0)
    # model CPAQ (CLA24, mid 26), n=1, ng=3
        # CPAQ[1]
        pv[1] = ((nv[28] >>> 0) & 0xffffff)
        pv[2] = ((nv[26] >>> 0) & 0xffffff)
        pv[3] = ((nv[41] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[11] = (nv[11] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[13] = (nv[13] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model XOVFR (EXOR1_2X1, mid 3), n=1, ng=2
        # XOVFR[1]
        pv[1] = ((nv[14] >>> 23) & 0x1)
        pv[2] = ((nv[14] >>> 22) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (_r1 ⊻ _r2)
        nv[16] = (nv[16] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model XOVFQ (EXOR1_2X1, mid 3), n=1, ng=2
        # XOVFQ[1]
        pv[1] = ((nv[13] >>> 23) & 0x1)
        pv[2] = ((nv[13] >>> 22) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        ov[1] = (_r1 ⊻ _r2)
        nv[15] = (nv[15] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
end
_gen_reg!(FPK("15a798401fafa677"), km_cmplx_mult4_yml)
function km_cmplx_mult4_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_cmplx_mult4_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function km_cmplx_mult4_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("15a798401fafa677"), km_cmplx_mult4_yml_settle, km_cmplx_mult4_yml_final)

# ---- level: km_cs_mult3.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 7e914eb586afdd99
function km_cs_mult3_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # subcell COEFFMUX (kind 3) -> KM_COEFF_MUX3 (subs[1]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # COEFFMUX[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[16] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[6] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[7] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[8] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[9] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[10] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[11] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 9, 0, 18, 0, 8)
        copysg_seg!(nv, sub.netval, 10, 0, 19, 0, 12)
        copysg_seg!(nv, sub.netval, 11, 0, 20, 0, 16)
        copysg_seg!(nv, sub.netval, 12, 0, 21, 0, 20)
        copysg_seg!(nv, sub.netval, 13, 0, 22, 0, 24)
    # model CSA0 (CSA16_A3, mid 23), n=1, ng=3
        # CSA0[1]
        pv[1] = ((nv[18] >>> 0) & 0xff) | (((nv[18] >>> 7) & 0x1) << 8) | (((nv[18] >>> 7) & 0x1) << 9) | (((nv[18] >>> 7) & 0x1) << 10) | (((nv[18] >>> 7) & 0x1) << 11) | (((nv[18] >>> 7) & 0x1) << 12) | (((nv[18] >>> 7) & 0x1) << 13) | (((nv[18] >>> 7) & 0x1) << 14) | (((nv[18] >>> 7) & 0x1) << 15)
        pv[2] = ((nv[19] >>> 0) & 0xfff) | (((nv[19] >>> 11) & 0x1) << 12) | (((nv[19] >>> 11) & 0x1) << 13) | (((nv[19] >>> 11) & 0x1) << 14) | (((nv[19] >>> 11) & 0x1) << 15)
        pv[3] = ((nv[20] >>> 0) & 0xffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 15) & one(UInt64)) << 16
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[2] = (nv[2] & 0xfffffffffffe0000) | (((ov[2] >>> 0) & 0x1ffff) << 0)
        nv[13] = (nv[13] & 0xfffffffffffe0000) | (((ov[1] >>> 0) & 0x1ffff) << 0)
    # model CSA1 (CSA20_A3, mid 23), n=1, ng=3
        # CSA1[1]
        pv[1] = ((nv[13] >>> 0) & 0x1ffff) | (((nv[13] >>> 16) & 0x1) << 17) | (((nv[13] >>> 16) & 0x1) << 18) | (((nv[13] >>> 16) & 0x1) << 19)
        pv[2] = ((nv[2] >>> 0) & 0x1ffff) | (((nv[2] >>> 16) & 0x1) << 17) | (((nv[2] >>> 16) & 0x1) << 18) | (((nv[2] >>> 16) & 0x1) << 19)
        pv[3] = ((nv[21] >>> 0) & 0xfffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[3] = (nv[3] & 0xffffffffffe00000) | (((ov[2] >>> 0) & 0x1fffff) << 0)
        nv[14] = (nv[14] & 0xffffffffffe00000) | (((ov[1] >>> 0) & 0x1fffff) << 0)
    # model CSA2 (CSA24_A3, mid 23), n=1, ng=3
        # CSA2[1]
        pv[1] = ((nv[14] >>> 0) & 0x1fffff) | (((nv[14] >>> 20) & 0x1) << 21) | (((nv[14] >>> 20) & 0x1) << 22) | (((nv[14] >>> 20) & 0x1) << 23)
        pv[2] = ((nv[3] >>> 0) & 0x1fffff) | (((nv[3] >>> 20) & 0x1) << 21) | (((nv[3] >>> 20) & 0x1) << 22) | (((nv[3] >>> 20) & 0x1) << 23)
        pv[3] = ((nv[22] >>> 0) & 0xffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[4] = (nv[4] & 0xfffffffffe000000) | (((ov[2] >>> 0) & 0x1ffffff) << 0)
        nv[15] = (nv[15] & 0xfffffffffe000000) | (((ov[1] >>> 0) & 0x1ffffff) << 0)
    # model CSA3 (CSA24_A2S1E, mid 25), n=1, ng=4
        # CSA3[1]
        pv[1] = ((nv[15] >>> 0) & 0xffffff)
        pv[2] = ((nv[4] >>> 0) & 0xffffff)
        pv[3] = ((nv[9] >>> 0) & 0xffffff)
        pv[4] = ((nv[16] >>> 19) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _r4 = pv[4]
        _cen = (_r4 != 0)
        _cc = (~(_r3 & (_cen ? 0xffffff : zero(UInt64))) & 0xffffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[1] = (nv[1] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[5] = (nv[5] & 0xfffffffffffffffe) | (((ov[2] >>> 24) & 0x1) << 0)
        nv[12] = (nv[12] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[1] >>> 24) & 0x1) << 0)
end
_gen_reg!(FPK("7e914eb586afdd99"), km_cs_mult3_yml)
function km_cs_mult3_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_cs_mult3_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function km_cs_mult3_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("7e914eb586afdd99"), km_cs_mult3_yml_settle, km_cs_mult3_yml_final)

# ---- level: km_coeff_mux3.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 4c638b599797fdd2
function km_coeff_mux3_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # model BUF[18:0] (BUF20_1X1, mid 4), n=19, ng=1
        # BUF[18:0][1]
        pv[1] = ((nv[7] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUF[18:0][2]
        pv[1] = ((nv[7] >>> 1) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # BUF[18:0][3]
        pv[1] = ((nv[7] >>> 2) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # BUF[18:0][4]
        pv[1] = ((nv[7] >>> 3) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # BUF[18:0][5]
        pv[1] = ((nv[7] >>> 4) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # BUF[18:0][6]
        pv[1] = ((nv[7] >>> 5) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # BUF[18:0][7]
        pv[1] = ((nv[7] >>> 6) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # BUF[18:0][8]
        pv[1] = ((nv[7] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # BUF[18:0][9]
        pv[1] = ((nv[7] >>> 8) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # BUF[18:0][10]
        pv[1] = ((nv[7] >>> 9) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # BUF[18:0][11]
        pv[1] = ((nv[7] >>> 10) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # BUF[18:0][12]
        pv[1] = ((nv[7] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # BUF[18:0][13]
        pv[1] = ((nv[7] >>> 12) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # BUF[18:0][14]
        pv[1] = ((nv[7] >>> 13) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # BUF[18:0][15]
        pv[1] = ((nv[7] >>> 14) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # BUF[18:0][16]
        pv[1] = ((nv[7] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # BUF[18:0][17]
        pv[1] = ((nv[7] >>> 16) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # BUF[18:0][18]
        pv[1] = ((nv[7] >>> 17) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # BUF[18:0][19]
        pv[1] = ((nv[7] >>> 18) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
    # model MX0[7:0] (KM_MX_16X1B, mid 8), n=8, ng=17
        # MX0[7:0][1]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX0[7:0][2]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX0[7:0][3]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX0[7:0][4]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX0[7:0][5]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX0[7:0][6]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX0[7:0][7]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX0[7:0][8]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[9] = (nv[9] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
    # model MX1[11:0] (KM_MX_16X1B, mid 8), n=12, ng=17
        # MX1[11:0][1]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX1[11:0][2]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX1[11:0][3]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX1[11:0][4]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX1[11:0][5]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX1[11:0][6]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX1[11:0][7]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX1[11:0][8]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX1[11:0][9]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX1[11:0][10]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX1[11:0][11]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX1[11:0][12]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[10] = (nv[10] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
    # model MX2[15:0] (KM_MX_16X1B, mid 8), n=16, ng=17
        # MX2[15:0][1]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        pv[10] = ((nv[4] >>> 8) & 0x1)
        pv[11] = ((nv[4] >>> 32) & 0x1)
        pv[12] = ((nv[4] >>> 56) & 0x1)
        pv[13] = ((nv[5] >>> 16) & 0x1)
        pv[14] = ((nv[5] >>> 40) & 0x1)
        pv[15] = ((nv[6] >>> 0) & 0x1)
        pv[16] = ((nv[6] >>> 24) & 0x1)
        pv[17] = ((nv[6] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX2[15:0][2]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        pv[10] = ((nv[4] >>> 9) & 0x1)
        pv[11] = ((nv[4] >>> 33) & 0x1)
        pv[12] = ((nv[4] >>> 57) & 0x1)
        pv[13] = ((nv[5] >>> 17) & 0x1)
        pv[14] = ((nv[5] >>> 41) & 0x1)
        pv[15] = ((nv[6] >>> 1) & 0x1)
        pv[16] = ((nv[6] >>> 25) & 0x1)
        pv[17] = ((nv[6] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX2[15:0][3]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        pv[10] = ((nv[4] >>> 10) & 0x1)
        pv[11] = ((nv[4] >>> 34) & 0x1)
        pv[12] = ((nv[4] >>> 58) & 0x1)
        pv[13] = ((nv[5] >>> 18) & 0x1)
        pv[14] = ((nv[5] >>> 42) & 0x1)
        pv[15] = ((nv[6] >>> 2) & 0x1)
        pv[16] = ((nv[6] >>> 26) & 0x1)
        pv[17] = ((nv[6] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX2[15:0][4]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        pv[10] = ((nv[4] >>> 11) & 0x1)
        pv[11] = ((nv[4] >>> 35) & 0x1)
        pv[12] = ((nv[4] >>> 59) & 0x1)
        pv[13] = ((nv[5] >>> 19) & 0x1)
        pv[14] = ((nv[5] >>> 43) & 0x1)
        pv[15] = ((nv[6] >>> 3) & 0x1)
        pv[16] = ((nv[6] >>> 27) & 0x1)
        pv[17] = ((nv[6] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX2[15:0][5]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX2[15:0][6]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX2[15:0][7]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX2[15:0][8]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX2[15:0][9]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX2[15:0][10]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX2[15:0][11]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX2[15:0][12]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # MX2[15:0][13]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX2[15:0][14]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX2[15:0][15]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX2[15:0][16]
        pv[1] = ((nv[8] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
    # model MX3[19:0] (KM_MX_16X1B, mid 8), n=20, ng=17
        # MX3[19:0][1]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 4) & 0x1)
        pv[3] = ((nv[1] >>> 28) & 0x1)
        pv[4] = ((nv[1] >>> 52) & 0x1)
        pv[5] = ((nv[2] >>> 12) & 0x1)
        pv[6] = ((nv[2] >>> 36) & 0x1)
        pv[7] = ((nv[2] >>> 60) & 0x1)
        pv[8] = ((nv[3] >>> 20) & 0x1)
        pv[9] = ((nv[3] >>> 44) & 0x1)
        pv[10] = ((nv[4] >>> 4) & 0x1)
        pv[11] = ((nv[4] >>> 28) & 0x1)
        pv[12] = ((nv[4] >>> 52) & 0x1)
        pv[13] = ((nv[5] >>> 12) & 0x1)
        pv[14] = ((nv[5] >>> 36) & 0x1)
        pv[15] = ((nv[5] >>> 60) & 0x1)
        pv[16] = ((nv[6] >>> 20) & 0x1)
        pv[17] = ((nv[6] >>> 44) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX3[19:0][2]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 5) & 0x1)
        pv[3] = ((nv[1] >>> 29) & 0x1)
        pv[4] = ((nv[1] >>> 53) & 0x1)
        pv[5] = ((nv[2] >>> 13) & 0x1)
        pv[6] = ((nv[2] >>> 37) & 0x1)
        pv[7] = ((nv[2] >>> 61) & 0x1)
        pv[8] = ((nv[3] >>> 21) & 0x1)
        pv[9] = ((nv[3] >>> 45) & 0x1)
        pv[10] = ((nv[4] >>> 5) & 0x1)
        pv[11] = ((nv[4] >>> 29) & 0x1)
        pv[12] = ((nv[4] >>> 53) & 0x1)
        pv[13] = ((nv[5] >>> 13) & 0x1)
        pv[14] = ((nv[5] >>> 37) & 0x1)
        pv[15] = ((nv[5] >>> 61) & 0x1)
        pv[16] = ((nv[6] >>> 21) & 0x1)
        pv[17] = ((nv[6] >>> 45) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX3[19:0][3]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 6) & 0x1)
        pv[3] = ((nv[1] >>> 30) & 0x1)
        pv[4] = ((nv[1] >>> 54) & 0x1)
        pv[5] = ((nv[2] >>> 14) & 0x1)
        pv[6] = ((nv[2] >>> 38) & 0x1)
        pv[7] = ((nv[2] >>> 62) & 0x1)
        pv[8] = ((nv[3] >>> 22) & 0x1)
        pv[9] = ((nv[3] >>> 46) & 0x1)
        pv[10] = ((nv[4] >>> 6) & 0x1)
        pv[11] = ((nv[4] >>> 30) & 0x1)
        pv[12] = ((nv[4] >>> 54) & 0x1)
        pv[13] = ((nv[5] >>> 14) & 0x1)
        pv[14] = ((nv[5] >>> 38) & 0x1)
        pv[15] = ((nv[5] >>> 62) & 0x1)
        pv[16] = ((nv[6] >>> 22) & 0x1)
        pv[17] = ((nv[6] >>> 46) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX3[19:0][4]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 7) & 0x1)
        pv[3] = ((nv[1] >>> 31) & 0x1)
        pv[4] = ((nv[1] >>> 55) & 0x1)
        pv[5] = ((nv[2] >>> 15) & 0x1)
        pv[6] = ((nv[2] >>> 39) & 0x1)
        pv[7] = ((nv[2] >>> 63) & 0x1)
        pv[8] = ((nv[3] >>> 23) & 0x1)
        pv[9] = ((nv[3] >>> 47) & 0x1)
        pv[10] = ((nv[4] >>> 7) & 0x1)
        pv[11] = ((nv[4] >>> 31) & 0x1)
        pv[12] = ((nv[4] >>> 55) & 0x1)
        pv[13] = ((nv[5] >>> 15) & 0x1)
        pv[14] = ((nv[5] >>> 39) & 0x1)
        pv[15] = ((nv[5] >>> 63) & 0x1)
        pv[16] = ((nv[6] >>> 23) & 0x1)
        pv[17] = ((nv[6] >>> 47) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX3[19:0][5]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        pv[10] = ((nv[4] >>> 8) & 0x1)
        pv[11] = ((nv[4] >>> 32) & 0x1)
        pv[12] = ((nv[4] >>> 56) & 0x1)
        pv[13] = ((nv[5] >>> 16) & 0x1)
        pv[14] = ((nv[5] >>> 40) & 0x1)
        pv[15] = ((nv[6] >>> 0) & 0x1)
        pv[16] = ((nv[6] >>> 24) & 0x1)
        pv[17] = ((nv[6] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX3[19:0][6]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        pv[10] = ((nv[4] >>> 9) & 0x1)
        pv[11] = ((nv[4] >>> 33) & 0x1)
        pv[12] = ((nv[4] >>> 57) & 0x1)
        pv[13] = ((nv[5] >>> 17) & 0x1)
        pv[14] = ((nv[5] >>> 41) & 0x1)
        pv[15] = ((nv[6] >>> 1) & 0x1)
        pv[16] = ((nv[6] >>> 25) & 0x1)
        pv[17] = ((nv[6] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX3[19:0][7]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        pv[10] = ((nv[4] >>> 10) & 0x1)
        pv[11] = ((nv[4] >>> 34) & 0x1)
        pv[12] = ((nv[4] >>> 58) & 0x1)
        pv[13] = ((nv[5] >>> 18) & 0x1)
        pv[14] = ((nv[5] >>> 42) & 0x1)
        pv[15] = ((nv[6] >>> 2) & 0x1)
        pv[16] = ((nv[6] >>> 26) & 0x1)
        pv[17] = ((nv[6] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX3[19:0][8]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        pv[10] = ((nv[4] >>> 11) & 0x1)
        pv[11] = ((nv[4] >>> 35) & 0x1)
        pv[12] = ((nv[4] >>> 59) & 0x1)
        pv[13] = ((nv[5] >>> 19) & 0x1)
        pv[14] = ((nv[5] >>> 43) & 0x1)
        pv[15] = ((nv[6] >>> 3) & 0x1)
        pv[16] = ((nv[6] >>> 27) & 0x1)
        pv[17] = ((nv[6] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX3[19:0][9]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX3[19:0][10]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX3[19:0][11]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX3[19:0][12]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # MX3[19:0][13]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX3[19:0][14]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX3[19:0][15]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX3[19:0][16]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # MX3[19:0][17]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # MX3[19:0][18]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # MX3[19:0][19]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # MX3[19:0][20]
        pv[1] = ((nv[8] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
    # model MX4[23:0] (KM_MX_8X1B, mid 8), n=24, ng=9
        # MX4[23:0][1]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 0) & 0x1)
        pv[3] = ((nv[1] >>> 24) & 0x1)
        pv[4] = ((nv[1] >>> 48) & 0x1)
        pv[5] = ((nv[2] >>> 8) & 0x1)
        pv[6] = ((nv[2] >>> 32) & 0x1)
        pv[7] = ((nv[2] >>> 56) & 0x1)
        pv[8] = ((nv[3] >>> 16) & 0x1)
        pv[9] = ((nv[3] >>> 40) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX4[23:0][2]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 1) & 0x1)
        pv[3] = ((nv[1] >>> 25) & 0x1)
        pv[4] = ((nv[1] >>> 49) & 0x1)
        pv[5] = ((nv[2] >>> 9) & 0x1)
        pv[6] = ((nv[2] >>> 33) & 0x1)
        pv[7] = ((nv[2] >>> 57) & 0x1)
        pv[8] = ((nv[3] >>> 17) & 0x1)
        pv[9] = ((nv[3] >>> 41) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX4[23:0][3]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 2) & 0x1)
        pv[3] = ((nv[1] >>> 26) & 0x1)
        pv[4] = ((nv[1] >>> 50) & 0x1)
        pv[5] = ((nv[2] >>> 10) & 0x1)
        pv[6] = ((nv[2] >>> 34) & 0x1)
        pv[7] = ((nv[2] >>> 58) & 0x1)
        pv[8] = ((nv[3] >>> 18) & 0x1)
        pv[9] = ((nv[3] >>> 42) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX4[23:0][4]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 3) & 0x1)
        pv[3] = ((nv[1] >>> 27) & 0x1)
        pv[4] = ((nv[1] >>> 51) & 0x1)
        pv[5] = ((nv[2] >>> 11) & 0x1)
        pv[6] = ((nv[2] >>> 35) & 0x1)
        pv[7] = ((nv[2] >>> 59) & 0x1)
        pv[8] = ((nv[3] >>> 19) & 0x1)
        pv[9] = ((nv[3] >>> 43) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX4[23:0][5]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 4) & 0x1)
        pv[3] = ((nv[1] >>> 28) & 0x1)
        pv[4] = ((nv[1] >>> 52) & 0x1)
        pv[5] = ((nv[2] >>> 12) & 0x1)
        pv[6] = ((nv[2] >>> 36) & 0x1)
        pv[7] = ((nv[2] >>> 60) & 0x1)
        pv[8] = ((nv[3] >>> 20) & 0x1)
        pv[9] = ((nv[3] >>> 44) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX4[23:0][6]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 5) & 0x1)
        pv[3] = ((nv[1] >>> 29) & 0x1)
        pv[4] = ((nv[1] >>> 53) & 0x1)
        pv[5] = ((nv[2] >>> 13) & 0x1)
        pv[6] = ((nv[2] >>> 37) & 0x1)
        pv[7] = ((nv[2] >>> 61) & 0x1)
        pv[8] = ((nv[3] >>> 21) & 0x1)
        pv[9] = ((nv[3] >>> 45) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX4[23:0][7]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 6) & 0x1)
        pv[3] = ((nv[1] >>> 30) & 0x1)
        pv[4] = ((nv[1] >>> 54) & 0x1)
        pv[5] = ((nv[2] >>> 14) & 0x1)
        pv[6] = ((nv[2] >>> 38) & 0x1)
        pv[7] = ((nv[2] >>> 62) & 0x1)
        pv[8] = ((nv[3] >>> 22) & 0x1)
        pv[9] = ((nv[3] >>> 46) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX4[23:0][8]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 7) & 0x1)
        pv[3] = ((nv[1] >>> 31) & 0x1)
        pv[4] = ((nv[1] >>> 55) & 0x1)
        pv[5] = ((nv[2] >>> 15) & 0x1)
        pv[6] = ((nv[2] >>> 39) & 0x1)
        pv[7] = ((nv[2] >>> 63) & 0x1)
        pv[8] = ((nv[3] >>> 23) & 0x1)
        pv[9] = ((nv[3] >>> 47) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX4[23:0][9]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX4[23:0][10]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX4[23:0][11]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX4[23:0][12]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # MX4[23:0][13]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX4[23:0][14]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX4[23:0][15]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX4[23:0][16]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # MX4[23:0][17]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # MX4[23:0][18]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # MX4[23:0][19]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # MX4[23:0][20]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # MX4[23:0][21]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # MX4[23:0][22]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # MX4[23:0][23]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # MX4[23:0][24]
        pv[1] = ((nv[8] >>> 16) & 0x7)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
end
_gen_reg!(FPK("4c638b599797fdd2"), km_coeff_mux3_yml)
function km_coeff_mux3_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_coeff_mux3_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function km_coeff_mux3_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("4c638b599797fdd2"), km_coeff_mux3_yml_settle, km_coeff_mux3_yml_final)

# ---- level: cx_csa2mc2.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint cd90fdf4a25bb87f
function cx_csa2mc2_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # model BUF_S0R19 (BUF4_1X1, mid 4), n=1, ng=1
        # BUF_S0R19[1]
        pv[1] = ((nv[13] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[14] = (nv[14] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_S2R19 (BUF4_1X1, mid 4), n=1, ng=1
        # BUF_S2R19[1]
        pv[1] = ((nv[19] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[20] = (nv[20] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_S0Q19 (BUF4_1X1, mid 4), n=1, ng=1
        # BUF_S0Q19[1]
        pv[1] = ((nv[11] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[12] = (nv[12] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_S2Q19 (BUF4_1X1, mid 4), n=1, ng=1
        # BUF_S2Q19[1]
        pv[1] = ((nv[17] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[18] = (nv[18] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model CSR (CSA20_A2S1, mid 24), n=1, ng=3
        # CSR[1]
        pv[1] = ((nv[13] >>> 2) & 0x3ffff) | (((nv[14] >>> 0) & 0x1) << 18) | (((nv[14] >>> 0) & 0x1) << 19)
        pv[2] = ((nv[16] >>> 0) & 0xfffff)
        pv[3] = ((nv[19] >>> 2) & 0x3ffff) | (((nv[20] >>> 0) & 0x1) << 18) | (((nv[20] >>> 0) & 0x1) << 19)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = (~_r3 & 0xfffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[3] = (nv[3] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[4] = (nv[4] & 0xfffffffffffffffe) | (((ov[2] >>> 20) & 0x1) << 0)
        nv[23] = (nv[23] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
        nv[24] = (nv[24] & 0xfffffffffffffffe) | (((ov[1] >>> 20) & 0x1) << 0)
    # model ADDR (CLA20, mid 26), n=1, ng=3
        # ADDR[1]
        pv[1] = ((nv[23] >>> 0) & 0xfffff)
        pv[2] = ((nv[3] >>> 0) & 0xfffff)
        pv[3] = zero(UInt64)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xfffff)
        ov[2] = ((_t + _r3) >>> 20)
        ov[3] = (_t >>> 20)
        ov[4] = (((_r1 | _r2) == 0xfffff) ? one(UInt64) : zero(UInt64))
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[26] = (nv[26] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # model CSQ (CSA20_A2S1, mid 24), n=1, ng=3
        # CSQ[1]
        pv[1] = ((nv[11] >>> 2) & 0x3ffff) | (((nv[12] >>> 0) & 0x1) << 18) | (((nv[12] >>> 0) & 0x1) << 19)
        pv[2] = ((nv[15] >>> 0) & 0xfffff)
        pv[3] = ((nv[17] >>> 2) & 0x3ffff) | (((nv[18] >>> 0) & 0x1) << 18) | (((nv[18] >>> 0) & 0x1) << 19)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = (~_r3 & 0xfffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[1] = (nv[1] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[2] >>> 20) & 0x1) << 0)
        nv[21] = (nv[21] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[1] >>> 20) & 0x1) << 0)
    # model ADDQ (CLA20, mid 26), n=1, ng=3
        # ADDQ[1]
        pv[1] = ((nv[21] >>> 0) & 0xfffff)
        pv[2] = ((nv[1] >>> 0) & 0xfffff)
        pv[3] = zero(UInt64)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xfffff)
        ov[2] = ((_t + _r3) >>> 20)
        ov[3] = (_t >>> 20)
        ov[4] = (((_r1 | _r2) == 0xfffff) ? one(UInt64) : zero(UInt64))
        nv[5] = (nv[5] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[7] = (nv[7] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[25] = (nv[25] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
end
_gen_reg!(FPK("cd90fdf4a25bb87f"), cx_csa2mc2_yml)
function cx_csa2mc2_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cx_csa2mc2_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cx_csa2mc2_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("cd90fdf4a25bb87f"), cx_csa2mc2_yml_settle, cx_csa2mc2_yml_final)

# ---- level: cx_csadd2.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 5c6d55e0bc134da9
function cx_csadd2_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # model CSR (CSA20_A3, mid 23), n=1, ng=3
        # CSR[1]
        pv[1] = ((nv[12] >>> 0) & 0xfffff)
        pv[2] = ((nv[14] >>> 0) & 0xfffff)
        pv[3] = ((nv[16] >>> 0) & 0xfffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[5] = (nv[5] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[2] >>> 20) & 0x1) << 0)
        nv[21] = (nv[21] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[1] >>> 20) & 0x1) << 0)
    # model ADDR (CLA20, mid 26), n=1, ng=3
        # ADDR[1]
        pv[1] = ((nv[21] >>> 0) & 0xfffff)
        pv[2] = ((nv[5] >>> 0) & 0xfffff)
        pv[3] = zero(UInt64)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xfffff)
        ov[2] = ((_t + _r3) >>> 20)
        ov[3] = (_t >>> 20)
        ov[4] = (((_r1 | _r2) == 0xfffff) ? one(UInt64) : zero(UInt64))
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[18] = (nv[18] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # model CSQ (CSA20_A3, mid 23), n=1, ng=3
        # CSQ[1]
        pv[1] = ((nv[11] >>> 0) & 0xfffff)
        pv[2] = ((nv[13] >>> 0) & 0xfffff)
        pv[3] = ((nv[15] >>> 0) & 0xfffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[3] = (nv[3] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[4] = (nv[4] & 0xfffffffffffffffe) | (((ov[2] >>> 20) & 0x1) << 0)
        nv[19] = (nv[19] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
        nv[20] = (nv[20] & 0xfffffffffffffffe) | (((ov[1] >>> 20) & 0x1) << 0)
    # model ADDQ (CLA20, mid 26), n=1, ng=3
        # ADDQ[1]
        pv[1] = ((nv[19] >>> 0) & 0xfffff)
        pv[2] = ((nv[3] >>> 0) & 0xfffff)
        pv[3] = zero(UInt64)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xfffff)
        ov[2] = ((_t + _r3) >>> 20)
        ov[3] = (_t >>> 20)
        ov[4] = (((_r1 | _r2) == 0xfffff) ? one(UInt64) : zero(UInt64))
        nv[1] = (nv[1] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[7] = (nv[7] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[17] = (nv[17] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
end
_gen_reg!(FPK("5c6d55e0bc134da9"), cx_csadd2_yml)
function cx_csadd2_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cx_csadd2_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cx_csadd2_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("5c6d55e0bc134da9"), cx_csadd2_yml_settle, cx_csadd2_yml_final)

# ---- level: cx_csa2m2.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3.yml)  fingerprint 67074f452c92039b
function cx_csa2m2_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # model CSR (CSA20_A2S1, mid 24), n=1, ng=3
        # CSR[1]
        pv[1] = ((nv[12] >>> 0) & 0xfffff)
        pv[2] = ((nv[14] >>> 0) & 0xfffff)
        pv[3] = ((nv[16] >>> 0) & 0xfffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = (~_r3 & 0xfffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[5] = (nv[5] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[2] >>> 20) & 0x1) << 0)
        nv[21] = (nv[21] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[1] >>> 20) & 0x1) << 0)
    # model ADDR (CLA20, mid 26), n=1, ng=3
        # ADDR[1]
        pv[1] = ((nv[21] >>> 0) & 0xfffff)
        pv[2] = ((nv[5] >>> 0) & 0xfffff)
        pv[3] = zero(UInt64)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xfffff)
        ov[2] = ((_t + _r3) >>> 20)
        ov[3] = (_t >>> 20)
        ov[4] = (((_r1 | _r2) == 0xfffff) ? one(UInt64) : zero(UInt64))
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[18] = (nv[18] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # model CSQ (CSA20_A2S1, mid 24), n=1, ng=3
        # CSQ[1]
        pv[1] = ((nv[11] >>> 0) & 0xfffff)
        pv[2] = ((nv[13] >>> 0) & 0xfffff)
        pv[3] = ((nv[15] >>> 0) & 0xfffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = (~_r3 & 0xfffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 19) & one(UInt64)) << 20
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[3] = (nv[3] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[4] = (nv[4] & 0xfffffffffffffffe) | (((ov[2] >>> 20) & 0x1) << 0)
        nv[19] = (nv[19] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
        nv[20] = (nv[20] & 0xfffffffffffffffe) | (((ov[1] >>> 20) & 0x1) << 0)
    # model ADDQ (CLA20, mid 26), n=1, ng=3
        # ADDQ[1]
        pv[1] = ((nv[19] >>> 0) & 0xfffff)
        pv[2] = ((nv[3] >>> 0) & 0xfffff)
        pv[3] = zero(UInt64)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xfffff)
        ov[2] = ((_t + _r3) >>> 20)
        ov[3] = (_t >>> 20)
        ov[4] = (((_r1 | _r2) == 0xfffff) ? one(UInt64) : zero(UInt64))
        nv[1] = (nv[1] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[7] = (nv[7] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[17] = (nv[17] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
end
_gen_reg!(FPK("67074f452c92039b"), cx_csa2m2_yml)
function cx_csa2m2_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cx_csa2m2_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cx_csa2m2_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("67074f452c92039b"), cx_csa2m2_yml_settle, cx_csa2m2_yml_final)

# ======== /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3e.yml ========

# ---- level: cmplx_fltr3e.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3e.yml)  fingerprint 4a245354e0988302
function cmplx_fltr3e_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # moore FLTR -> CMPLX_FLTR3D (subs[2]), region size 138
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # FLTR[1]
        step_into!(sub, cur, off + 168, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 32, 0, 20, 0, 20)
        copysg_seg!(nv, sub.netval, 34, 0, 21, 0, 20)
        copysg_seg!(nv, sub.netval, 36, 0, 22, 0, 20)
        copysg_seg!(nv, sub.netval, 37, 0, 23, 0, 20)
        copysg_seg!(nv, sub.netval, 38, 0, 24, 0, 20)
        copysg_seg!(nv, sub.netval, 40, 0, 25, 0, 20)
        copysg_seg!(nv, sub.netval, 43, 0, 26, 0, 20)
        copysg_seg!(nv, sub.netval, 45, 0, 27, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell GENR (kind 3) -> KM_COEFF_GEN5 (subs[1]), region size 83
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # GENR[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[18] >>> 0) & 0xfffff)
        pv[2] = ((nv[19] >>> 0) & 0x1)
        pv[3] = ((nv[4] >>> 0) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 11, 0, 12, 0, 64)
        copysg_seg!(nv, sub.netval, 12, 0, 13, 0, 64)
        copysg_seg!(nv, sub.netval, 13, 0, 14, 0, 64)
        copysg_seg!(nv, sub.netval, 14, 0, 15, 0, 64)
        copysg_seg!(nv, sub.netval, 15, 0, 16, 0, 64)
        copysg_seg!(nv, sub.netval, 16, 0, 17, 0, 64)
    # subcell GENQ (kind 3) -> KM_COEFF_GEN5 (subs[1]), region size 83
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # GENQ[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[11] >>> 0) & 0xfffff)
        pv[2] = ((nv[19] >>> 0) & 0x1)
        pv[3] = ((nv[4] >>> 0) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        step_into!(sub, cur, off + 85, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 11, 0, 5, 0, 64)
        copysg_seg!(nv, sub.netval, 12, 0, 6, 0, 64)
        copysg_seg!(nv, sub.netval, 13, 0, 7, 0, 64)
        copysg_seg!(nv, sub.netval, 14, 0, 8, 0, 64)
        copysg_seg!(nv, sub.netval, 15, 0, 9, 0, 64)
        copysg_seg!(nv, sub.netval, 16, 0, 10, 0, 64)
end
_gen_reg!(FPK("4a245354e0988302"), cmplx_fltr3e_yml)
function cmplx_fltr3e_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_fltr3e_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cmplx_fltr3e_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("4a245354e0988302"), cmplx_fltr3e_yml_settle, cmplx_fltr3e_yml_final)

# ---- level: km_coeff_gen5.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3e.yml)  fingerprint e91269aa7c5e15f6
function km_coeff_gen5_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq X2 (SEQ mid 105), n=1, regs at off+2+i
        # X2[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[42] = (nv[42] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[43] = (nv[43] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # seq R1 (SEQ mid 104), n=1, regs at off+3+i
        # R1[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        nv[11] = (nv[11] & 0xffff000000ffffff) | (((ov[1] >>> 0) & 0xffffff) << 24)
    # seq R2 (SEQ mid 104), n=1, regs at off+4+i
        # R2[1]
        _stv = cx.fpres[3] ? cx.forced[3] : nxt[off + 4]
        ov[1] = _stv
        scatter_seg!(nv, 11, 48, 24, 0, ov[1])
    # seq R3 (SEQ mid 104), n=1, regs at off+5+i
        # R3[1]
        _stv = cx.fpres[4] ? cx.forced[4] : nxt[off + 5]
        ov[1] = _stv
        nv[12] = (nv[12] & 0xffffffff000000ff) | (((ov[1] >>> 0) & 0xffffff) << 8)
    # seq R4 (SEQ mid 104), n=1, regs at off+6+i
        # R4[1]
        _stv = cx.fpres[5] ? cx.forced[5] : nxt[off + 6]
        ov[1] = _stv
        nv[12] = (nv[12] & 0xff000000ffffffff) | (((ov[1] >>> 0) & 0xffffff) << 32)
    # seq R5 (SEQ mid 104), n=1, regs at off+7+i
        # R5[1]
        _stv = cx.fpres[6] ? cx.forced[6] : nxt[off + 7]
        ov[1] = _stv
        scatter_seg!(nv, 12, 56, 24, 0, ov[1])
    # seq R6 (SEQ mid 104), n=1, regs at off+8+i
        # R6[1]
        _stv = cx.fpres[7] ? cx.forced[7] : nxt[off + 8]
        ov[1] = _stv
        nv[13] = (nv[13] & 0xffffff000000ffff) | (((ov[1] >>> 0) & 0xffffff) << 16)
    # seq R7 (SEQ mid 104), n=1, regs at off+9+i
        # R7[1]
        _stv = cx.fpres[8] ? cx.forced[8] : nxt[off + 9]
        ov[1] = _stv
        nv[13] = (nv[13] & 0xffffffffff) | (((ov[1] >>> 0) & 0xffffff) << 40)
    # seq R8 (SEQ mid 104), n=1, regs at off+10+i
        # R8[1]
        _stv = cx.fpres[9] ? cx.forced[9] : nxt[off + 10]
        ov[1] = _stv
        nv[14] = (nv[14] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # seq R9 (SEQ mid 104), n=1, regs at off+11+i
        # R9[1]
        _stv = cx.fpres[10] ? cx.forced[10] : nxt[off + 11]
        ov[1] = _stv
        nv[14] = (nv[14] & 0xffff000000ffffff) | (((ov[1] >>> 0) & 0xffffff) << 24)
    # seq R10 (SEQ mid 104), n=1, regs at off+12+i
        # R10[1]
        _stv = cx.fpres[11] ? cx.forced[11] : nxt[off + 12]
        ov[1] = _stv
        scatter_seg!(nv, 14, 48, 24, 0, ov[1])
    # seq R11 (SEQ mid 104), n=1, regs at off+13+i
        # R11[1]
        _stv = cx.fpres[12] ? cx.forced[12] : nxt[off + 13]
        ov[1] = _stv
        nv[15] = (nv[15] & 0xffffffff000000ff) | (((ov[1] >>> 0) & 0xffffff) << 8)
    # seq R12 (SEQ mid 104), n=1, regs at off+14+i
        # R12[1]
        _stv = cx.fpres[13] ? cx.forced[13] : nxt[off + 14]
        ov[1] = _stv
        nv[15] = (nv[15] & 0xff000000ffffffff) | (((ov[1] >>> 0) & 0xffffff) << 32)
    # seq R13 (SEQ mid 104), n=1, regs at off+15+i
        # R13[1]
        _stv = cx.fpres[14] ? cx.forced[14] : nxt[off + 15]
        ov[1] = _stv
        scatter_seg!(nv, 15, 56, 24, 0, ov[1])
    # seq R14 (SEQ mid 104), n=1, regs at off+16+i
        # R14[1]
        _stv = cx.fpres[15] ? cx.forced[15] : nxt[off + 16]
        ov[1] = _stv
        nv[16] = (nv[16] & 0xffffff000000ffff) | (((ov[1] >>> 0) & 0xffffff) << 16)
    # seq R15 (SEQ mid 104), n=1, regs at off+17+i
        # R15[1]
        _stv = cx.fpres[16] ? cx.forced[16] : nxt[off + 17]
        ov[1] = _stv
        nv[16] = (nv[16] & 0xffffffffff) | (((ov[1] >>> 0) & 0xffffff) << 40)
    # model TILO_Z (TI_LO, mid 6), n=1, ng=0
        # TILO_Z[1]
        ov[1] = zero(UInt64)
        nv[44] = (nv[44] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model TIHI_H (TI_HI, mid 7), n=1, ng=0
        # TIHI_H[1]
        ov[1] = one(UInt64)
        nv[24] = (nv[24] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model TILO[23:0] (TI_LO, mid 6), n=24, ng=0
        # TILO[23:0][1]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # TILO[23:0][2]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # TILO[23:0][3]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # TILO[23:0][4]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # TILO[23:0][5]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # TILO[23:0][6]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # TILO[23:0][7]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # TILO[23:0][8]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # TILO[23:0][9]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # TILO[23:0][10]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # TILO[23:0][11]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # TILO[23:0][12]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # TILO[23:0][13]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # TILO[23:0][14]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # TILO[23:0][15]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # TILO[23:0][16]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # TILO[23:0][17]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # TILO[23:0][18]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # TILO[23:0][19]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # TILO[23:0][20]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # TILO[23:0][21]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # TILO[23:0][22]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # TILO[23:0][23]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # TILO[23:0][24]
        ov[1] = zero(UInt64)
        nv[11] = (nv[11] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
    # model INV[23:0] (INV4_1X1, mid 5), n=24, ng=1
        # INV[23:0][1]
        pv[1] = ((nv[10] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # INV[23:0][2]
        pv[1] = ((nv[10] >>> 1) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # INV[23:0][3]
        pv[1] = ((nv[10] >>> 2) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # INV[23:0][4]
        pv[1] = ((nv[10] >>> 3) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # INV[23:0][5]
        pv[1] = ((nv[10] >>> 4) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # INV[23:0][6]
        pv[1] = ((nv[10] >>> 5) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # INV[23:0][7]
        pv[1] = ((nv[10] >>> 6) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # INV[23:0][8]
        pv[1] = ((nv[10] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # INV[23:0][9]
        pv[1] = ((nv[10] >>> 8) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # INV[23:0][10]
        pv[1] = ((nv[10] >>> 9) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # INV[23:0][11]
        pv[1] = ((nv[10] >>> 10) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # INV[23:0][12]
        pv[1] = ((nv[10] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # INV[23:0][13]
        pv[1] = ((nv[10] >>> 12) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # INV[23:0][14]
        pv[1] = ((nv[10] >>> 13) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # INV[23:0][15]
        pv[1] = ((nv[10] >>> 14) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # INV[23:0][16]
        pv[1] = ((nv[10] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # INV[23:0][17]
        pv[1] = ((nv[10] >>> 16) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # INV[23:0][18]
        pv[1] = ((nv[10] >>> 17) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # INV[23:0][19]
        pv[1] = ((nv[10] >>> 18) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # INV[23:0][20]
        pv[1] = ((nv[10] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # INV[23:0][21]
        pv[1] = ((nv[10] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # INV[23:0][22]
        pv[1] = ((nv[10] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # INV[23:0][23]
        pv[1] = ((nv[10] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # INV[23:0][24]
        pv[1] = ((nv[10] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = (~_r1 & one(UInt64))
        nv[26] = (nv[26] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
    # model A3 (CLA24, mid 26), n=1, ng=3
        # A3[1]
        pv[1] = zero(UInt64) | (((nv[10] >>> 0) & 0xfffff) << 1) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[2] = ((nv[10] >>> 0) & 0xfffff) | (((nv[10] >>> 19) & 0x1) << 20) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[3] = ((nv[44] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[20] = (nv[20] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[30] = (nv[30] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[37] = (nv[37] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model A5 (CLA24, mid 26), n=1, ng=3
        # A5[1]
        pv[1] = zero(UInt64) | (zero(UInt64) << 1) | (((nv[10] >>> 0) & 0xfffff) << 2) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[2] = ((nv[10] >>> 0) & 0xfffff) | (((nv[10] >>> 19) & 0x1) << 20) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[3] = ((nv[44] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[21] = (nv[21] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[31] = (nv[31] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[38] = (nv[38] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model A7 (CLA24, mid 26), n=1, ng=3
        # A7[1]
        pv[1] = zero(UInt64) | (zero(UInt64) << 1) | (zero(UInt64) << 2) | (((nv[10] >>> 0) & 0xfffff) << 3) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[2] = ((nv[26] >>> 0) & 0xffffff)
        pv[3] = ((nv[24] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[32] = (nv[32] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[39] = (nv[39] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model A9 (CLA24, mid 26), n=1, ng=3
        # A9[1]
        pv[1] = zero(UInt64) | (zero(UInt64) << 1) | (zero(UInt64) << 2) | (((nv[10] >>> 0) & 0xfffff) << 3) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[2] = ((nv[10] >>> 0) & 0xfffff) | (((nv[10] >>> 19) & 0x1) << 20) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[3] = ((nv[44] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[9] = (nv[9] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[23] = (nv[23] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[33] = (nv[33] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[40] = (nv[40] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model A15 (CLA24, mid 26), n=1, ng=3
        # A15[1]
        pv[1] = zero(UInt64) | (zero(UInt64) << 1) | (zero(UInt64) << 2) | (zero(UInt64) << 3) | (((nv[10] >>> 0) & 0xfffff) << 4)
        pv[2] = ((nv[26] >>> 0) & 0xffffff)
        pv[3] = ((nv[24] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[5] = (nv[5] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[19] = (nv[19] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[29] = (nv[29] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[36] = (nv[36] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model A11 (CLA24, mid 26), n=1, ng=3
        # A11[1]
        pv[1] = zero(UInt64) | (zero(UInt64) << 1) | (zero(UInt64) << 2) | (((nv[10] >>> 0) & 0xfffff) << 3) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[2] = ((nv[37] >>> 0) & 0xffffff)
        pv[3] = ((nv[44] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[3] = (nv[3] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[27] = (nv[27] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[34] = (nv[34] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model A13 (CLA24, mid 26), n=1, ng=3
        # A13[1]
        pv[1] = zero(UInt64) | (zero(UInt64) << 1) | (((nv[37] >>> 0) & 0x3fffff) << 2)
        pv[2] = ((nv[10] >>> 0) & 0xfffff) | (((nv[10] >>> 19) & 0x1) << 20) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
        pv[3] = ((nv[44] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[4] = (nv[4] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[18] = (nv[18] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[28] = (nv[28] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[35] = (nv[35] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model BUFC[3:0] (BUF20_1X1, mid 4), n=4, ng=1
        # BUFC[3:0][1]
        pv[1] = ((nv[43] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUFC[3:0][2]
        pv[1] = ((nv[43] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # BUFC[3:0][3]
        pv[1] = ((nv[43] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # BUFC[3:0][4]
        pv[1] = ((nv[43] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
end
_gen_reg!(FPK("e91269aa7c5e15f6"), km_coeff_gen5_yml)
function km_coeff_gen5_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[12]
    _ic2 = cx.comp.insts[14]
    _ic3 = cx.comp.insts[15]
    _ic4 = cx.comp.insts[16]
    _ic5 = cx.comp.insts[17]
    _ic6 = cx.comp.insts[18]
    _ic7 = cx.comp.insts[19]
    _ic8 = cx.comp.insts[20]
    _ic9 = cx.comp.insts[21]
    _ic10 = cx.comp.insts[22]
    _ic11 = cx.comp.insts[23]
    _ic12 = cx.comp.insts[24]
    _ic13 = cx.comp.insts[25]
    _ic14 = cx.comp.insts[26]
    _ic15 = cx.comp.insts[27]
    _ic16 = cx.comp.insts[28]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_coeff_gen5_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[1] || forced[1] != 0)   # X2[1] clear
            forced[1] = zero(UInt64); fpres[1] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[2] || forced[2] != 0)   # R1[1] clear
            forced[2] = zero(UInt64); fpres[2] = true; changed = true
        end
        if !loaded[2] && cprevf[2] == 1 && ((nv[2] >>> 0) & 0x1) == 0   # R1[1] derived clock fell
            pv[1] = dprevf[5]
            pv[2] = dprevf[6]
            pv[3] = dprevf[7]
            nxt[off + 3] = fire_seq_nxt(104, pv, _ic2.nslot, nxt[off + 3], _ic2.wids)
            loaded[2] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[3] || forced[3] != 0)   # R2[1] clear
            forced[3] = zero(UInt64); fpres[3] = true; changed = true
        end
        if !loaded[3] && cprevf[3] == 1 && ((nv[2] >>> 0) & 0x1) == 0   # R2[1] derived clock fell
            pv[1] = dprevf[8]
            pv[2] = dprevf[9]
            pv[3] = dprevf[10]
            nxt[off + 4] = fire_seq_nxt(104, pv, _ic3.nslot, nxt[off + 4], _ic3.wids)
            loaded[3] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[4] || forced[4] != 0)   # R3[1] clear
            forced[4] = zero(UInt64); fpres[4] = true; changed = true
        end
        if !loaded[4] && cprevf[4] == 1 && ((nv[2] >>> 0) & 0x1) == 0   # R3[1] derived clock fell
            pv[1] = dprevf[11]
            pv[2] = dprevf[12]
            pv[3] = dprevf[13]
            nxt[off + 5] = fire_seq_nxt(104, pv, _ic4.nslot, nxt[off + 5], _ic4.wids)
            loaded[4] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[5] || forced[5] != 0)   # R4[1] clear
            forced[5] = zero(UInt64); fpres[5] = true; changed = true
        end
        if !loaded[5] && cprevf[5] == 1 && ((nv[2] >>> 0) & 0x1) == 0   # R4[1] derived clock fell
            pv[1] = dprevf[14]
            pv[2] = dprevf[15]
            pv[3] = dprevf[16]
            nxt[off + 6] = fire_seq_nxt(104, pv, _ic5.nslot, nxt[off + 6], _ic5.wids)
            loaded[5] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[6] || forced[6] != 0)   # R5[1] clear
            forced[6] = zero(UInt64); fpres[6] = true; changed = true
        end
        if !loaded[6] && cprevf[6] == 1 && ((nv[2] >>> 1) & 0x1) == 0   # R5[1] derived clock fell
            pv[1] = dprevf[17]
            pv[2] = dprevf[18]
            pv[3] = dprevf[19]
            nxt[off + 7] = fire_seq_nxt(104, pv, _ic6.nslot, nxt[off + 7], _ic6.wids)
            loaded[6] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[7] || forced[7] != 0)   # R6[1] clear
            forced[7] = zero(UInt64); fpres[7] = true; changed = true
        end
        if !loaded[7] && cprevf[7] == 1 && ((nv[2] >>> 1) & 0x1) == 0   # R6[1] derived clock fell
            pv[1] = dprevf[20]
            pv[2] = dprevf[21]
            pv[3] = dprevf[22]
            nxt[off + 8] = fire_seq_nxt(104, pv, _ic7.nslot, nxt[off + 8], _ic7.wids)
            loaded[7] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[8] || forced[8] != 0)   # R7[1] clear
            forced[8] = zero(UInt64); fpres[8] = true; changed = true
        end
        if !loaded[8] && cprevf[8] == 1 && ((nv[2] >>> 1) & 0x1) == 0   # R7[1] derived clock fell
            pv[1] = dprevf[23]
            pv[2] = dprevf[24]
            pv[3] = dprevf[25]
            nxt[off + 9] = fire_seq_nxt(104, pv, _ic8.nslot, nxt[off + 9], _ic8.wids)
            loaded[8] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[9] || forced[9] != 0)   # R8[1] clear
            forced[9] = zero(UInt64); fpres[9] = true; changed = true
        end
        if !loaded[9] && cprevf[9] == 1 && ((nv[2] >>> 1) & 0x1) == 0   # R8[1] derived clock fell
            pv[1] = dprevf[26]
            pv[2] = dprevf[27]
            pv[3] = dprevf[28]
            nxt[off + 10] = fire_seq_nxt(104, pv, _ic9.nslot, nxt[off + 10], _ic9.wids)
            loaded[9] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[10] || forced[10] != 0)   # R9[1] clear
            forced[10] = zero(UInt64); fpres[10] = true; changed = true
        end
        if !loaded[10] && cprevf[10] == 1 && ((nv[2] >>> 2) & 0x1) == 0   # R9[1] derived clock fell
            pv[1] = dprevf[29]
            pv[2] = dprevf[30]
            pv[3] = dprevf[31]
            nxt[off + 11] = fire_seq_nxt(104, pv, _ic10.nslot, nxt[off + 11], _ic10.wids)
            loaded[10] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[11] || forced[11] != 0)   # R10[1] clear
            forced[11] = zero(UInt64); fpres[11] = true; changed = true
        end
        if !loaded[11] && cprevf[11] == 1 && ((nv[2] >>> 2) & 0x1) == 0   # R10[1] derived clock fell
            pv[1] = dprevf[32]
            pv[2] = dprevf[33]
            pv[3] = dprevf[34]
            nxt[off + 12] = fire_seq_nxt(104, pv, _ic11.nslot, nxt[off + 12], _ic11.wids)
            loaded[11] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[12] || forced[12] != 0)   # R11[1] clear
            forced[12] = zero(UInt64); fpres[12] = true; changed = true
        end
        if !loaded[12] && cprevf[12] == 1 && ((nv[2] >>> 2) & 0x1) == 0   # R11[1] derived clock fell
            pv[1] = dprevf[35]
            pv[2] = dprevf[36]
            pv[3] = dprevf[37]
            nxt[off + 13] = fire_seq_nxt(104, pv, _ic12.nslot, nxt[off + 13], _ic12.wids)
            loaded[12] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[13] || forced[13] != 0)   # R12[1] clear
            forced[13] = zero(UInt64); fpres[13] = true; changed = true
        end
        if !loaded[13] && cprevf[13] == 1 && ((nv[2] >>> 2) & 0x1) == 0   # R12[1] derived clock fell
            pv[1] = dprevf[38]
            pv[2] = dprevf[39]
            pv[3] = dprevf[40]
            nxt[off + 14] = fire_seq_nxt(104, pv, _ic13.nslot, nxt[off + 14], _ic13.wids)
            loaded[13] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[14] || forced[14] != 0)   # R13[1] clear
            forced[14] = zero(UInt64); fpres[14] = true; changed = true
        end
        if !loaded[14] && cprevf[14] == 1 && ((nv[2] >>> 3) & 0x1) == 0   # R13[1] derived clock fell
            pv[1] = dprevf[41]
            pv[2] = dprevf[42]
            pv[3] = dprevf[43]
            nxt[off + 15] = fire_seq_nxt(104, pv, _ic14.nslot, nxt[off + 15], _ic14.wids)
            loaded[14] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[15] || forced[15] != 0)   # R14[1] clear
            forced[15] = zero(UInt64); fpres[15] = true; changed = true
        end
        if !loaded[15] && cprevf[15] == 1 && ((nv[2] >>> 3) & 0x1) == 0   # R14[1] derived clock fell
            pv[1] = dprevf[44]
            pv[2] = dprevf[45]
            pv[3] = dprevf[46]
            nxt[off + 16] = fire_seq_nxt(104, pv, _ic15.nslot, nxt[off + 16], _ic15.wids)
            loaded[15] = true; changed = true
        end
        if ((nv[25] >>> 0) & 0x1) != 0 && (!fpres[16] || forced[16] != 0)   # R15[1] clear
            forced[16] = zero(UInt64); fpres[16] = true; changed = true
        end
        if !loaded[16] && cprevf[16] == 1 && ((nv[2] >>> 3) & 0x1) == 0   # R15[1] derived clock fell
            pv[1] = dprevf[47]
            pv[2] = dprevf[48]
            pv[3] = dprevf[49]
            nxt[off + 17] = fire_seq_nxt(104, pv, _ic16.nslot, nxt[off + 17], _ic16.wids)
            loaded[16] = true; changed = true
        end
        changed || break
    end
    cprevf[1] = ((nv[1] >>> 0) & 0x1)   # X2[1] frame
    dprevf[1] = ((nv[25] >>> 0) & 0x1)
    dprevf[2] = ((nv[43] >>> 0) & 0x1)
    dprevf[3] = ((nv[41] >>> 0) & 0x1)
    dprevf[4] = ((nv[1] >>> 0) & 0x1)
    cprevf[2] = ((nv[2] >>> 0) & 0x1)   # R1[1] frame
    dprevf[5] = ((nv[25] >>> 0) & 0x1)
    dprevf[6] = ((nv[10] >>> 0) & 0xfffff) | (((nv[10] >>> 19) & 0x1) << 20) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
    dprevf[7] = ((nv[2] >>> 0) & 0x1)
    cprevf[3] = ((nv[2] >>> 0) & 0x1)   # R2[1] frame
    dprevf[8] = ((nv[25] >>> 0) & 0x1)
    dprevf[9] = zero(UInt64) | (((nv[10] >>> 0) & 0xfffff) << 1) | (((nv[10] >>> 19) & 0x1) << 21) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
    dprevf[10] = ((nv[2] >>> 0) & 0x1)
    cprevf[4] = ((nv[2] >>> 0) & 0x1)   # R3[1] frame
    dprevf[11] = ((nv[25] >>> 0) & 0x1)
    dprevf[12] = ((nv[37] >>> 0) & 0xffffff)
    dprevf[13] = ((nv[2] >>> 0) & 0x1)
    cprevf[5] = ((nv[2] >>> 0) & 0x1)   # R4[1] frame
    dprevf[14] = ((nv[25] >>> 0) & 0x1)
    dprevf[15] = zero(UInt64) | (zero(UInt64) << 1) | (((nv[10] >>> 0) & 0xfffff) << 2) | (((nv[10] >>> 19) & 0x1) << 22) | (((nv[10] >>> 19) & 0x1) << 23)
    dprevf[16] = ((nv[2] >>> 0) & 0x1)
    cprevf[6] = ((nv[2] >>> 1) & 0x1)   # R5[1] frame
    dprevf[17] = ((nv[25] >>> 0) & 0x1)
    dprevf[18] = ((nv[38] >>> 0) & 0xffffff)
    dprevf[19] = ((nv[2] >>> 1) & 0x1)
    cprevf[7] = ((nv[2] >>> 1) & 0x1)   # R6[1] frame
    dprevf[20] = ((nv[25] >>> 0) & 0x1)
    dprevf[21] = zero(UInt64) | (((nv[37] >>> 0) & 0x7fffff) << 1)
    dprevf[22] = ((nv[2] >>> 1) & 0x1)
    cprevf[8] = ((nv[2] >>> 1) & 0x1)   # R7[1] frame
    dprevf[23] = ((nv[25] >>> 0) & 0x1)
    dprevf[24] = ((nv[39] >>> 0) & 0xffffff)
    dprevf[25] = ((nv[2] >>> 1) & 0x1)
    cprevf[9] = ((nv[2] >>> 1) & 0x1)   # R8[1] frame
    dprevf[26] = ((nv[25] >>> 0) & 0x1)
    dprevf[27] = zero(UInt64) | (zero(UInt64) << 1) | (zero(UInt64) << 2) | (((nv[10] >>> 0) & 0xfffff) << 3) | (((nv[10] >>> 19) & 0x1) << 23)
    dprevf[28] = ((nv[2] >>> 1) & 0x1)
    cprevf[10] = ((nv[2] >>> 2) & 0x1)   # R9[1] frame
    dprevf[29] = ((nv[25] >>> 0) & 0x1)
    dprevf[30] = ((nv[40] >>> 0) & 0xffffff)
    dprevf[31] = ((nv[2] >>> 2) & 0x1)
    cprevf[11] = ((nv[2] >>> 2) & 0x1)   # R10[1] frame
    dprevf[32] = ((nv[25] >>> 0) & 0x1)
    dprevf[33] = zero(UInt64) | (((nv[38] >>> 0) & 0x7fffff) << 1)
    dprevf[34] = ((nv[2] >>> 2) & 0x1)
    cprevf[12] = ((nv[2] >>> 2) & 0x1)   # R11[1] frame
    dprevf[35] = ((nv[25] >>> 0) & 0x1)
    dprevf[36] = ((nv[34] >>> 0) & 0xffffff)
    dprevf[37] = ((nv[2] >>> 2) & 0x1)
    cprevf[13] = ((nv[2] >>> 2) & 0x1)   # R12[1] frame
    dprevf[38] = ((nv[25] >>> 0) & 0x1)
    dprevf[39] = zero(UInt64) | (zero(UInt64) << 1) | (((nv[37] >>> 0) & 0x3fffff) << 2)
    dprevf[40] = ((nv[2] >>> 2) & 0x1)
    cprevf[14] = ((nv[2] >>> 3) & 0x1)   # R13[1] frame
    dprevf[41] = ((nv[25] >>> 0) & 0x1)
    dprevf[42] = ((nv[35] >>> 0) & 0xffffff)
    dprevf[43] = ((nv[2] >>> 3) & 0x1)
    cprevf[15] = ((nv[2] >>> 3) & 0x1)   # R14[1] frame
    dprevf[44] = ((nv[25] >>> 0) & 0x1)
    dprevf[45] = zero(UInt64) | (((nv[39] >>> 0) & 0x7fffff) << 1)
    dprevf[46] = ((nv[2] >>> 3) & 0x1)
    cprevf[16] = ((nv[2] >>> 3) & 0x1)   # R15[1] frame
    dprevf[47] = ((nv[25] >>> 0) & 0x1)
    dprevf[48] = ((nv[36] >>> 0) & 0xffffff)
    dprevf[49] = ((nv[2] >>> 3) & 0x1)
    return nothing
end
function km_coeff_gen5_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[12]
    _ic2 = cx.comp.insts[14]
    _ic3 = cx.comp.insts[15]
    _ic4 = cx.comp.insts[16]
    _ic5 = cx.comp.insts[17]
    _ic6 = cx.comp.insts[18]
    _ic7 = cx.comp.insts[19]
    _ic8 = cx.comp.insts[20]
    _ic9 = cx.comp.insts[21]
    _ic10 = cx.comp.insts[22]
    _ic11 = cx.comp.insts[23]
    _ic12 = cx.comp.insts[24]
    _ic13 = cx.comp.insts[25]
    _ic14 = cx.comp.insts[26]
    _ic15 = cx.comp.insts[27]
    _ic16 = cx.comp.insts[28]
    # X2[1]
    pv[1] = ((nv[25] >>> 0) & 0x1)
    pv[2] = ((nv[43] >>> 0) & 0x1)
    pv[3] = ((nv[41] >>> 0) & 0x1)
    pv[4] = ((nv[1] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(105, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # R1[1]
    nxt[off + 3] = fpres[2] ? forced[2] : nxt[off + 3]
    nxt[off + 19] = cprevf[2]
    nxt[off + 39] = dprevf[5]
    nxt[off + 40] = dprevf[6]
    nxt[off + 41] = dprevf[7]
    # R2[1]
    nxt[off + 4] = fpres[3] ? forced[3] : nxt[off + 4]
    nxt[off + 20] = cprevf[3]
    nxt[off + 42] = dprevf[8]
    nxt[off + 43] = dprevf[9]
    nxt[off + 44] = dprevf[10]
    # R3[1]
    nxt[off + 5] = fpres[4] ? forced[4] : nxt[off + 5]
    nxt[off + 21] = cprevf[4]
    nxt[off + 45] = dprevf[11]
    nxt[off + 46] = dprevf[12]
    nxt[off + 47] = dprevf[13]
    # R4[1]
    nxt[off + 6] = fpres[5] ? forced[5] : nxt[off + 6]
    nxt[off + 22] = cprevf[5]
    nxt[off + 48] = dprevf[14]
    nxt[off + 49] = dprevf[15]
    nxt[off + 50] = dprevf[16]
    # R5[1]
    nxt[off + 7] = fpres[6] ? forced[6] : nxt[off + 7]
    nxt[off + 23] = cprevf[6]
    nxt[off + 51] = dprevf[17]
    nxt[off + 52] = dprevf[18]
    nxt[off + 53] = dprevf[19]
    # R6[1]
    nxt[off + 8] = fpres[7] ? forced[7] : nxt[off + 8]
    nxt[off + 24] = cprevf[7]
    nxt[off + 54] = dprevf[20]
    nxt[off + 55] = dprevf[21]
    nxt[off + 56] = dprevf[22]
    # R7[1]
    nxt[off + 9] = fpres[8] ? forced[8] : nxt[off + 9]
    nxt[off + 25] = cprevf[8]
    nxt[off + 57] = dprevf[23]
    nxt[off + 58] = dprevf[24]
    nxt[off + 59] = dprevf[25]
    # R8[1]
    nxt[off + 10] = fpres[9] ? forced[9] : nxt[off + 10]
    nxt[off + 26] = cprevf[9]
    nxt[off + 60] = dprevf[26]
    nxt[off + 61] = dprevf[27]
    nxt[off + 62] = dprevf[28]
    # R9[1]
    nxt[off + 11] = fpres[10] ? forced[10] : nxt[off + 11]
    nxt[off + 27] = cprevf[10]
    nxt[off + 63] = dprevf[29]
    nxt[off + 64] = dprevf[30]
    nxt[off + 65] = dprevf[31]
    # R10[1]
    nxt[off + 12] = fpres[11] ? forced[11] : nxt[off + 12]
    nxt[off + 28] = cprevf[11]
    nxt[off + 66] = dprevf[32]
    nxt[off + 67] = dprevf[33]
    nxt[off + 68] = dprevf[34]
    # R11[1]
    nxt[off + 13] = fpres[12] ? forced[12] : nxt[off + 13]
    nxt[off + 29] = cprevf[12]
    nxt[off + 69] = dprevf[35]
    nxt[off + 70] = dprevf[36]
    nxt[off + 71] = dprevf[37]
    # R12[1]
    nxt[off + 14] = fpres[13] ? forced[13] : nxt[off + 14]
    nxt[off + 30] = cprevf[13]
    nxt[off + 72] = dprevf[38]
    nxt[off + 73] = dprevf[39]
    nxt[off + 74] = dprevf[40]
    # R13[1]
    nxt[off + 15] = fpres[14] ? forced[14] : nxt[off + 15]
    nxt[off + 31] = cprevf[14]
    nxt[off + 75] = dprevf[41]
    nxt[off + 76] = dprevf[42]
    nxt[off + 77] = dprevf[43]
    # R14[1]
    nxt[off + 16] = fpres[15] ? forced[15] : nxt[off + 16]
    nxt[off + 32] = cprevf[15]
    nxt[off + 78] = dprevf[44]
    nxt[off + 79] = dprevf[45]
    nxt[off + 80] = dprevf[46]
    # R15[1]
    nxt[off + 17] = fpres[16] ? forced[16] : nxt[off + 17]
    nxt[off + 33] = cprevf[16]
    nxt[off + 81] = dprevf[47]
    nxt[off + 82] = dprevf[48]
    nxt[off + 83] = dprevf[49]
    return nothing
end
_gen_reg_settle!(FPK("e91269aa7c5e15f6"), km_coeff_gen5_yml_settle, km_coeff_gen5_yml_final)

# ---- level: cmplx_fltr3d.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_fltr3e.yml)  fingerprint a9308fbcf61662b0
function cmplx_fltr3d_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # moore CXRG1 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # CXRG1[1]
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 36, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 37, 0, 20)
    # moore RG2 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # RG2[1]
        step_into!(sub, cur, off + 34, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 38, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 40, 0, 19)
        copysg_seg!(nv, sub.netval, 25, 19, 42, 0, 1)
    # moore CXRG3 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # CXRG3[1]
        step_into!(sub, cur, off + 66, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 43, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 45, 0, 20)
    # moore CXRG0 -> CMPLX_REG2 (subs[1]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # CXRG0[1]
        step_into!(sub, cur, off + 98, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 22, 0, 32, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 34, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[9] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model TILO[1:0] (TI_LO, mid 6), n=2, ng=0
        # TILO[1:0][1]
        ov[1] = zero(UInt64)
        nv[57] = (nv[57] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # TILO[1:0][2]
        ov[1] = zero(UInt64)
        nv[57] = (nv[57] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
    # model BUF_8 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_8[1]
        pv[1] = ((nv[45] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[46] = (nv[46] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_9 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_9[1]
        pv[1] = ((nv[43] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[44] = (nv[44] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_11 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_11[1]
        pv[1] = ((nv[38] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[39] = (nv[39] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_12 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_12[1]
        pv[1] = ((nv[32] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[33] = (nv[33] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_13 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_13[1]
        pv[1] = ((nv[34] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[35] = (nv[35] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUF_14 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_14[1]
        pv[1] = ((nv[42] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[40] = (nv[40] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
    # model BUF_10 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_10[1]
        pv[1] = ((nv[40] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[41] = (nv[41] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell CXCS1 (kind 3) -> CX_CSA2MC2 (subs[2]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # CXCS1[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[34] >>> 0) & 0xfffff)
        pv[2] = ((nv[37] >>> 0) & 0xfffff)
        pv[3] = ((nv[40] >>> 0) & 0xfffff)
        pv[4] = ((nv[32] >>> 0) & 0xfffff)
        pv[5] = ((nv[36] >>> 0) & 0xfffff)
        pv[6] = ((nv[38] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 130, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 20)
        copysg_seg!(nv, sub.netval, 3, 0, 6, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 28, 0, 20)
        copysg_seg!(nv, sub.netval, 23, 0, 29, 0, 20)
        copysg_seg!(nv, sub.netval, 25, 0, 49, 0, 20)
        copysg_seg!(nv, sub.netval, 26, 0, 50, 0, 20)
    # subcell CXCS2 (kind 3) -> CX_CSADD2 (subs[3]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # CXCS2[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[29] >>> 0) & 0xfffff)
        pv[2] = ((nv[6] >>> 0) & 0xfffff)
        pv[3] = ((nv[56] >>> 2) & 0x3ffff) | (((nv[57] >>> 0) & 0x3) << 18)
        pv[4] = ((nv[28] >>> 0) & 0xfffff)
        pv[5] = ((nv[5] >>> 0) & 0xfffff)
        pv[6] = ((nv[55] >>> 2) & 0x3ffff) | (((nv[57] >>> 0) & 0x3) << 18)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 132, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 7, 0, 20)
        copysg_seg!(nv, sub.netval, 5, 0, 8, 0, 20)
        copysg_seg!(nv, sub.netval, 17, 0, 51, 0, 20)
        copysg_seg!(nv, sub.netval, 18, 0, 52, 0, 20)
        copysg_seg!(nv, sub.netval, 19, 0, 30, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 31, 0, 20)
    # subcell CXCS3 (kind 3) -> CX_CSA2M2 (subs[4]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[4])
        # CXCS3[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[45] >>> 0) & 0xfffff)
        pv[2] = ((nv[40] >>> 2) & 0x3ffff) | (((nv[41] >>> 0) & 0x1) << 18) | (((nv[41] >>> 0) & 0x1) << 19)
        pv[3] = ((nv[45] >>> 2) & 0x3ffff) | (((nv[46] >>> 0) & 0x1) << 18) | (((nv[46] >>> 0) & 0x1) << 19)
        pv[4] = ((nv[43] >>> 0) & 0xfffff)
        pv[5] = ((nv[38] >>> 2) & 0x3ffff) | (((nv[39] >>> 0) & 0x1) << 18) | (((nv[39] >>> 0) & 0x1) << 19)
        pv[6] = ((nv[43] >>> 2) & 0x3ffff) | (((nv[44] >>> 0) & 0x1) << 18) | (((nv[44] >>> 0) & 0x1) << 19)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 134, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 3, 0, 20)
        copysg_seg!(nv, sub.netval, 5, 0, 4, 0, 20)
        copysg_seg!(nv, sub.netval, 17, 0, 53, 0, 20)
        copysg_seg!(nv, sub.netval, 18, 0, 54, 0, 20)
        copysg_seg!(nv, sub.netval, 19, 0, 26, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 27, 0, 20)
    # subcell CXCS0 (kind 3) -> CX_CSA2M2 (subs[4]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[4])
        # CXCS0[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[56] >>> 2) & 0x3ffff) | (((nv[57] >>> 0) & 0x3) << 18)
        pv[2] = ((nv[34] >>> 0) & 0xfffff)
        pv[3] = ((nv[40] >>> 2) & 0x3ffff) | (((nv[41] >>> 0) & 0x1) << 18) | (((nv[41] >>> 0) & 0x1) << 19)
        pv[4] = ((nv[55] >>> 2) & 0x3ffff) | (((nv[57] >>> 0) & 0x3) << 18)
        pv[5] = ((nv[32] >>> 0) & 0xfffff)
        pv[6] = ((nv[38] >>> 2) & 0x3ffff) | (((nv[39] >>> 0) & 0x1) << 18) | (((nv[39] >>> 0) & 0x1) << 19)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        lim[4] = pv[4]
        lim[5] = pv[5]
        lim[6] = pv[6]
        step_into!(sub, cur, off + 136, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 3, 0, 1, 0, 20)
        copysg_seg!(nv, sub.netval, 5, 0, 2, 0, 20)
        copysg_seg!(nv, sub.netval, 17, 0, 47, 0, 20)
        copysg_seg!(nv, sub.netval, 18, 0, 48, 0, 20)
        copysg_seg!(nv, sub.netval, 19, 0, 24, 0, 20)
        copysg_seg!(nv, sub.netval, 21, 0, 25, 0, 20)
end
_gen_reg!(FPK("a9308fbcf61662b0"), cmplx_fltr3d_yml)
function cmplx_fltr3d_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_fltr3d_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cmplx_fltr3d_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("a9308fbcf61662b0"), cmplx_fltr3d_yml_settle, cmplx_fltr3d_yml_final)

# ======== /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_rsntr1.yml ========

# ---- level: cmplx_rsntr1.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_rsntr1.yml)  fingerprint 70d648375c4bd792
function cmplx_rsntr1_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # moore LR -> KM_LRG20 (subs[1]), region size 122
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # LR[1]
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 7, 0, 21, 0, 20)
        copysg_seg!(nv, sub.netval, 8, 0, 20, 0, 20)
    # moore LQ -> KM_LRG20 (subs[1]), region size 122
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # LQ[1]
        step_into!(sub, cur, off + 124, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 7, 0, 12, 0, 20)
        copysg_seg!(nv, sub.netval, 8, 0, 11, 0, 20)
    # moore RSNTR_CORE -> CMPLX_REG3 (subs[3]), region size 32
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # RSNTR_CORE[1]
        step_into!(sub, cur, off + 520, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 23, 0, 25, 0, 20)
        copysg_seg!(nv, sub.netval, 27, 0, 27, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell GENR (kind 3) -> KM_COEFF_GEN6 (subs[2]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # GENR[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[2] >>> 0) & 0x1)
        pv[2] = ((nv[20] >>> 0) & 0xfffff)
        pv[3] = ((nv[4] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 246, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 14, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 15, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 16, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 17, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 18, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 19, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 24, 0, 1)
    # subcell GENQ (kind 3) -> KM_COEFF_GEN6 (subs[2]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # GENQ[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[2] >>> 0) & 0x1)
        pv[2] = ((nv[11] >>> 0) & 0xfffff)
        pv[3] = ((nv[4] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 383, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 6, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 7, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 8, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 9, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 10, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 23, 0, 1)
end
_gen_reg!(FPK("70d648375c4bd792"), cmplx_rsntr1_yml)
function cmplx_rsntr1_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_rsntr1_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function cmplx_rsntr1_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("70d648375c4bd792"), cmplx_rsntr1_yml_settle, cmplx_rsntr1_yml_final)

# ---- level: km_lrg20.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_rsntr1.yml)  fingerprint 28e033f28c4faf8d
function km_lrg20_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq LR_19 (SEQ mid 109), n=1, regs at off+2+i
        # LR_19[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffff7ffff) | (((ov[2] >>> 0) & 0x1) << 19)
        nv[8] = (nv[8] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
    # seq LR_18 (SEQ mid 109), n=1, regs at off+3+i
        # LR_18[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffbffff) | (((ov[2] >>> 0) & 0x1) << 18)
        nv[8] = (nv[8] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
    # seq LR_17 (SEQ mid 109), n=1, regs at off+4+i
        # LR_17[1]
        _stv = cx.fpres[3] ? cx.forced[3] : nxt[off + 4]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffdffff) | (((ov[2] >>> 0) & 0x1) << 17)
        nv[8] = (nv[8] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
    # seq LR_16 (SEQ mid 109), n=1, regs at off+5+i
        # LR_16[1]
        _stv = cx.fpres[4] ? cx.forced[4] : nxt[off + 5]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffeffff) | (((ov[2] >>> 0) & 0x1) << 16)
        nv[8] = (nv[8] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
    # seq LR_15 (SEQ mid 109), n=1, regs at off+6+i
        # LR_15[1]
        _stv = cx.fpres[5] ? cx.forced[5] : nxt[off + 6]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffff7fff) | (((ov[2] >>> 0) & 0x1) << 15)
        nv[8] = (nv[8] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
    # seq LR_14 (SEQ mid 109), n=1, regs at off+7+i
        # LR_14[1]
        _stv = cx.fpres[6] ? cx.forced[6] : nxt[off + 7]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffbfff) | (((ov[2] >>> 0) & 0x1) << 14)
        nv[8] = (nv[8] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
    # seq LR_13 (SEQ mid 109), n=1, regs at off+8+i
        # LR_13[1]
        _stv = cx.fpres[7] ? cx.forced[7] : nxt[off + 8]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffdfff) | (((ov[2] >>> 0) & 0x1) << 13)
        nv[8] = (nv[8] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
    # seq LR_12 (SEQ mid 109), n=1, regs at off+9+i
        # LR_12[1]
        _stv = cx.fpres[8] ? cx.forced[8] : nxt[off + 9]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffefff) | (((ov[2] >>> 0) & 0x1) << 12)
        nv[8] = (nv[8] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
    # seq LR_11 (SEQ mid 109), n=1, regs at off+10+i
        # LR_11[1]
        _stv = cx.fpres[9] ? cx.forced[9] : nxt[off + 10]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffff7ff) | (((ov[2] >>> 0) & 0x1) << 11)
        nv[8] = (nv[8] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
    # seq LR_10 (SEQ mid 109), n=1, regs at off+11+i
        # LR_10[1]
        _stv = cx.fpres[10] ? cx.forced[10] : nxt[off + 11]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffbff) | (((ov[2] >>> 0) & 0x1) << 10)
        nv[8] = (nv[8] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
    # seq LR_9 (SEQ mid 109), n=1, regs at off+12+i
        # LR_9[1]
        _stv = cx.fpres[11] ? cx.forced[11] : nxt[off + 12]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffdff) | (((ov[2] >>> 0) & 0x1) << 9)
        nv[8] = (nv[8] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
    # seq LR_8 (SEQ mid 109), n=1, regs at off+13+i
        # LR_8[1]
        _stv = cx.fpres[12] ? cx.forced[12] : nxt[off + 13]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffeff) | (((ov[2] >>> 0) & 0x1) << 8)
        nv[8] = (nv[8] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
    # seq LR_7 (SEQ mid 109), n=1, regs at off+14+i
        # LR_7[1]
        _stv = cx.fpres[13] ? cx.forced[13] : nxt[off + 14]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffff7f) | (((ov[2] >>> 0) & 0x1) << 7)
        nv[8] = (nv[8] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
    # seq LR_6 (SEQ mid 109), n=1, regs at off+15+i
        # LR_6[1]
        _stv = cx.fpres[14] ? cx.forced[14] : nxt[off + 15]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffffbf) | (((ov[2] >>> 0) & 0x1) << 6)
        nv[8] = (nv[8] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
    # seq LR_5 (SEQ mid 109), n=1, regs at off+16+i
        # LR_5[1]
        _stv = cx.fpres[15] ? cx.forced[15] : nxt[off + 16]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffffdf) | (((ov[2] >>> 0) & 0x1) << 5)
        nv[8] = (nv[8] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
    # seq LR_4 (SEQ mid 109), n=1, regs at off+17+i
        # LR_4[1]
        _stv = cx.fpres[16] ? cx.forced[16] : nxt[off + 17]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xffffffffffffffef) | (((ov[2] >>> 0) & 0x1) << 4)
        nv[8] = (nv[8] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
    # seq LR_3 (SEQ mid 109), n=1, regs at off+18+i
        # LR_3[1]
        _stv = cx.fpres[17] ? cx.forced[17] : nxt[off + 18]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffff7) | (((ov[2] >>> 0) & 0x1) << 3)
        nv[8] = (nv[8] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
    # seq LR_2 (SEQ mid 109), n=1, regs at off+19+i
        # LR_2[1]
        _stv = cx.fpres[18] ? cx.forced[18] : nxt[off + 19]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffffb) | (((ov[2] >>> 0) & 0x1) << 2)
        nv[8] = (nv[8] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
    # seq LR_1 (SEQ mid 109), n=1, regs at off+20+i
        # LR_1[1]
        _stv = cx.fpres[19] ? cx.forced[19] : nxt[off + 20]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffffd) | (((ov[2] >>> 0) & 0x1) << 1)
        nv[8] = (nv[8] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
    # seq LR_0 (SEQ mid 109), n=1, regs at off+21+i
        # LR_0[1]
        _stv = cx.fpres[20] ? cx.forced[20] : nxt[off + 21]
        ov[1] = _stv
        ov[2] = (~_stv & one(UInt64))
        nv[7] = (nv[7] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model CKBFR1 (BUF20_1X1, mid 4), n=1, ng=1
        # CKBFR1[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model CKBFR2 (BUF20_1X1, mid 4), n=1, ng=1
        # CKBFR2[1]
        pv[1] = ((nv[5] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
end
_gen_reg!(FPK("28e033f28c4faf8d"), km_lrg20_yml)
function km_lrg20_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[3]
    _ic2 = cx.comp.insts[4]
    _ic3 = cx.comp.insts[5]
    _ic4 = cx.comp.insts[6]
    _ic5 = cx.comp.insts[7]
    _ic6 = cx.comp.insts[8]
    _ic7 = cx.comp.insts[9]
    _ic8 = cx.comp.insts[10]
    _ic9 = cx.comp.insts[11]
    _ic10 = cx.comp.insts[12]
    _ic11 = cx.comp.insts[13]
    _ic12 = cx.comp.insts[14]
    _ic13 = cx.comp.insts[15]
    _ic14 = cx.comp.insts[16]
    _ic15 = cx.comp.insts[17]
    _ic16 = cx.comp.insts[18]
    _ic17 = cx.comp.insts[19]
    _ic18 = cx.comp.insts[20]
    _ic19 = cx.comp.insts[21]
    _ic20 = cx.comp.insts[22]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_lrg20_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_19[1] async load
            _lv = ((nv[3] >>> 19) & 0x1)
            if !fpres[1] || forced[1] != _lv
                forced[1] = _lv; fpres[1] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_18[1] async load
            _lv = ((nv[3] >>> 18) & 0x1)
            if !fpres[2] || forced[2] != _lv
                forced[2] = _lv; fpres[2] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_17[1] async load
            _lv = ((nv[3] >>> 17) & 0x1)
            if !fpres[3] || forced[3] != _lv
                forced[3] = _lv; fpres[3] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_16[1] async load
            _lv = ((nv[3] >>> 16) & 0x1)
            if !fpres[4] || forced[4] != _lv
                forced[4] = _lv; fpres[4] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_15[1] async load
            _lv = ((nv[3] >>> 15) & 0x1)
            if !fpres[5] || forced[5] != _lv
                forced[5] = _lv; fpres[5] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_14[1] async load
            _lv = ((nv[3] >>> 14) & 0x1)
            if !fpres[6] || forced[6] != _lv
                forced[6] = _lv; fpres[6] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_13[1] async load
            _lv = ((nv[3] >>> 13) & 0x1)
            if !fpres[7] || forced[7] != _lv
                forced[7] = _lv; fpres[7] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_12[1] async load
            _lv = ((nv[3] >>> 12) & 0x1)
            if !fpres[8] || forced[8] != _lv
                forced[8] = _lv; fpres[8] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_11[1] async load
            _lv = ((nv[3] >>> 11) & 0x1)
            if !fpres[9] || forced[9] != _lv
                forced[9] = _lv; fpres[9] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_10[1] async load
            _lv = ((nv[3] >>> 10) & 0x1)
            if !fpres[10] || forced[10] != _lv
                forced[10] = _lv; fpres[10] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_9[1] async load
            _lv = ((nv[3] >>> 9) & 0x1)
            if !fpres[11] || forced[11] != _lv
                forced[11] = _lv; fpres[11] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_8[1] async load
            _lv = ((nv[3] >>> 8) & 0x1)
            if !fpres[12] || forced[12] != _lv
                forced[12] = _lv; fpres[12] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_7[1] async load
            _lv = ((nv[3] >>> 7) & 0x1)
            if !fpres[13] || forced[13] != _lv
                forced[13] = _lv; fpres[13] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_6[1] async load
            _lv = ((nv[3] >>> 6) & 0x1)
            if !fpres[14] || forced[14] != _lv
                forced[14] = _lv; fpres[14] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_5[1] async load
            _lv = ((nv[3] >>> 5) & 0x1)
            if !fpres[15] || forced[15] != _lv
                forced[15] = _lv; fpres[15] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_4[1] async load
            _lv = ((nv[3] >>> 4) & 0x1)
            if !fpres[16] || forced[16] != _lv
                forced[16] = _lv; fpres[16] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_3[1] async load
            _lv = ((nv[3] >>> 3) & 0x1)
            if !fpres[17] || forced[17] != _lv
                forced[17] = _lv; fpres[17] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_2[1] async load
            _lv = ((nv[3] >>> 2) & 0x1)
            if !fpres[18] || forced[18] != _lv
                forced[18] = _lv; fpres[18] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_1[1] async load
            _lv = ((nv[3] >>> 1) & 0x1)
            if !fpres[19] || forced[19] != _lv
                forced[19] = _lv; fpres[19] = true; changed = true
            end
        end
        if ((nv[4] >>> 0) & 0x1) != 0   # LR_0[1] async load
            _lv = ((nv[3] >>> 0) & 0x1)
            if !fpres[20] || forced[20] != _lv
                forced[20] = _lv; fpres[20] = true; changed = true
            end
        end
        changed || break
    end
    cprevf[1] = ((nv[2] >>> 0) & 0x1)   # LR_19[1] frame
    dprevf[1] = ((nv[4] >>> 0) & 0x1)
    dprevf[2] = ((nv[6] >>> 0) & 0x1)
    dprevf[3] = ((nv[3] >>> 19) & 0x1)
    dprevf[4] = ((nv[2] >>> 0) & 0x1)
    cprevf[2] = ((nv[2] >>> 0) & 0x1)   # LR_18[1] frame
    dprevf[5] = ((nv[4] >>> 0) & 0x1)
    dprevf[6] = ((nv[6] >>> 0) & 0x1)
    dprevf[7] = ((nv[3] >>> 18) & 0x1)
    dprevf[8] = ((nv[2] >>> 0) & 0x1)
    cprevf[3] = ((nv[2] >>> 0) & 0x1)   # LR_17[1] frame
    dprevf[9] = ((nv[4] >>> 0) & 0x1)
    dprevf[10] = ((nv[6] >>> 0) & 0x1)
    dprevf[11] = ((nv[3] >>> 17) & 0x1)
    dprevf[12] = ((nv[2] >>> 0) & 0x1)
    cprevf[4] = ((nv[2] >>> 0) & 0x1)   # LR_16[1] frame
    dprevf[13] = ((nv[4] >>> 0) & 0x1)
    dprevf[14] = ((nv[6] >>> 0) & 0x1)
    dprevf[15] = ((nv[3] >>> 16) & 0x1)
    dprevf[16] = ((nv[2] >>> 0) & 0x1)
    cprevf[5] = ((nv[2] >>> 0) & 0x1)   # LR_15[1] frame
    dprevf[17] = ((nv[4] >>> 0) & 0x1)
    dprevf[18] = ((nv[6] >>> 0) & 0x1)
    dprevf[19] = ((nv[3] >>> 15) & 0x1)
    dprevf[20] = ((nv[2] >>> 0) & 0x1)
    cprevf[6] = ((nv[2] >>> 0) & 0x1)   # LR_14[1] frame
    dprevf[21] = ((nv[4] >>> 0) & 0x1)
    dprevf[22] = ((nv[6] >>> 0) & 0x1)
    dprevf[23] = ((nv[3] >>> 14) & 0x1)
    dprevf[24] = ((nv[2] >>> 0) & 0x1)
    cprevf[7] = ((nv[2] >>> 0) & 0x1)   # LR_13[1] frame
    dprevf[25] = ((nv[4] >>> 0) & 0x1)
    dprevf[26] = ((nv[6] >>> 0) & 0x1)
    dprevf[27] = ((nv[3] >>> 13) & 0x1)
    dprevf[28] = ((nv[2] >>> 0) & 0x1)
    cprevf[8] = ((nv[2] >>> 0) & 0x1)   # LR_12[1] frame
    dprevf[29] = ((nv[4] >>> 0) & 0x1)
    dprevf[30] = ((nv[6] >>> 0) & 0x1)
    dprevf[31] = ((nv[3] >>> 12) & 0x1)
    dprevf[32] = ((nv[2] >>> 0) & 0x1)
    cprevf[9] = ((nv[2] >>> 0) & 0x1)   # LR_11[1] frame
    dprevf[33] = ((nv[4] >>> 0) & 0x1)
    dprevf[34] = ((nv[6] >>> 0) & 0x1)
    dprevf[35] = ((nv[3] >>> 11) & 0x1)
    dprevf[36] = ((nv[2] >>> 0) & 0x1)
    cprevf[10] = ((nv[2] >>> 0) & 0x1)   # LR_10[1] frame
    dprevf[37] = ((nv[4] >>> 0) & 0x1)
    dprevf[38] = ((nv[6] >>> 0) & 0x1)
    dprevf[39] = ((nv[3] >>> 10) & 0x1)
    dprevf[40] = ((nv[2] >>> 0) & 0x1)
    cprevf[11] = ((nv[2] >>> 0) & 0x1)   # LR_9[1] frame
    dprevf[41] = ((nv[4] >>> 0) & 0x1)
    dprevf[42] = ((nv[6] >>> 0) & 0x1)
    dprevf[43] = ((nv[3] >>> 9) & 0x1)
    dprevf[44] = ((nv[2] >>> 0) & 0x1)
    cprevf[12] = ((nv[2] >>> 0) & 0x1)   # LR_8[1] frame
    dprevf[45] = ((nv[4] >>> 0) & 0x1)
    dprevf[46] = ((nv[6] >>> 0) & 0x1)
    dprevf[47] = ((nv[3] >>> 8) & 0x1)
    dprevf[48] = ((nv[2] >>> 0) & 0x1)
    cprevf[13] = ((nv[2] >>> 0) & 0x1)   # LR_7[1] frame
    dprevf[49] = ((nv[4] >>> 0) & 0x1)
    dprevf[50] = ((nv[6] >>> 0) & 0x1)
    dprevf[51] = ((nv[3] >>> 7) & 0x1)
    dprevf[52] = ((nv[2] >>> 0) & 0x1)
    cprevf[14] = ((nv[2] >>> 0) & 0x1)   # LR_6[1] frame
    dprevf[53] = ((nv[4] >>> 0) & 0x1)
    dprevf[54] = ((nv[6] >>> 0) & 0x1)
    dprevf[55] = ((nv[3] >>> 6) & 0x1)
    dprevf[56] = ((nv[2] >>> 0) & 0x1)
    cprevf[15] = ((nv[2] >>> 0) & 0x1)   # LR_5[1] frame
    dprevf[57] = ((nv[4] >>> 0) & 0x1)
    dprevf[58] = ((nv[6] >>> 0) & 0x1)
    dprevf[59] = ((nv[3] >>> 5) & 0x1)
    dprevf[60] = ((nv[2] >>> 0) & 0x1)
    cprevf[16] = ((nv[2] >>> 0) & 0x1)   # LR_4[1] frame
    dprevf[61] = ((nv[4] >>> 0) & 0x1)
    dprevf[62] = ((nv[6] >>> 0) & 0x1)
    dprevf[63] = ((nv[3] >>> 4) & 0x1)
    dprevf[64] = ((nv[2] >>> 0) & 0x1)
    cprevf[17] = ((nv[2] >>> 0) & 0x1)   # LR_3[1] frame
    dprevf[65] = ((nv[4] >>> 0) & 0x1)
    dprevf[66] = ((nv[6] >>> 0) & 0x1)
    dprevf[67] = ((nv[3] >>> 3) & 0x1)
    dprevf[68] = ((nv[2] >>> 0) & 0x1)
    cprevf[18] = ((nv[2] >>> 0) & 0x1)   # LR_2[1] frame
    dprevf[69] = ((nv[4] >>> 0) & 0x1)
    dprevf[70] = ((nv[6] >>> 0) & 0x1)
    dprevf[71] = ((nv[3] >>> 2) & 0x1)
    dprevf[72] = ((nv[2] >>> 0) & 0x1)
    cprevf[19] = ((nv[2] >>> 0) & 0x1)   # LR_1[1] frame
    dprevf[73] = ((nv[4] >>> 0) & 0x1)
    dprevf[74] = ((nv[6] >>> 0) & 0x1)
    dprevf[75] = ((nv[3] >>> 1) & 0x1)
    dprevf[76] = ((nv[2] >>> 0) & 0x1)
    cprevf[20] = ((nv[2] >>> 0) & 0x1)   # LR_0[1] frame
    dprevf[77] = ((nv[4] >>> 0) & 0x1)
    dprevf[78] = ((nv[6] >>> 0) & 0x1)
    dprevf[79] = ((nv[3] >>> 0) & 0x1)
    dprevf[80] = ((nv[2] >>> 0) & 0x1)
    return nothing
end
function km_lrg20_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[3]
    _ic2 = cx.comp.insts[4]
    _ic3 = cx.comp.insts[5]
    _ic4 = cx.comp.insts[6]
    _ic5 = cx.comp.insts[7]
    _ic6 = cx.comp.insts[8]
    _ic7 = cx.comp.insts[9]
    _ic8 = cx.comp.insts[10]
    _ic9 = cx.comp.insts[11]
    _ic10 = cx.comp.insts[12]
    _ic11 = cx.comp.insts[13]
    _ic12 = cx.comp.insts[14]
    _ic13 = cx.comp.insts[15]
    _ic14 = cx.comp.insts[16]
    _ic15 = cx.comp.insts[17]
    _ic16 = cx.comp.insts[18]
    _ic17 = cx.comp.insts[19]
    _ic18 = cx.comp.insts[20]
    _ic19 = cx.comp.insts[21]
    _ic20 = cx.comp.insts[22]
    # LR_19[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 19) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(109, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # LR_18[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 18) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 3] = fire_seq_nxt(109, pv, _ic2.nslot, fpres[2] ? forced[2] : nxt[off + 3], _ic2.wids)
    # LR_17[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 17) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 4] = fire_seq_nxt(109, pv, _ic3.nslot, fpres[3] ? forced[3] : nxt[off + 4], _ic3.wids)
    # LR_16[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 16) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 5] = fire_seq_nxt(109, pv, _ic4.nslot, fpres[4] ? forced[4] : nxt[off + 5], _ic4.wids)
    # LR_15[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 15) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 6] = fire_seq_nxt(109, pv, _ic5.nslot, fpres[5] ? forced[5] : nxt[off + 6], _ic5.wids)
    # LR_14[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 14) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 7] = fire_seq_nxt(109, pv, _ic6.nslot, fpres[6] ? forced[6] : nxt[off + 7], _ic6.wids)
    # LR_13[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 13) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 8] = fire_seq_nxt(109, pv, _ic7.nslot, fpres[7] ? forced[7] : nxt[off + 8], _ic7.wids)
    # LR_12[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 12) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 9] = fire_seq_nxt(109, pv, _ic8.nslot, fpres[8] ? forced[8] : nxt[off + 9], _ic8.wids)
    # LR_11[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 11) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 10] = fire_seq_nxt(109, pv, _ic9.nslot, fpres[9] ? forced[9] : nxt[off + 10], _ic9.wids)
    # LR_10[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 10) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 11] = fire_seq_nxt(109, pv, _ic10.nslot, fpres[10] ? forced[10] : nxt[off + 11], _ic10.wids)
    # LR_9[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 9) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 12] = fire_seq_nxt(109, pv, _ic11.nslot, fpres[11] ? forced[11] : nxt[off + 12], _ic11.wids)
    # LR_8[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 8) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 13] = fire_seq_nxt(109, pv, _ic12.nslot, fpres[12] ? forced[12] : nxt[off + 13], _ic12.wids)
    # LR_7[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 7) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 14] = fire_seq_nxt(109, pv, _ic13.nslot, fpres[13] ? forced[13] : nxt[off + 14], _ic13.wids)
    # LR_6[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 6) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 15] = fire_seq_nxt(109, pv, _ic14.nslot, fpres[14] ? forced[14] : nxt[off + 15], _ic14.wids)
    # LR_5[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 5) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 16] = fire_seq_nxt(109, pv, _ic15.nslot, fpres[15] ? forced[15] : nxt[off + 16], _ic15.wids)
    # LR_4[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 4) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 17] = fire_seq_nxt(109, pv, _ic16.nslot, fpres[16] ? forced[16] : nxt[off + 17], _ic16.wids)
    # LR_3[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 3) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 18] = fire_seq_nxt(109, pv, _ic17.nslot, fpres[17] ? forced[17] : nxt[off + 18], _ic17.wids)
    # LR_2[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 2) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 19] = fire_seq_nxt(109, pv, _ic18.nslot, fpres[18] ? forced[18] : nxt[off + 19], _ic18.wids)
    # LR_1[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 1) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 20] = fire_seq_nxt(109, pv, _ic19.nslot, fpres[19] ? forced[19] : nxt[off + 20], _ic19.wids)
    # LR_0[1]
    pv[1] = ((nv[4] >>> 0) & 0x1)
    pv[2] = ((nv[6] >>> 0) & 0x1)
    pv[3] = ((nv[3] >>> 0) & 0x1)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 21] = fire_seq_nxt(109, pv, _ic20.nslot, fpres[20] ? forced[20] : nxt[off + 21], _ic20.wids)
    return nothing
end
_gen_reg_settle!(FPK("28e033f28c4faf8d"), km_lrg20_yml_settle, km_lrg20_yml_final)

# ---- level: cmplx_reg3.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/cmplx_rsntr1.yml)  fingerprint 339c05ee0072b6c3
function cmplx_reg3_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq REGR (SEQ mid 103), n=1, regs at off+2+i
        # REGR[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[26] = (nv[26] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[27] = (nv[27] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # seq REGQ (SEQ mid 103), n=1, regs at off+3+i
        # REGQ[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[22] = (nv[22] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[23] = (nv[23] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # model BUFC (BUF20_1X1, mid 4), n=1, ng=1
        # BUFC[1]
        pv[1] = ((nv[1] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell MLT (kind 3) -> KM_CMPLX_MULT4 (subs[1]), region size 18
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # MLT[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[24] >>> 0) & 0xfffff)
        pv[2] = ((nv[20] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        lim[2] = pv[2]
        scatterbits_seg!(lim, 3, 0, 64, ((nv[14] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[15] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[16] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[17] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[18] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 8, 0, 64, ((nv[19] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 9, 0, 64, ((nv[8] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 10, 0, 64, ((nv[9] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 11, 0, 64, ((nv[10] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 12, 0, 64, ((nv[11] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 13, 0, 64, ((nv[12] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 14, 0, 64, ((nv[13] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 14, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 13, 0, 4, 0, 24)
        copysg_seg!(nv, sub.netval, 14, 0, 5, 0, 24)
        copysg_seg!(nv, sub.netval, 15, 0, 6, 0, 1)
        copysg_seg!(nv, sub.netval, 16, 0, 7, 0, 1)
end
_gen_reg!(FPK("339c05ee0072b6c3"), cmplx_reg3_yml)
function cmplx_reg3_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[3]
    _ic2 = cx.comp.insts[4]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        cmplx_reg3_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[3] >>> 0) & 0x1) != 0   # REGR[1] async load
            _lv = ((nv[25] >>> 0) & 0xfffff)
            if !fpres[1] || forced[1] != _lv
                forced[1] = _lv; fpres[1] = true; changed = true
            end
        end
        if ((nv[3] >>> 0) & 0x1) != 0   # REGQ[1] async load
            _lv = ((nv[21] >>> 0) & 0xfffff)
            if !fpres[2] || forced[2] != _lv
                forced[2] = _lv; fpres[2] = true; changed = true
            end
        end
        changed || break
    end
    cprevf[1] = ((nv[2] >>> 0) & 0x1)   # REGR[1] frame
    dprevf[1] = ((nv[3] >>> 0) & 0x1)
    dprevf[2] = ((nv[25] >>> 0) & 0xfffff)
    dprevf[3] = ((nv[5] >>> 3) & 0xfffff)
    dprevf[4] = ((nv[2] >>> 0) & 0x1)
    cprevf[2] = ((nv[2] >>> 0) & 0x1)   # REGQ[1] frame
    dprevf[5] = ((nv[3] >>> 0) & 0x1)
    dprevf[6] = ((nv[21] >>> 0) & 0xfffff)
    dprevf[7] = ((nv[4] >>> 3) & 0xfffff)
    dprevf[8] = ((nv[2] >>> 0) & 0x1)
    return nothing
end
function cmplx_reg3_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[3]
    _ic2 = cx.comp.insts[4]
    # REGR[1]
    pv[1] = ((nv[3] >>> 0) & 0x1)
    pv[2] = ((nv[25] >>> 0) & 0xfffff)
    pv[3] = ((nv[5] >>> 3) & 0xfffff)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(103, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # REGQ[1]
    pv[1] = ((nv[3] >>> 0) & 0x1)
    pv[2] = ((nv[21] >>> 0) & 0xfffff)
    pv[3] = ((nv[4] >>> 3) & 0xfffff)
    pv[4] = ((nv[2] >>> 0) & 0x1)
    nxt[off + 3] = fire_seq_nxt(103, pv, _ic2.nslot, fpres[2] ? forced[2] : nxt[off + 3], _ic2.wids)
    return nothing
end
_gen_reg_settle!(FPK("339c05ee0072b6c3"), cmplx_reg3_yml_settle, cmplx_reg3_yml_final)

# ======== /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr3.yml ========

# ---- level: ldi_rsntr3.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr3.yml)  fingerprint 36eb76234ad2dfdf
function ldi_rsntr3_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq R2 (SEQ mid 103), n=1, regs at off+2+i
        # R2[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[39] = (nv[39] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[41] = (nv[41] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # seq R3 (SEQ mid 103), n=1, regs at off+3+i
        # R3[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[65] = (nv[65] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[64] = (nv[64] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # seq R4 (SEQ mid 103), n=1, regs at off+4+i
        # R4[1]
        _stv = cx.fpres[3] ? cx.forced[3] : nxt[off + 4]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[63] = (nv[63] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[62] = (nv[62] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # seq R1 (SEQ mid 103), n=1, regs at off+5+i
        # R1[1]
        _stv = cx.fpres[4] ? cx.forced[4] : nxt[off + 5]
        ov[1] = _stv
        ov[2] = (~_stv & 0xfffff)
        nv[36] = (nv[36] & 0xfffffffffff00000) | (((ov[2] >>> 0) & 0xfffff) << 0)
        nv[37] = (nv[37] & 0xfffffffffff00000) | (((ov[1] >>> 0) & 0xfffff) << 0)
    # moore LK -> KM_LRG20 (subs[1]), region size 122
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # LK[1]
        step_into!(sub, cur, off + 26, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 7, 0, 34, 0, 20)
        copysg_seg!(nv, sub.netval, 8, 0, 33, 0, 20)
    # moore LC -> KM_LRG20 (subs[1]), region size 122
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # LC[1]
        step_into!(sub, cur, off + 148, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 7, 0, 12, 0, 20)
        copysg_seg!(nv, sub.netval, 8, 0, 11, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[14] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[15] = (nv[15] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model TILO_0 (TI_LO, mid 6), n=1, ng=0
        # TILO_0[1]
        ov[1] = zero(UInt64)
        nv[66] = (nv[66] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell GEN (kind 3) -> KM_COEFF_GEN6 (subs[2]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # GEN[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[15] >>> 0) & 0x1)
        pv[2] = ((nv[33] >>> 0) & 0xfffff)
        pv[3] = ((nv[26] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 270, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 27, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 28, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 29, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 30, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 31, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 32, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 58, 0, 1)
    # subcell GENC (kind 3) -> KM_COEFF_GEN6 (subs[2]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # GENC[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[15] >>> 0) & 0x1)
        pv[2] = ((nv[11] >>> 0) & 0xfffff)
        pv[3] = ((nv[26] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 407, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 6, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 7, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 8, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 9, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 10, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 57, 0, 1)
    # subcell MLT1 (kind 3) -> KM_CS_MULT3 (subs[3]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # MLT1[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[36] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[27] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[28] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[29] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[30] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[31] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[32] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 544, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 44, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 45, 0, 24)
    # subcell MLT3 (kind 3) -> KM_CS_MULT3 (subs[3]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # MLT3[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[37] >>> 0) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[5] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[6] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[7] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[8] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[9] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[10] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 548, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 50, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 51, 0, 24)
    # model ADD1 (CSA24_A3, mid 23), n=1, ng=3
        # ADD1[1]
        pv[1] = ((nv[45] >>> 0) & 0xffffff)
        pv[2] = ((nv[44] >>> 0) & 0xffffff)
        pv[3] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[41] >>> 0) & 0xfffff) << 3) | (((nv[41] >>> 19) & 0x1) << 23)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[1] = (nv[1] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[2] >>> 24) & 0x1) << 0)
        nv[53] = (nv[53] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
        nv[54] = (nv[54] & 0xfffffffffffffffe) | (((ov[1] >>> 24) & 0x1) << 0)
    # model CPA3 (CLA24, mid 26), n=1, ng=3
        # CPA3[1]
        pv[1] = ((nv[51] >>> 0) & 0xffffff)
        pv[2] = ((nv[50] >>> 0) & 0xffffff)
        pv[3] = ((nv[66] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[18] = (nv[18] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[23] = (nv[23] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[49] = (nv[49] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[20] = (nv[20] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model CPA1 (CLA24, mid 26), n=1, ng=3
        # CPA1[1]
        pv[1] = ((nv[53] >>> 0) & 0xffffff)
        pv[2] = ((nv[1] >>> 0) & 0xffffff)
        pv[3] = ((nv[66] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[16] = (nv[16] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[21] = (nv[21] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[43] = (nv[43] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[61] = (nv[61] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # model BUFW[20:0] (BUF2_1X1, mid 4), n=21, ng=1
        # BUFW[20:0][1]
        pv[1] = ((nv[61] >>> 3) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # BUFW[20:0][2]
        pv[1] = ((nv[61] >>> 4) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # BUFW[20:0][3]
        pv[1] = ((nv[61] >>> 5) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # BUFW[20:0][4]
        pv[1] = ((nv[61] >>> 6) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # BUFW[20:0][5]
        pv[1] = ((nv[61] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # BUFW[20:0][6]
        pv[1] = ((nv[61] >>> 8) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # BUFW[20:0][7]
        pv[1] = ((nv[61] >>> 9) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # BUFW[20:0][8]
        pv[1] = ((nv[61] >>> 10) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # BUFW[20:0][9]
        pv[1] = ((nv[61] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # BUFW[20:0][10]
        pv[1] = ((nv[61] >>> 12) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # BUFW[20:0][11]
        pv[1] = ((nv[61] >>> 13) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # BUFW[20:0][12]
        pv[1] = ((nv[61] >>> 14) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # BUFW[20:0][13]
        pv[1] = ((nv[61] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # BUFW[20:0][14]
        pv[1] = ((nv[61] >>> 16) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # BUFW[20:0][15]
        pv[1] = ((nv[61] >>> 17) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # BUFW[20:0][16]
        pv[1] = ((nv[61] >>> 18) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # BUFW[20:0][17]
        pv[1] = ((nv[61] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # BUFW[20:0][18]
        pv[1] = ((nv[61] >>> 20) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # BUFW[20:0][19]
        pv[1] = ((nv[61] >>> 21) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # BUFW[20:0][20]
        pv[1] = ((nv[61] >>> 22) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # BUFW[20:0][21]
        pv[1] = ((nv[61] >>> 23) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[60] = (nv[60] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
    # model BUFO (BUF4_1X1, mid 4), n=1, ng=1
        # BUFO[1]
        pv[1] = ((nv[41] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[40] = (nv[40] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model ADDZ (CLA24, mid 26), n=1, ng=3
        # ADDZ[1]
        pv[1] = ((nv[61] >>> 1) & 0x3) | (((nv[60] >>> 3) & 0x1fffff) << 2) | (((nv[66] >>> 0) & 0x1) << 23)
        pv[2] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[41] >>> 0) & 0x7ffff) << 2) | (((nv[40] >>> 0) & 0x1) << 21) | (((nv[40] >>> 0) & 0x1) << 22) | (((nv[66] >>> 0) & 0x1) << 23)
        pv[3] = ((nv[66] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[19] = (nv[19] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[24] = (nv[24] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[52] = (nv[52] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[67] = (nv[67] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # subcell MLT2 (kind 3) -> KM_CS_MULT3 (subs[3]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # MLT2[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[61] >>> 3) & 0xfffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[27] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[28] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[29] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[30] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[31] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[32] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 552, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 47, 0, 24)
        copysg_seg!(nv, sub.netval, 12, 0, 48, 0, 24)
    # model ADD2 (CSA24_A3, mid 23), n=1, ng=3
        # ADD2[1]
        pv[1] = ((nv[48] >>> 0) & 0xffffff)
        pv[2] = ((nv[47] >>> 0) & 0xffffff)
        pv[3] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[37] >>> 0) & 0xfffff) << 3) | (((nv[37] >>> 19) & 0x1) << 23)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 23) & one(UInt64)) << 24
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[3] = (nv[3] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[4] = (nv[4] & 0xfffffffffffffffe) | (((ov[2] >>> 24) & 0x1) << 0)
        nv[55] = (nv[55] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
        nv[56] = (nv[56] & 0xfffffffffffffffe) | (((ov[1] >>> 24) & 0x1) << 0)
    # model CPA2 (CLA24, mid 26), n=1, ng=3
        # CPA2[1]
        pv[1] = ((nv[55] >>> 0) & 0xffffff)
        pv[2] = ((nv[3] >>> 0) & 0xffffff)
        pv[3] = ((nv[66] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffff)
        ov[2] = ((_t + _r3) >>> 24)
        ov[3] = (_t >>> 24)
        ov[4] = (((_r1 | _r2) == 0xffffff) ? one(UInt64) : zero(UInt64))
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[46] = (nv[46] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[59] = (nv[59] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
end
_gen_reg!(FPK("36eb76234ad2dfdf"), ldi_rsntr3_yml)
function ldi_rsntr3_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[12]
    _ic2 = cx.comp.insts[17]
    _ic3 = cx.comp.insts[18]
    _ic4 = cx.comp.insts[21]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        ldi_rsntr3_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[25] >>> 0) & 0x1) != 0   # R2[1] async load
            _lv = ((nv[42] >>> 0) & 0xfffff)
            if !fpres[1] || forced[1] != _lv
                forced[1] = _lv; fpres[1] = true; changed = true
            end
        end
        if ((nv[25] >>> 0) & 0x1) != 0   # R3[1] async load
            _lv = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[66] >>> 0) & 0x1) << 3) | (((nv[66] >>> 0) & 0x1) << 4) | (((nv[66] >>> 0) & 0x1) << 5) | (((nv[66] >>> 0) & 0x1) << 6) | (((nv[66] >>> 0) & 0x1) << 7) | (((nv[66] >>> 0) & 0x1) << 8) | (((nv[66] >>> 0) & 0x1) << 9) | (((nv[66] >>> 0) & 0x1) << 10) | (((nv[66] >>> 0) & 0x1) << 11) | (((nv[66] >>> 0) & 0x1) << 12) | (((nv[66] >>> 0) & 0x1) << 13) | (((nv[66] >>> 0) & 0x1) << 14) | (((nv[66] >>> 0) & 0x1) << 15) | (((nv[66] >>> 0) & 0x1) << 16) | (((nv[66] >>> 0) & 0x1) << 17) | (((nv[66] >>> 0) & 0x1) << 18) | (((nv[66] >>> 0) & 0x1) << 19)
            if !fpres[2] || forced[2] != _lv
                forced[2] = _lv; fpres[2] = true; changed = true
            end
        end
        if ((nv[25] >>> 0) & 0x1) != 0   # R4[1] async load
            _lv = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[66] >>> 0) & 0x1) << 3) | (((nv[66] >>> 0) & 0x1) << 4) | (((nv[66] >>> 0) & 0x1) << 5) | (((nv[66] >>> 0) & 0x1) << 6) | (((nv[66] >>> 0) & 0x1) << 7) | (((nv[66] >>> 0) & 0x1) << 8) | (((nv[66] >>> 0) & 0x1) << 9) | (((nv[66] >>> 0) & 0x1) << 10) | (((nv[66] >>> 0) & 0x1) << 11) | (((nv[66] >>> 0) & 0x1) << 12) | (((nv[66] >>> 0) & 0x1) << 13) | (((nv[66] >>> 0) & 0x1) << 14) | (((nv[66] >>> 0) & 0x1) << 15) | (((nv[66] >>> 0) & 0x1) << 16) | (((nv[66] >>> 0) & 0x1) << 17) | (((nv[66] >>> 0) & 0x1) << 18) | (((nv[66] >>> 0) & 0x1) << 19)
            if !fpres[3] || forced[3] != _lv
                forced[3] = _lv; fpres[3] = true; changed = true
            end
        end
        if ((nv[25] >>> 0) & 0x1) != 0   # R1[1] async load
            _lv = ((nv[38] >>> 0) & 0xfffff)
            if !fpres[4] || forced[4] != _lv
                forced[4] = _lv; fpres[4] = true; changed = true
            end
        end
        changed || break
    end
    cprevf[1] = ((nv[15] >>> 0) & 0x1)   # R2[1] frame
    dprevf[1] = ((nv[25] >>> 0) & 0x1)
    dprevf[2] = ((nv[42] >>> 0) & 0xfffff)
    dprevf[3] = ((nv[61] >>> 3) & 0xfffff)
    dprevf[4] = ((nv[15] >>> 0) & 0x1)
    cprevf[2] = ((nv[15] >>> 0) & 0x1)   # R3[1] frame
    dprevf[5] = ((nv[25] >>> 0) & 0x1)
    dprevf[6] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[66] >>> 0) & 0x1) << 3) | (((nv[66] >>> 0) & 0x1) << 4) | (((nv[66] >>> 0) & 0x1) << 5) | (((nv[66] >>> 0) & 0x1) << 6) | (((nv[66] >>> 0) & 0x1) << 7) | (((nv[66] >>> 0) & 0x1) << 8) | (((nv[66] >>> 0) & 0x1) << 9) | (((nv[66] >>> 0) & 0x1) << 10) | (((nv[66] >>> 0) & 0x1) << 11) | (((nv[66] >>> 0) & 0x1) << 12) | (((nv[66] >>> 0) & 0x1) << 13) | (((nv[66] >>> 0) & 0x1) << 14) | (((nv[66] >>> 0) & 0x1) << 15) | (((nv[66] >>> 0) & 0x1) << 16) | (((nv[66] >>> 0) & 0x1) << 17) | (((nv[66] >>> 0) & 0x1) << 18) | (((nv[66] >>> 0) & 0x1) << 19)
    dprevf[7] = ((nv[67] >>> 3) & 0xfffff)
    dprevf[8] = ((nv[15] >>> 0) & 0x1)
    cprevf[3] = ((nv[15] >>> 0) & 0x1)   # R4[1] frame
    dprevf[9] = ((nv[25] >>> 0) & 0x1)
    dprevf[10] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[66] >>> 0) & 0x1) << 3) | (((nv[66] >>> 0) & 0x1) << 4) | (((nv[66] >>> 0) & 0x1) << 5) | (((nv[66] >>> 0) & 0x1) << 6) | (((nv[66] >>> 0) & 0x1) << 7) | (((nv[66] >>> 0) & 0x1) << 8) | (((nv[66] >>> 0) & 0x1) << 9) | (((nv[66] >>> 0) & 0x1) << 10) | (((nv[66] >>> 0) & 0x1) << 11) | (((nv[66] >>> 0) & 0x1) << 12) | (((nv[66] >>> 0) & 0x1) << 13) | (((nv[66] >>> 0) & 0x1) << 14) | (((nv[66] >>> 0) & 0x1) << 15) | (((nv[66] >>> 0) & 0x1) << 16) | (((nv[66] >>> 0) & 0x1) << 17) | (((nv[66] >>> 0) & 0x1) << 18) | (((nv[66] >>> 0) & 0x1) << 19)
    dprevf[11] = ((nv[20] >>> 3) & 0xfffff)
    dprevf[12] = ((nv[15] >>> 0) & 0x1)
    cprevf[4] = ((nv[15] >>> 0) & 0x1)   # R1[1] frame
    dprevf[13] = ((nv[25] >>> 0) & 0x1)
    dprevf[14] = ((nv[38] >>> 0) & 0xfffff)
    dprevf[15] = ((nv[59] >>> 3) & 0xfffff)
    dprevf[16] = ((nv[15] >>> 0) & 0x1)
    return nothing
end
function ldi_rsntr3_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[12]
    _ic2 = cx.comp.insts[17]
    _ic3 = cx.comp.insts[18]
    _ic4 = cx.comp.insts[21]
    # R2[1]
    pv[1] = ((nv[25] >>> 0) & 0x1)
    pv[2] = ((nv[42] >>> 0) & 0xfffff)
    pv[3] = ((nv[61] >>> 3) & 0xfffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(103, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # R3[1]
    pv[1] = ((nv[25] >>> 0) & 0x1)
    pv[2] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[66] >>> 0) & 0x1) << 3) | (((nv[66] >>> 0) & 0x1) << 4) | (((nv[66] >>> 0) & 0x1) << 5) | (((nv[66] >>> 0) & 0x1) << 6) | (((nv[66] >>> 0) & 0x1) << 7) | (((nv[66] >>> 0) & 0x1) << 8) | (((nv[66] >>> 0) & 0x1) << 9) | (((nv[66] >>> 0) & 0x1) << 10) | (((nv[66] >>> 0) & 0x1) << 11) | (((nv[66] >>> 0) & 0x1) << 12) | (((nv[66] >>> 0) & 0x1) << 13) | (((nv[66] >>> 0) & 0x1) << 14) | (((nv[66] >>> 0) & 0x1) << 15) | (((nv[66] >>> 0) & 0x1) << 16) | (((nv[66] >>> 0) & 0x1) << 17) | (((nv[66] >>> 0) & 0x1) << 18) | (((nv[66] >>> 0) & 0x1) << 19)
    pv[3] = ((nv[67] >>> 3) & 0xfffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 3] = fire_seq_nxt(103, pv, _ic2.nslot, fpres[2] ? forced[2] : nxt[off + 3], _ic2.wids)
    # R4[1]
    pv[1] = ((nv[25] >>> 0) & 0x1)
    pv[2] = ((nv[66] >>> 0) & 0x1) | (((nv[66] >>> 0) & 0x1) << 1) | (((nv[66] >>> 0) & 0x1) << 2) | (((nv[66] >>> 0) & 0x1) << 3) | (((nv[66] >>> 0) & 0x1) << 4) | (((nv[66] >>> 0) & 0x1) << 5) | (((nv[66] >>> 0) & 0x1) << 6) | (((nv[66] >>> 0) & 0x1) << 7) | (((nv[66] >>> 0) & 0x1) << 8) | (((nv[66] >>> 0) & 0x1) << 9) | (((nv[66] >>> 0) & 0x1) << 10) | (((nv[66] >>> 0) & 0x1) << 11) | (((nv[66] >>> 0) & 0x1) << 12) | (((nv[66] >>> 0) & 0x1) << 13) | (((nv[66] >>> 0) & 0x1) << 14) | (((nv[66] >>> 0) & 0x1) << 15) | (((nv[66] >>> 0) & 0x1) << 16) | (((nv[66] >>> 0) & 0x1) << 17) | (((nv[66] >>> 0) & 0x1) << 18) | (((nv[66] >>> 0) & 0x1) << 19)
    pv[3] = ((nv[20] >>> 3) & 0xfffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 4] = fire_seq_nxt(103, pv, _ic3.nslot, fpres[3] ? forced[3] : nxt[off + 4], _ic3.wids)
    # R1[1]
    pv[1] = ((nv[25] >>> 0) & 0x1)
    pv[2] = ((nv[38] >>> 0) & 0xfffff)
    pv[3] = ((nv[59] >>> 3) & 0xfffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 5] = fire_seq_nxt(103, pv, _ic4.nslot, fpres[4] ? forced[4] : nxt[off + 5], _ic4.wids)
    return nothing
end
_gen_reg_settle!(FPK("36eb76234ad2dfdf"), ldi_rsntr3_yml_settle, ldi_rsntr3_yml_final)

# ======== /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr4.yml ========

# ---- level: ldi_rsntr4.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr4.yml)  fingerprint 5f53cda6fde4f9b6
function ldi_rsntr4_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # seq R2 (SEQ mid 103), n=1, regs at off+2+i
        # R2[1]
        _stv = cx.fpres[1] ? cx.forced[1] : nxt[off + 2]
        ov[1] = _stv
        ov[2] = (~_stv & 0xffffff)
        nv[40] = (nv[40] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[41] = (nv[41] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # seq R3 (SEQ mid 103), n=1, regs at off+3+i
        # R3[1]
        _stv = cx.fpres[2] ? cx.forced[2] : nxt[off + 3]
        ov[1] = _stv
        ov[2] = (~_stv & 0xffffff)
        nv[67] = (nv[67] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[66] = (nv[66] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # seq R4 (SEQ mid 103), n=1, regs at off+4+i
        # R4[1]
        _stv = cx.fpres[3] ? cx.forced[3] : nxt[off + 4]
        ov[1] = _stv
        ov[2] = (~_stv & 0xffffff)
        nv[65] = (nv[65] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[64] = (nv[64] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # seq R1 (SEQ mid 103), n=1, regs at off+5+i
        # R1[1]
        _stv = cx.fpres[4] ? cx.forced[4] : nxt[off + 5]
        ov[1] = _stv
        ov[2] = (~_stv & 0xffffff)
        nv[37] = (nv[37] & 0xffffffffff000000) | (((ov[2] >>> 0) & 0xffffff) << 0)
        nv[38] = (nv[38] & 0xffffffffff000000) | (((ov[1] >>> 0) & 0xffffff) << 0)
    # moore LK -> KM_LRG20 (subs[1]), region size 122
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # LK[1]
        step_into!(sub, cur, off + 26, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 7, 0, 35, 0, 20)
        copysg_seg!(nv, sub.netval, 8, 0, 34, 0, 20)
    # moore LC -> KM_LRG20 (subs[1]), region size 122
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # LC[1]
        step_into!(sub, cur, off + 148, nxt, cx.limb, 0, true, depth + 1)
        copysg_seg!(nv, sub.netval, 7, 0, 12, 0, 20)
        copysg_seg!(nv, sub.netval, 8, 0, 11, 0, 20)
    # model BUF_0 (BUF20_1X1, mid 4), n=1, ng=1
        # BUF_0[1]
        pv[1] = ((nv[14] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[15] = (nv[15] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model TILO_0 (TI_LO, mid 6), n=1, ng=0
        # TILO_0[1]
        ov[1] = zero(UInt64)
        nv[68] = (nv[68] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell GEN (kind 3) -> KM_COEFF_GEN6 (subs[2]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # GEN[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[15] >>> 0) & 0x1)
        pv[2] = ((nv[34] >>> 0) & 0xfffff)
        pv[3] = ((nv[27] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 270, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 28, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 29, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 30, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 31, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 32, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 33, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 58, 0, 1)
    # subcell GENC (kind 3) -> KM_COEFF_GEN6 (subs[2]), region size 137
    sub = get_ctx!(cx.reg, cx.comp.subs[2])
        # GENC[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[15] >>> 0) & 0x1)
        pv[2] = ((nv[11] >>> 0) & 0xfffff)
        pv[3] = ((nv[27] >>> 0) & 0x1)
        lim[1] = pv[1]
        lim[2] = pv[2]
        lim[3] = pv[3]
        step_into!(sub, cur, off + 407, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 5, 0, 64)
        copysg_seg!(nv, sub.netval, 2, 0, 6, 0, 64)
        copysg_seg!(nv, sub.netval, 3, 0, 7, 0, 64)
        copysg_seg!(nv, sub.netval, 4, 0, 8, 0, 64)
        copysg_seg!(nv, sub.netval, 5, 0, 9, 0, 64)
        copysg_seg!(nv, sub.netval, 6, 0, 10, 0, 64)
        copysg_seg!(nv, sub.netval, 24, 0, 57, 0, 1)
    # subcell MLT1 (kind 3) -> KM_CS_MULT4 (subs[3]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # MLT1[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[37] >>> 0) & 0xffffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[28] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[29] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[30] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[31] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[32] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[33] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 544, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 44, 0, 28)
        copysg_seg!(nv, sub.netval, 13, 0, 45, 0, 28)
    # subcell MLT3 (kind 3) -> KM_CS_MULT4 (subs[3]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # MLT3[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[38] >>> 0) & 0xffffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[5] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[6] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[7] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[8] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[9] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[10] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 548, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 50, 0, 28)
        copysg_seg!(nv, sub.netval, 13, 0, 51, 0, 28)
    # model ADD1 (CSA28_A3, mid 23), n=1, ng=3
        # ADD1[1]
        pv[1] = ((nv[45] >>> 0) & 0xfffffff)
        pv[2] = ((nv[44] >>> 0) & 0xfffffff)
        pv[3] = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[41] >>> 0) & 0xffffff) << 4)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[1] = (nv[1] & 0xfffffffff0000000) | (((ov[2] >>> 0) & 0xfffffff) << 0)
        nv[2] = (nv[2] & 0xfffffffffffffffe) | (((ov[2] >>> 28) & 0x1) << 0)
        nv[53] = (nv[53] & 0xfffffffff0000000) | (((ov[1] >>> 0) & 0xfffffff) << 0)
        nv[54] = (nv[54] & 0xfffffffffffffffe) | (((ov[1] >>> 28) & 0x1) << 0)
    # model CPA3 (CLA32, mid 26), n=1, ng=3
        # CPA3[1]
        pv[1] = ((nv[51] >>> 0) & 0xfffffff) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[2] = ((nv[50] >>> 0) & 0xfffffff) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[3] = ((nv[68] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffffff)
        ov[2] = ((_t + _r3) >>> 32)
        ov[3] = (_t >>> 32)
        ov[4] = (((_r1 | _r2) == 0xffffffff) ? one(UInt64) : zero(UInt64))
        nv[18] = (nv[18] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[24] = (nv[24] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[49] = (nv[49] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[20] = (nv[20] & 0xfffffffff0000000) | (((ov[1] >>> 0) & 0xfffffff) << 0)
        nv[21] = (nv[21] & 0xfffffffffffffff0) | (((ov[1] >>> 28) & 0xf) << 0)
    # model CPA1 (CLA32, mid 26), n=1, ng=3
        # CPA1[1]
        pv[1] = ((nv[53] >>> 0) & 0xfffffff) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[2] = ((nv[1] >>> 0) & 0xfffffff) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[3] = ((nv[68] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffffff)
        ov[2] = ((_t + _r3) >>> 32)
        ov[3] = (_t >>> 32)
        ov[4] = (((_r1 | _r2) == 0xffffffff) ? one(UInt64) : zero(UInt64))
        nv[16] = (nv[16] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[43] = (nv[43] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[62] = (nv[62] & 0xfffffffff0000000) | (((ov[1] >>> 0) & 0xfffffff) << 0)
        nv[63] = (nv[63] & 0xfffffffffffffff0) | (((ov[1] >>> 28) & 0xf) << 0)
    # model BUFW[22:0] (BUF4_1X1, mid 4), n=23, ng=1
        # BUFW[22:0][1]
        pv[1] = ((nv[62] >>> 4) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # BUFW[22:0][2]
        pv[1] = ((nv[62] >>> 5) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # BUFW[22:0][3]
        pv[1] = ((nv[62] >>> 6) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # BUFW[22:0][4]
        pv[1] = ((nv[62] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # BUFW[22:0][5]
        pv[1] = ((nv[62] >>> 8) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # BUFW[22:0][6]
        pv[1] = ((nv[62] >>> 9) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # BUFW[22:0][7]
        pv[1] = ((nv[62] >>> 10) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # BUFW[22:0][8]
        pv[1] = ((nv[62] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # BUFW[22:0][9]
        pv[1] = ((nv[62] >>> 12) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # BUFW[22:0][10]
        pv[1] = ((nv[62] >>> 13) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # BUFW[22:0][11]
        pv[1] = ((nv[62] >>> 14) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # BUFW[22:0][12]
        pv[1] = ((nv[62] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # BUFW[22:0][13]
        pv[1] = ((nv[62] >>> 16) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # BUFW[22:0][14]
        pv[1] = ((nv[62] >>> 17) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # BUFW[22:0][15]
        pv[1] = ((nv[62] >>> 18) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # BUFW[22:0][16]
        pv[1] = ((nv[62] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # BUFW[22:0][17]
        pv[1] = ((nv[62] >>> 20) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # BUFW[22:0][18]
        pv[1] = ((nv[62] >>> 21) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # BUFW[22:0][19]
        pv[1] = ((nv[62] >>> 22) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # BUFW[22:0][20]
        pv[1] = ((nv[62] >>> 23) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
        # BUFW[22:0][21]
        pv[1] = ((nv[62] >>> 24) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffeffffff) | (((ov[1] >>> 0) & 0x1) << 24)
        # BUFW[22:0][22]
        pv[1] = ((nv[62] >>> 25) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffdffffff) | (((ov[1] >>> 0) & 0x1) << 25)
        # BUFW[22:0][23]
        pv[1] = ((nv[62] >>> 26) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffffbffffff) | (((ov[1] >>> 0) & 0x1) << 26)
    # model BUFS (BUF6_1X1, mid 4), n=1, ng=1
        # BUFS[1]
        pv[1] = ((nv[62] >>> 27) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[61] = (nv[61] & 0xfffffffff7ffffff) | (((ov[1] >>> 0) & 0x1) << 27)
    # model ADDZ (CLA32, mid 26), n=1, ng=3
        # ADDZ[1]
        pv[1] = ((nv[61] >>> 4) & 0xffffff) | (((nv[61] >>> 27) & 0x1) << 24) | (((nv[68] >>> 0) & 0x1) << 25) | (((nv[68] >>> 0) & 0x1) << 26) | (((nv[68] >>> 0) & 0x1) << 27) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[2] = ((nv[41] >>> 0) & 0xffffff) | (((nv[41] >>> 23) & 0x1) << 24) | (((nv[68] >>> 0) & 0x1) << 25) | (((nv[68] >>> 0) & 0x1) << 26) | (((nv[68] >>> 0) & 0x1) << 27) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[3] = ((nv[68] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffffff)
        ov[2] = ((_t + _r3) >>> 32)
        ov[3] = (_t >>> 32)
        ov[4] = (((_r1 | _r2) == 0xffffffff) ? one(UInt64) : zero(UInt64))
        nv[19] = (nv[19] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[25] = (nv[25] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[52] = (nv[52] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[69] = (nv[69] & 0xfffffffffe000000) | (((ov[1] >>> 0) & 0x1ffffff) << 0)
        nv[70] = (nv[70] & 0xffffffffffffff80) | (((ov[1] >>> 25) & 0x7f) << 0)
    # subcell MLT2 (kind 3) -> KM_CS_MULT4 (subs[3]), region size 4
    sub = get_ctx!(cx.reg, cx.comp.subs[3])
        # MLT2[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[61] >>> 4) & 0xffffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[28] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[29] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[30] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[31] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[32] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[33] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 552, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 1, 0, 47, 0, 28)
        copysg_seg!(nv, sub.netval, 13, 0, 48, 0, 28)
    # model ADD2 (CSA28_A3, mid 23), n=1, ng=3
        # ADD2[1]
        pv[1] = ((nv[48] >>> 0) & 0xfffffff)
        pv[2] = ((nv[47] >>> 0) & 0xfffffff)
        pv[3] = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[38] >>> 0) & 0xffffff) << 4)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[3] = (nv[3] & 0xfffffffff0000000) | (((ov[2] >>> 0) & 0xfffffff) << 0)
        nv[4] = (nv[4] & 0xfffffffffffffffe) | (((ov[2] >>> 28) & 0x1) << 0)
        nv[55] = (nv[55] & 0xfffffffff0000000) | (((ov[1] >>> 0) & 0xfffffff) << 0)
        nv[56] = (nv[56] & 0xfffffffffffffffe) | (((ov[1] >>> 28) & 0x1) << 0)
    # model CPA2 (CLA32, mid 26), n=1, ng=3
        # CPA2[1]
        pv[1] = ((nv[55] >>> 0) & 0xfffffff) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[2] = ((nv[3] >>> 0) & 0xfffffff) | (((nv[68] >>> 0) & 0x1) << 28) | (((nv[68] >>> 0) & 0x1) << 29) | (((nv[68] >>> 0) & 0x1) << 30) | (((nv[68] >>> 0) & 0x1) << 31)
        pv[3] = ((nv[68] >>> 0) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _t = (_r1 + _r2)
        ov[1] = ((_t + _r3) & 0xffffffff)
        ov[2] = ((_t + _r3) >>> 32)
        ov[3] = (_t >>> 32)
        ov[4] = (((_r1 | _r2) == 0xffffffff) ? one(UInt64) : zero(UInt64))
        nv[17] = (nv[17] & 0xfffffffffffffffe) | (((ov[2] >>> 0) & 0x1) << 0)
        nv[23] = (nv[23] & 0xfffffffffffffffe) | (((ov[3] >>> 0) & 0x1) << 0)
        nv[46] = (nv[46] & 0xfffffffffffffffe) | (((ov[4] >>> 0) & 0x1) << 0)
        nv[59] = (nv[59] & 0xfffffffff0000000) | (((ov[1] >>> 0) & 0xfffffff) << 0)
        nv[60] = (nv[60] & 0xfffffffffffffff0) | (((ov[1] >>> 28) & 0xf) << 0)
end
_gen_reg!(FPK("5f53cda6fde4f9b6"), ldi_rsntr4_yml)
function ldi_rsntr4_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[12]
    _ic2 = cx.comp.insts[17]
    _ic3 = cx.comp.insts[18]
    _ic4 = cx.comp.insts[21]
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        ldi_rsntr4_yml(cx, cur, off, nxt, depth)
        changed = false
        if ((nv[26] >>> 0) & 0x1) != 0   # R2[1] async load
            _lv = ((nv[42] >>> 0) & 0xffffff)
            if !fpres[1] || forced[1] != _lv
                forced[1] = _lv; fpres[1] = true; changed = true
            end
        end
        if ((nv[26] >>> 0) & 0x1) != 0   # R3[1] async load
            _lv = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[68] >>> 0) & 0x1) << 4) | (((nv[68] >>> 0) & 0x1) << 5) | (((nv[68] >>> 0) & 0x1) << 6) | (((nv[68] >>> 0) & 0x1) << 7) | (((nv[68] >>> 0) & 0x1) << 8) | (((nv[68] >>> 0) & 0x1) << 9) | (((nv[68] >>> 0) & 0x1) << 10) | (((nv[68] >>> 0) & 0x1) << 11) | (((nv[68] >>> 0) & 0x1) << 12) | (((nv[68] >>> 0) & 0x1) << 13) | (((nv[68] >>> 0) & 0x1) << 14) | (((nv[68] >>> 0) & 0x1) << 15) | (((nv[68] >>> 0) & 0x1) << 16) | (((nv[68] >>> 0) & 0x1) << 17) | (((nv[68] >>> 0) & 0x1) << 18) | (((nv[68] >>> 0) & 0x1) << 19) | (((nv[68] >>> 0) & 0x1) << 20) | (((nv[68] >>> 0) & 0x1) << 21) | (((nv[68] >>> 0) & 0x1) << 22) | (((nv[68] >>> 0) & 0x1) << 23)
            if !fpres[2] || forced[2] != _lv
                forced[2] = _lv; fpres[2] = true; changed = true
            end
        end
        if ((nv[26] >>> 0) & 0x1) != 0   # R4[1] async load
            _lv = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[68] >>> 0) & 0x1) << 4) | (((nv[68] >>> 0) & 0x1) << 5) | (((nv[68] >>> 0) & 0x1) << 6) | (((nv[68] >>> 0) & 0x1) << 7) | (((nv[68] >>> 0) & 0x1) << 8) | (((nv[68] >>> 0) & 0x1) << 9) | (((nv[68] >>> 0) & 0x1) << 10) | (((nv[68] >>> 0) & 0x1) << 11) | (((nv[68] >>> 0) & 0x1) << 12) | (((nv[68] >>> 0) & 0x1) << 13) | (((nv[68] >>> 0) & 0x1) << 14) | (((nv[68] >>> 0) & 0x1) << 15) | (((nv[68] >>> 0) & 0x1) << 16) | (((nv[68] >>> 0) & 0x1) << 17) | (((nv[68] >>> 0) & 0x1) << 18) | (((nv[68] >>> 0) & 0x1) << 19) | (((nv[68] >>> 0) & 0x1) << 20) | (((nv[68] >>> 0) & 0x1) << 21) | (((nv[68] >>> 0) & 0x1) << 22) | (((nv[68] >>> 0) & 0x1) << 23)
            if !fpres[3] || forced[3] != _lv
                forced[3] = _lv; fpres[3] = true; changed = true
            end
        end
        if ((nv[26] >>> 0) & 0x1) != 0   # R1[1] async load
            _lv = ((nv[39] >>> 0) & 0xffffff)
            if !fpres[4] || forced[4] != _lv
                forced[4] = _lv; fpres[4] = true; changed = true
            end
        end
        changed || break
    end
    cprevf[1] = ((nv[15] >>> 0) & 0x1)   # R2[1] frame
    dprevf[1] = ((nv[26] >>> 0) & 0x1)
    dprevf[2] = ((nv[42] >>> 0) & 0xffffff)
    dprevf[3] = ((nv[62] >>> 4) & 0xffffff)
    dprevf[4] = ((nv[15] >>> 0) & 0x1)
    cprevf[2] = ((nv[15] >>> 0) & 0x1)   # R3[1] frame
    dprevf[5] = ((nv[26] >>> 0) & 0x1)
    dprevf[6] = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[68] >>> 0) & 0x1) << 4) | (((nv[68] >>> 0) & 0x1) << 5) | (((nv[68] >>> 0) & 0x1) << 6) | (((nv[68] >>> 0) & 0x1) << 7) | (((nv[68] >>> 0) & 0x1) << 8) | (((nv[68] >>> 0) & 0x1) << 9) | (((nv[68] >>> 0) & 0x1) << 10) | (((nv[68] >>> 0) & 0x1) << 11) | (((nv[68] >>> 0) & 0x1) << 12) | (((nv[68] >>> 0) & 0x1) << 13) | (((nv[68] >>> 0) & 0x1) << 14) | (((nv[68] >>> 0) & 0x1) << 15) | (((nv[68] >>> 0) & 0x1) << 16) | (((nv[68] >>> 0) & 0x1) << 17) | (((nv[68] >>> 0) & 0x1) << 18) | (((nv[68] >>> 0) & 0x1) << 19) | (((nv[68] >>> 0) & 0x1) << 20) | (((nv[68] >>> 0) & 0x1) << 21) | (((nv[68] >>> 0) & 0x1) << 22) | (((nv[68] >>> 0) & 0x1) << 23)
    dprevf[7] = ((nv[69] >>> 1) & 0xffffff)
    dprevf[8] = ((nv[15] >>> 0) & 0x1)
    cprevf[3] = ((nv[15] >>> 0) & 0x1)   # R4[1] frame
    dprevf[9] = ((nv[26] >>> 0) & 0x1)
    dprevf[10] = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[68] >>> 0) & 0x1) << 4) | (((nv[68] >>> 0) & 0x1) << 5) | (((nv[68] >>> 0) & 0x1) << 6) | (((nv[68] >>> 0) & 0x1) << 7) | (((nv[68] >>> 0) & 0x1) << 8) | (((nv[68] >>> 0) & 0x1) << 9) | (((nv[68] >>> 0) & 0x1) << 10) | (((nv[68] >>> 0) & 0x1) << 11) | (((nv[68] >>> 0) & 0x1) << 12) | (((nv[68] >>> 0) & 0x1) << 13) | (((nv[68] >>> 0) & 0x1) << 14) | (((nv[68] >>> 0) & 0x1) << 15) | (((nv[68] >>> 0) & 0x1) << 16) | (((nv[68] >>> 0) & 0x1) << 17) | (((nv[68] >>> 0) & 0x1) << 18) | (((nv[68] >>> 0) & 0x1) << 19) | (((nv[68] >>> 0) & 0x1) << 20) | (((nv[68] >>> 0) & 0x1) << 21) | (((nv[68] >>> 0) & 0x1) << 22) | (((nv[68] >>> 0) & 0x1) << 23)
    dprevf[11] = ((nv[20] >>> 3) & 0xffffff)
    dprevf[12] = ((nv[15] >>> 0) & 0x1)
    cprevf[4] = ((nv[15] >>> 0) & 0x1)   # R1[1] frame
    dprevf[13] = ((nv[26] >>> 0) & 0x1)
    dprevf[14] = ((nv[39] >>> 0) & 0xffffff)
    dprevf[15] = ((nv[59] >>> 4) & 0xffffff)
    dprevf[16] = ((nv[15] >>> 0) & 0x1)
    return nothing
end
function ldi_rsntr4_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    _ic1 = cx.comp.insts[12]
    _ic2 = cx.comp.insts[17]
    _ic3 = cx.comp.insts[18]
    _ic4 = cx.comp.insts[21]
    # R2[1]
    pv[1] = ((nv[26] >>> 0) & 0x1)
    pv[2] = ((nv[42] >>> 0) & 0xffffff)
    pv[3] = ((nv[62] >>> 4) & 0xffffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 2] = fire_seq_nxt(103, pv, _ic1.nslot, fpres[1] ? forced[1] : nxt[off + 2], _ic1.wids)
    # R3[1]
    pv[1] = ((nv[26] >>> 0) & 0x1)
    pv[2] = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[68] >>> 0) & 0x1) << 4) | (((nv[68] >>> 0) & 0x1) << 5) | (((nv[68] >>> 0) & 0x1) << 6) | (((nv[68] >>> 0) & 0x1) << 7) | (((nv[68] >>> 0) & 0x1) << 8) | (((nv[68] >>> 0) & 0x1) << 9) | (((nv[68] >>> 0) & 0x1) << 10) | (((nv[68] >>> 0) & 0x1) << 11) | (((nv[68] >>> 0) & 0x1) << 12) | (((nv[68] >>> 0) & 0x1) << 13) | (((nv[68] >>> 0) & 0x1) << 14) | (((nv[68] >>> 0) & 0x1) << 15) | (((nv[68] >>> 0) & 0x1) << 16) | (((nv[68] >>> 0) & 0x1) << 17) | (((nv[68] >>> 0) & 0x1) << 18) | (((nv[68] >>> 0) & 0x1) << 19) | (((nv[68] >>> 0) & 0x1) << 20) | (((nv[68] >>> 0) & 0x1) << 21) | (((nv[68] >>> 0) & 0x1) << 22) | (((nv[68] >>> 0) & 0x1) << 23)
    pv[3] = ((nv[69] >>> 1) & 0xffffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 3] = fire_seq_nxt(103, pv, _ic2.nslot, fpres[2] ? forced[2] : nxt[off + 3], _ic2.wids)
    # R4[1]
    pv[1] = ((nv[26] >>> 0) & 0x1)
    pv[2] = ((nv[68] >>> 0) & 0x1) | (((nv[68] >>> 0) & 0x1) << 1) | (((nv[68] >>> 0) & 0x1) << 2) | (((nv[68] >>> 0) & 0x1) << 3) | (((nv[68] >>> 0) & 0x1) << 4) | (((nv[68] >>> 0) & 0x1) << 5) | (((nv[68] >>> 0) & 0x1) << 6) | (((nv[68] >>> 0) & 0x1) << 7) | (((nv[68] >>> 0) & 0x1) << 8) | (((nv[68] >>> 0) & 0x1) << 9) | (((nv[68] >>> 0) & 0x1) << 10) | (((nv[68] >>> 0) & 0x1) << 11) | (((nv[68] >>> 0) & 0x1) << 12) | (((nv[68] >>> 0) & 0x1) << 13) | (((nv[68] >>> 0) & 0x1) << 14) | (((nv[68] >>> 0) & 0x1) << 15) | (((nv[68] >>> 0) & 0x1) << 16) | (((nv[68] >>> 0) & 0x1) << 17) | (((nv[68] >>> 0) & 0x1) << 18) | (((nv[68] >>> 0) & 0x1) << 19) | (((nv[68] >>> 0) & 0x1) << 20) | (((nv[68] >>> 0) & 0x1) << 21) | (((nv[68] >>> 0) & 0x1) << 22) | (((nv[68] >>> 0) & 0x1) << 23)
    pv[3] = ((nv[20] >>> 3) & 0xffffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 4] = fire_seq_nxt(103, pv, _ic3.nslot, fpres[3] ? forced[3] : nxt[off + 4], _ic3.wids)
    # R1[1]
    pv[1] = ((nv[26] >>> 0) & 0x1)
    pv[2] = ((nv[39] >>> 0) & 0xffffff)
    pv[3] = ((nv[59] >>> 4) & 0xffffff)
    pv[4] = ((nv[15] >>> 0) & 0x1)
    nxt[off + 5] = fire_seq_nxt(103, pv, _ic4.nslot, fpres[4] ? forced[4] : nxt[off + 5], _ic4.wids)
    return nothing
end
_gen_reg_settle!(FPK("5f53cda6fde4f9b6"), ldi_rsntr4_yml_settle, ldi_rsntr4_yml_final)

# ---- level: km_cs_mult4.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr4.yml)  fingerprint 5e67bb7abcc4ffb0
function km_cs_mult4_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # model TILO_0 (TI_LO, mid 6), n=1, ng=0
        # TILO_0[1]
        ov[1] = zero(UInt64)
        nv[33] = (nv[33] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # subcell COEFFMUX (kind 3) -> KM_COEFF_MUX4 (subs[1]), region size 2
    sub = get_ctx!(cx.reg, cx.comp.subs[1])
        # COEFFMUX[1]
        lim = cx.limb
        fill!(lim, zero(UInt64))
        pv[1] = ((nv[18] >>> 0) & 0xffffff)
        lim[1] = pv[1]
        scatterbits_seg!(lim, 2, 0, 64, ((nv[7] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 3, 0, 64, ((nv[8] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 4, 0, 64, ((nv[9] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 5, 0, 64, ((nv[10] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 6, 0, 64, ((nv[11] >>> 0) & 0xffffffffffffffff))
        scatterbits_seg!(lim, 7, 0, 64, ((nv[12] >>> 0) & 0xffffffffffffffff))
        step_into!(sub, cur, off + 2, nxt, cx.limb, 0, false, depth + 1)
        copysg_seg!(nv, sub.netval, 11, 0, 20, 0, 8)
        copysg_seg!(nv, sub.netval, 12, 0, 23, 0, 12)
        copysg_seg!(nv, sub.netval, 13, 0, 26, 0, 16)
        copysg_seg!(nv, sub.netval, 14, 0, 28, 0, 20)
        copysg_seg!(nv, sub.netval, 15, 0, 30, 0, 24)
        copysg_seg!(nv, sub.netval, 16, 0, 32, 0, 24)
    # model BUFS0A (BUF20_1X1, mid 4), n=1, ng=1
        # BUFS0A[1]
        pv[1] = ((nv[20] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[21] = (nv[21] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFS0B (BUF20_1X1, mid 4), n=1, ng=1
        # BUFS0B[1]
        pv[1] = ((nv[20] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[22] = (nv[22] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFS1A (BUF20_1X1, mid 4), n=1, ng=1
        # BUFS1A[1]
        pv[1] = ((nv[23] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[24] = (nv[24] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFS1B (BUF20_1X1, mid 4), n=1, ng=1
        # BUFS1B[1]
        pv[1] = ((nv[23] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[25] = (nv[25] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFS2 (BUF20_1X1, mid 4), n=1, ng=1
        # BUFS2[1]
        pv[1] = ((nv[26] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[27] = (nv[27] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFS3 (BUF16_1X1, mid 4), n=1, ng=1
        # BUFS3[1]
        pv[1] = ((nv[28] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[29] = (nv[29] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model BUFS4 (BUF16_1X1, mid 4), n=1, ng=1
        # BUFS4[1]
        pv[1] = ((nv[30] >>> 23) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[31] = (nv[31] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
    # model CSA0 (CSA28_A3, mid 23), n=1, ng=3
        # CSA0[1]
        pv[1] = ((nv[20] >>> 0) & 0x7f) | (((nv[22] >>> 0) & 0x1) << 7) | (((nv[22] >>> 0) & 0x1) << 8) | (((nv[22] >>> 0) & 0x1) << 9) | (((nv[22] >>> 0) & 0x1) << 10) | (((nv[22] >>> 0) & 0x1) << 11) | (((nv[22] >>> 0) & 0x1) << 12) | (((nv[22] >>> 0) & 0x1) << 13) | (((nv[22] >>> 0) & 0x1) << 14) | (((nv[22] >>> 0) & 0x1) << 15) | (((nv[22] >>> 0) & 0x1) << 16) | (((nv[21] >>> 0) & 0x1) << 17) | (((nv[21] >>> 0) & 0x1) << 18) | (((nv[21] >>> 0) & 0x1) << 19) | (((nv[21] >>> 0) & 0x1) << 20) | (((nv[21] >>> 0) & 0x1) << 21) | (((nv[21] >>> 0) & 0x1) << 22) | (((nv[21] >>> 0) & 0x1) << 23) | (((nv[21] >>> 0) & 0x1) << 24) | (((nv[21] >>> 0) & 0x1) << 25) | (((nv[21] >>> 0) & 0x1) << 26) | (((nv[21] >>> 0) & 0x1) << 27)
        pv[2] = ((nv[23] >>> 0) & 0x7ff) | (((nv[25] >>> 0) & 0x1) << 11) | (((nv[25] >>> 0) & 0x1) << 12) | (((nv[25] >>> 0) & 0x1) << 13) | (((nv[25] >>> 0) & 0x1) << 14) | (((nv[25] >>> 0) & 0x1) << 15) | (((nv[25] >>> 0) & 0x1) << 16) | (((nv[25] >>> 0) & 0x1) << 17) | (((nv[25] >>> 0) & 0x1) << 18) | (((nv[24] >>> 0) & 0x1) << 19) | (((nv[24] >>> 0) & 0x1) << 20) | (((nv[24] >>> 0) & 0x1) << 21) | (((nv[24] >>> 0) & 0x1) << 22) | (((nv[24] >>> 0) & 0x1) << 23) | (((nv[24] >>> 0) & 0x1) << 24) | (((nv[24] >>> 0) & 0x1) << 25) | (((nv[24] >>> 0) & 0x1) << 26) | (((nv[24] >>> 0) & 0x1) << 27)
        pv[3] = ((nv[26] >>> 0) & 0x7fff) | (((nv[27] >>> 0) & 0x1) << 15) | (((nv[27] >>> 0) & 0x1) << 16) | (((nv[27] >>> 0) & 0x1) << 17) | (((nv[27] >>> 0) & 0x1) << 18) | (((nv[27] >>> 0) & 0x1) << 19) | (((nv[27] >>> 0) & 0x1) << 20) | (((nv[27] >>> 0) & 0x1) << 21) | (((nv[27] >>> 0) & 0x1) << 22) | (((nv[27] >>> 0) & 0x1) << 23) | (((nv[27] >>> 0) & 0x1) << 24) | (((nv[27] >>> 0) & 0x1) << 25) | (((nv[27] >>> 0) & 0x1) << 26) | (((nv[27] >>> 0) & 0x1) << 27)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[2] = (nv[2] & 0xffffffffe0000000) | (((ov[2] >>> 0) & 0x1fffffff) << 0)
        nv[14] = (nv[14] & 0xffffffffe0000000) | (((ov[1] >>> 0) & 0x1fffffff) << 0)
    # model CSA1 (CSA28_A2S1E, mid 25), n=1, ng=4
        # CSA1[1]
        pv[1] = ((nv[30] >>> 0) & 0x7fffff) | (((nv[31] >>> 0) & 0x1) << 23) | (((nv[31] >>> 0) & 0x1) << 24) | (((nv[31] >>> 0) & 0x1) << 25) | (((nv[31] >>> 0) & 0x1) << 26) | (((nv[31] >>> 0) & 0x1) << 27)
        pv[2] = ((nv[33] >>> 0) & 0x1) | (((nv[33] >>> 0) & 0x1) << 1) | (((nv[33] >>> 0) & 0x1) << 2) | (((nv[33] >>> 0) & 0x1) << 3) | (((nv[32] >>> 0) & 0xffffff) << 4)
        pv[3] = ((nv[33] >>> 0) & 0x1) | (((nv[33] >>> 0) & 0x1) << 1) | (((nv[33] >>> 0) & 0x1) << 2) | (((nv[33] >>> 0) & 0x1) << 3) | (((nv[10] >>> 0) & 0xffffff) << 4)
        pv[4] = ((nv[18] >>> 23) & 0x1)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _r4 = pv[4]
        _cen = (_r4 != 0)
        _cc = (~(_r3 & (_cen ? 0xfffffff : zero(UInt64))) & 0xfffffff)
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | one(UInt64))
        nv[3] = (nv[3] & 0xffffffffe0000000) | (((ov[2] >>> 0) & 0x1fffffff) << 0)
        nv[15] = (nv[15] & 0xffffffffe0000000) | (((ov[1] >>> 0) & 0x1fffffff) << 0)
    # model CSA2 (CSA28_A3, mid 23), n=1, ng=3
        # CSA2[1]
        pv[1] = ((nv[14] >>> 0) & 0xfffffff)
        pv[2] = ((nv[2] >>> 0) & 0xfffffff)
        pv[3] = ((nv[28] >>> 0) & 0x7ffff) | (((nv[29] >>> 0) & 0x1) << 19) | (((nv[29] >>> 0) & 0x1) << 20) | (((nv[29] >>> 0) & 0x1) << 21) | (((nv[29] >>> 0) & 0x1) << 22) | (((nv[29] >>> 0) & 0x1) << 23) | (((nv[29] >>> 0) & 0x1) << 24) | (((nv[29] >>> 0) & 0x1) << 25) | (((nv[29] >>> 0) & 0x1) << 26) | (((nv[29] >>> 0) & 0x1) << 27)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[4] = (nv[4] & 0xffffffffe0000000) | (((ov[2] >>> 0) & 0x1fffffff) << 0)
        nv[16] = (nv[16] & 0xffffffffe0000000) | (((ov[1] >>> 0) & 0x1fffffff) << 0)
    # model CSA3 (CSA28_A3, mid 23), n=1, ng=3
        # CSA3[1]
        pv[1] = ((nv[16] >>> 0) & 0xfffffff)
        pv[2] = ((nv[4] >>> 0) & 0xfffffff)
        pv[3] = ((nv[15] >>> 0) & 0xfffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[5] = (nv[5] & 0xffffffffe0000000) | (((ov[2] >>> 0) & 0x1fffffff) << 0)
        nv[17] = (nv[17] & 0xffffffffe0000000) | (((ov[1] >>> 0) & 0x1fffffff) << 0)
    # model CSA4 (CSA28_A3, mid 23), n=1, ng=3
        # CSA4[1]
        pv[1] = ((nv[17] >>> 0) & 0xfffffff)
        pv[2] = ((nv[5] >>> 0) & 0xfffffff)
        pv[3] = ((nv[3] >>> 0) & 0xfffffff)
        _r1 = pv[1]
        _r2 = pv[2]
        _r3 = pv[3]
        _cc = _r3
        _s = ((_r1 ⊻ _r2) ⊻ _cc)
        _sx = ((_s >>> 27) & one(UInt64)) << 28
        ov[1] = (_s | _sx)
        ov[2] = (((((_r1 & _r2) | (_r1 & _cc)) | (_r2 & _cc)) << 1) | zero(UInt64))
        nv[1] = (nv[1] & 0xfffffffff0000000) | (((ov[2] >>> 0) & 0xfffffff) << 0)
        nv[6] = (nv[6] & 0xfffffffffffffffe) | (((ov[2] >>> 28) & 0x1) << 0)
        nv[13] = (nv[13] & 0xfffffffff0000000) | (((ov[1] >>> 0) & 0xfffffff) << 0)
        nv[19] = (nv[19] & 0xfffffffffffffffe) | (((ov[1] >>> 28) & 0x1) << 0)
end
_gen_reg!(FPK("5e67bb7abcc4ffb0"), km_cs_mult4_yml)
function km_cs_mult4_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_cs_mult4_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function km_cs_mult4_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("5e67bb7abcc4ffb0"), km_cs_mult4_yml_settle, km_cs_mult4_yml_final)

# ---- level: km_coeff_mux4.yml  (from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr4.yml)  fingerprint f7ab73672518e344
function km_coeff_mux4_yml(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    ov = cx.ov
    fill!(nv, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)
    # model BUF[7:0] (BUF20_1X1, mid 4), n=8, ng=1
        # BUF[7:0][1]
        pv[1] = ((nv[7] >>> 0) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # BUF[7:0][2]
        pv[1] = ((nv[7] >>> 1) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # BUF[7:0][3]
        pv[1] = ((nv[7] >>> 2) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # BUF[7:0][4]
        pv[1] = ((nv[7] >>> 3) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # BUF[7:0][5]
        pv[1] = ((nv[7] >>> 4) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # BUF[7:0][6]
        pv[1] = ((nv[7] >>> 5) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # BUF[7:0][7]
        pv[1] = ((nv[7] >>> 6) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # BUF[7:0][8]
        pv[1] = ((nv[7] >>> 7) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[8] = (nv[8] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
    # model BUFA[22:8] (BUF20_1X1, mid 4), n=15, ng=1
        # BUFA[22:8][1]
        pv[1] = ((nv[7] >>> 8) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # BUFA[22:8][2]
        pv[1] = ((nv[7] >>> 9) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # BUFA[22:8][3]
        pv[1] = ((nv[7] >>> 10) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # BUFA[22:8][4]
        pv[1] = ((nv[7] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # BUFA[22:8][5]
        pv[1] = ((nv[7] >>> 12) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # BUFA[22:8][6]
        pv[1] = ((nv[7] >>> 13) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # BUFA[22:8][7]
        pv[1] = ((nv[7] >>> 14) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # BUFA[22:8][8]
        pv[1] = ((nv[7] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # BUFA[22:8][9]
        pv[1] = ((nv[7] >>> 16) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # BUFA[22:8][10]
        pv[1] = ((nv[7] >>> 17) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # BUFA[22:8][11]
        pv[1] = ((nv[7] >>> 18) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # BUFA[22:8][12]
        pv[1] = ((nv[7] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # BUFA[22:8][13]
        pv[1] = ((nv[7] >>> 20) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # BUFA[22:8][14]
        pv[1] = ((nv[7] >>> 21) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # BUFA[22:8][15]
        pv[1] = ((nv[7] >>> 22) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[9] = (nv[9] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
    # model BUFB[22:8] (BUF20_1X1, mid 4), n=15, ng=1
        # BUFB[22:8][1]
        pv[1] = ((nv[7] >>> 8) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # BUFB[22:8][2]
        pv[1] = ((nv[7] >>> 9) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # BUFB[22:8][3]
        pv[1] = ((nv[7] >>> 10) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # BUFB[22:8][4]
        pv[1] = ((nv[7] >>> 11) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # BUFB[22:8][5]
        pv[1] = ((nv[7] >>> 12) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # BUFB[22:8][6]
        pv[1] = ((nv[7] >>> 13) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # BUFB[22:8][7]
        pv[1] = ((nv[7] >>> 14) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # BUFB[22:8][8]
        pv[1] = ((nv[7] >>> 15) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # BUFB[22:8][9]
        pv[1] = ((nv[7] >>> 16) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # BUFB[22:8][10]
        pv[1] = ((nv[7] >>> 17) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # BUFB[22:8][11]
        pv[1] = ((nv[7] >>> 18) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # BUFB[22:8][12]
        pv[1] = ((nv[7] >>> 19) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # BUFB[22:8][13]
        pv[1] = ((nv[7] >>> 20) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # BUFB[22:8][14]
        pv[1] = ((nv[7] >>> 21) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # BUFB[22:8][15]
        pv[1] = ((nv[7] >>> 22) & 0x1)
        _r1 = pv[1]
        ov[1] = _r1
        nv[10] = (nv[10] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
    # model MX0[7:0] (KM_MX_16X1B, mid 8), n=8, ng=17
        # MX0[7:0][1]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX0[7:0][2]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX0[7:0][3]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX0[7:0][4]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX0[7:0][5]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX0[7:0][6]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX0[7:0][7]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX0[7:0][8]
        pv[1] = ((nv[8] >>> 0) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[11] = (nv[11] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
    # model MX1[11:0] (KM_MX_16X1B, mid 8), n=12, ng=17
        # MX1[11:0][1]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX1[11:0][2]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX1[11:0][3]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX1[11:0][4]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX1[11:0][5]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX1[11:0][6]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX1[11:0][7]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX1[11:0][8]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX1[11:0][9]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX1[11:0][10]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX1[11:0][11]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX1[11:0][12]
        pv[1] = ((nv[8] >>> 4) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[12] = (nv[12] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
    # model MX2L[7:0] (KM_MX_16X1B, mid 8), n=8, ng=17
        # MX2L[7:0][1]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        pv[10] = ((nv[4] >>> 8) & 0x1)
        pv[11] = ((nv[4] >>> 32) & 0x1)
        pv[12] = ((nv[4] >>> 56) & 0x1)
        pv[13] = ((nv[5] >>> 16) & 0x1)
        pv[14] = ((nv[5] >>> 40) & 0x1)
        pv[15] = ((nv[6] >>> 0) & 0x1)
        pv[16] = ((nv[6] >>> 24) & 0x1)
        pv[17] = ((nv[6] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX2L[7:0][2]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        pv[10] = ((nv[4] >>> 9) & 0x1)
        pv[11] = ((nv[4] >>> 33) & 0x1)
        pv[12] = ((nv[4] >>> 57) & 0x1)
        pv[13] = ((nv[5] >>> 17) & 0x1)
        pv[14] = ((nv[5] >>> 41) & 0x1)
        pv[15] = ((nv[6] >>> 1) & 0x1)
        pv[16] = ((nv[6] >>> 25) & 0x1)
        pv[17] = ((nv[6] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX2L[7:0][3]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        pv[10] = ((nv[4] >>> 10) & 0x1)
        pv[11] = ((nv[4] >>> 34) & 0x1)
        pv[12] = ((nv[4] >>> 58) & 0x1)
        pv[13] = ((nv[5] >>> 18) & 0x1)
        pv[14] = ((nv[5] >>> 42) & 0x1)
        pv[15] = ((nv[6] >>> 2) & 0x1)
        pv[16] = ((nv[6] >>> 26) & 0x1)
        pv[17] = ((nv[6] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX2L[7:0][4]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        pv[10] = ((nv[4] >>> 11) & 0x1)
        pv[11] = ((nv[4] >>> 35) & 0x1)
        pv[12] = ((nv[4] >>> 59) & 0x1)
        pv[13] = ((nv[5] >>> 19) & 0x1)
        pv[14] = ((nv[5] >>> 43) & 0x1)
        pv[15] = ((nv[6] >>> 3) & 0x1)
        pv[16] = ((nv[6] >>> 27) & 0x1)
        pv[17] = ((nv[6] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX2L[7:0][5]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX2L[7:0][6]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX2L[7:0][7]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX2L[7:0][8]
        pv[1] = ((nv[9] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
    # model MX2H[7:0] (KM_MX_16X1B, mid 8), n=8, ng=17
        # MX2H[7:0][1]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX2H[7:0][2]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX2H[7:0][3]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX2H[7:0][4]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # MX2H[7:0][5]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX2H[7:0][6]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX2H[7:0][7]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX2H[7:0][8]
        pv[1] = ((nv[10] >>> 8) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[13] = (nv[13] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
    # model MX3L[9:0] (KM_MX_16X1B, mid 8), n=10, ng=17
        # MX3L[9:0][1]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 4) & 0x1)
        pv[3] = ((nv[1] >>> 28) & 0x1)
        pv[4] = ((nv[1] >>> 52) & 0x1)
        pv[5] = ((nv[2] >>> 12) & 0x1)
        pv[6] = ((nv[2] >>> 36) & 0x1)
        pv[7] = ((nv[2] >>> 60) & 0x1)
        pv[8] = ((nv[3] >>> 20) & 0x1)
        pv[9] = ((nv[3] >>> 44) & 0x1)
        pv[10] = ((nv[4] >>> 4) & 0x1)
        pv[11] = ((nv[4] >>> 28) & 0x1)
        pv[12] = ((nv[4] >>> 52) & 0x1)
        pv[13] = ((nv[5] >>> 12) & 0x1)
        pv[14] = ((nv[5] >>> 36) & 0x1)
        pv[15] = ((nv[5] >>> 60) & 0x1)
        pv[16] = ((nv[6] >>> 20) & 0x1)
        pv[17] = ((nv[6] >>> 44) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX3L[9:0][2]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 5) & 0x1)
        pv[3] = ((nv[1] >>> 29) & 0x1)
        pv[4] = ((nv[1] >>> 53) & 0x1)
        pv[5] = ((nv[2] >>> 13) & 0x1)
        pv[6] = ((nv[2] >>> 37) & 0x1)
        pv[7] = ((nv[2] >>> 61) & 0x1)
        pv[8] = ((nv[3] >>> 21) & 0x1)
        pv[9] = ((nv[3] >>> 45) & 0x1)
        pv[10] = ((nv[4] >>> 5) & 0x1)
        pv[11] = ((nv[4] >>> 29) & 0x1)
        pv[12] = ((nv[4] >>> 53) & 0x1)
        pv[13] = ((nv[5] >>> 13) & 0x1)
        pv[14] = ((nv[5] >>> 37) & 0x1)
        pv[15] = ((nv[5] >>> 61) & 0x1)
        pv[16] = ((nv[6] >>> 21) & 0x1)
        pv[17] = ((nv[6] >>> 45) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX3L[9:0][3]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 6) & 0x1)
        pv[3] = ((nv[1] >>> 30) & 0x1)
        pv[4] = ((nv[1] >>> 54) & 0x1)
        pv[5] = ((nv[2] >>> 14) & 0x1)
        pv[6] = ((nv[2] >>> 38) & 0x1)
        pv[7] = ((nv[2] >>> 62) & 0x1)
        pv[8] = ((nv[3] >>> 22) & 0x1)
        pv[9] = ((nv[3] >>> 46) & 0x1)
        pv[10] = ((nv[4] >>> 6) & 0x1)
        pv[11] = ((nv[4] >>> 30) & 0x1)
        pv[12] = ((nv[4] >>> 54) & 0x1)
        pv[13] = ((nv[5] >>> 14) & 0x1)
        pv[14] = ((nv[5] >>> 38) & 0x1)
        pv[15] = ((nv[5] >>> 62) & 0x1)
        pv[16] = ((nv[6] >>> 22) & 0x1)
        pv[17] = ((nv[6] >>> 46) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX3L[9:0][4]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 7) & 0x1)
        pv[3] = ((nv[1] >>> 31) & 0x1)
        pv[4] = ((nv[1] >>> 55) & 0x1)
        pv[5] = ((nv[2] >>> 15) & 0x1)
        pv[6] = ((nv[2] >>> 39) & 0x1)
        pv[7] = ((nv[2] >>> 63) & 0x1)
        pv[8] = ((nv[3] >>> 23) & 0x1)
        pv[9] = ((nv[3] >>> 47) & 0x1)
        pv[10] = ((nv[4] >>> 7) & 0x1)
        pv[11] = ((nv[4] >>> 31) & 0x1)
        pv[12] = ((nv[4] >>> 55) & 0x1)
        pv[13] = ((nv[5] >>> 15) & 0x1)
        pv[14] = ((nv[5] >>> 39) & 0x1)
        pv[15] = ((nv[5] >>> 63) & 0x1)
        pv[16] = ((nv[6] >>> 23) & 0x1)
        pv[17] = ((nv[6] >>> 47) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX3L[9:0][5]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        pv[10] = ((nv[4] >>> 8) & 0x1)
        pv[11] = ((nv[4] >>> 32) & 0x1)
        pv[12] = ((nv[4] >>> 56) & 0x1)
        pv[13] = ((nv[5] >>> 16) & 0x1)
        pv[14] = ((nv[5] >>> 40) & 0x1)
        pv[15] = ((nv[6] >>> 0) & 0x1)
        pv[16] = ((nv[6] >>> 24) & 0x1)
        pv[17] = ((nv[6] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX3L[9:0][6]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        pv[10] = ((nv[4] >>> 9) & 0x1)
        pv[11] = ((nv[4] >>> 33) & 0x1)
        pv[12] = ((nv[4] >>> 57) & 0x1)
        pv[13] = ((nv[5] >>> 17) & 0x1)
        pv[14] = ((nv[5] >>> 41) & 0x1)
        pv[15] = ((nv[6] >>> 1) & 0x1)
        pv[16] = ((nv[6] >>> 25) & 0x1)
        pv[17] = ((nv[6] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX3L[9:0][7]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        pv[10] = ((nv[4] >>> 10) & 0x1)
        pv[11] = ((nv[4] >>> 34) & 0x1)
        pv[12] = ((nv[4] >>> 58) & 0x1)
        pv[13] = ((nv[5] >>> 18) & 0x1)
        pv[14] = ((nv[5] >>> 42) & 0x1)
        pv[15] = ((nv[6] >>> 2) & 0x1)
        pv[16] = ((nv[6] >>> 26) & 0x1)
        pv[17] = ((nv[6] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX3L[9:0][8]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        pv[10] = ((nv[4] >>> 11) & 0x1)
        pv[11] = ((nv[4] >>> 35) & 0x1)
        pv[12] = ((nv[4] >>> 59) & 0x1)
        pv[13] = ((nv[5] >>> 19) & 0x1)
        pv[14] = ((nv[5] >>> 43) & 0x1)
        pv[15] = ((nv[6] >>> 3) & 0x1)
        pv[16] = ((nv[6] >>> 27) & 0x1)
        pv[17] = ((nv[6] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX3L[9:0][9]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX3L[9:0][10]
        pv[1] = ((nv[9] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
    # model MX3H[9:0] (KM_MX_16X1B, mid 8), n=10, ng=17
        # MX3H[9:0][1]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX3H[9:0][2]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
        # MX3H[9:0][3]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX3H[9:0][4]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX3H[9:0][5]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX3H[9:0][6]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # MX3H[9:0][7]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # MX3H[9:0][8]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # MX3H[9:0][9]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # MX3H[9:0][10]
        pv[1] = ((nv[10] >>> 12) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[14] = (nv[14] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
    # model MX4L[11:0] (KM_MX_16X1B, mid 8), n=12, ng=17
        # MX4L[11:0][1]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 0) & 0x1)
        pv[3] = ((nv[1] >>> 24) & 0x1)
        pv[4] = ((nv[1] >>> 48) & 0x1)
        pv[5] = ((nv[2] >>> 8) & 0x1)
        pv[6] = ((nv[2] >>> 32) & 0x1)
        pv[7] = ((nv[2] >>> 56) & 0x1)
        pv[8] = ((nv[3] >>> 16) & 0x1)
        pv[9] = ((nv[3] >>> 40) & 0x1)
        pv[10] = ((nv[4] >>> 0) & 0x1)
        pv[11] = ((nv[4] >>> 24) & 0x1)
        pv[12] = ((nv[4] >>> 48) & 0x1)
        pv[13] = ((nv[5] >>> 8) & 0x1)
        pv[14] = ((nv[5] >>> 32) & 0x1)
        pv[15] = ((nv[5] >>> 56) & 0x1)
        pv[16] = ((nv[6] >>> 16) & 0x1)
        pv[17] = ((nv[6] >>> 40) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX4L[11:0][2]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 1) & 0x1)
        pv[3] = ((nv[1] >>> 25) & 0x1)
        pv[4] = ((nv[1] >>> 49) & 0x1)
        pv[5] = ((nv[2] >>> 9) & 0x1)
        pv[6] = ((nv[2] >>> 33) & 0x1)
        pv[7] = ((nv[2] >>> 57) & 0x1)
        pv[8] = ((nv[3] >>> 17) & 0x1)
        pv[9] = ((nv[3] >>> 41) & 0x1)
        pv[10] = ((nv[4] >>> 1) & 0x1)
        pv[11] = ((nv[4] >>> 25) & 0x1)
        pv[12] = ((nv[4] >>> 49) & 0x1)
        pv[13] = ((nv[5] >>> 9) & 0x1)
        pv[14] = ((nv[5] >>> 33) & 0x1)
        pv[15] = ((nv[5] >>> 57) & 0x1)
        pv[16] = ((nv[6] >>> 17) & 0x1)
        pv[17] = ((nv[6] >>> 41) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX4L[11:0][3]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 2) & 0x1)
        pv[3] = ((nv[1] >>> 26) & 0x1)
        pv[4] = ((nv[1] >>> 50) & 0x1)
        pv[5] = ((nv[2] >>> 10) & 0x1)
        pv[6] = ((nv[2] >>> 34) & 0x1)
        pv[7] = ((nv[2] >>> 58) & 0x1)
        pv[8] = ((nv[3] >>> 18) & 0x1)
        pv[9] = ((nv[3] >>> 42) & 0x1)
        pv[10] = ((nv[4] >>> 2) & 0x1)
        pv[11] = ((nv[4] >>> 26) & 0x1)
        pv[12] = ((nv[4] >>> 50) & 0x1)
        pv[13] = ((nv[5] >>> 10) & 0x1)
        pv[14] = ((nv[5] >>> 34) & 0x1)
        pv[15] = ((nv[5] >>> 58) & 0x1)
        pv[16] = ((nv[6] >>> 18) & 0x1)
        pv[17] = ((nv[6] >>> 42) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX4L[11:0][4]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 3) & 0x1)
        pv[3] = ((nv[1] >>> 27) & 0x1)
        pv[4] = ((nv[1] >>> 51) & 0x1)
        pv[5] = ((nv[2] >>> 11) & 0x1)
        pv[6] = ((nv[2] >>> 35) & 0x1)
        pv[7] = ((nv[2] >>> 59) & 0x1)
        pv[8] = ((nv[3] >>> 19) & 0x1)
        pv[9] = ((nv[3] >>> 43) & 0x1)
        pv[10] = ((nv[4] >>> 3) & 0x1)
        pv[11] = ((nv[4] >>> 27) & 0x1)
        pv[12] = ((nv[4] >>> 51) & 0x1)
        pv[13] = ((nv[5] >>> 11) & 0x1)
        pv[14] = ((nv[5] >>> 35) & 0x1)
        pv[15] = ((nv[5] >>> 59) & 0x1)
        pv[16] = ((nv[6] >>> 19) & 0x1)
        pv[17] = ((nv[6] >>> 43) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX4L[11:0][5]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 4) & 0x1)
        pv[3] = ((nv[1] >>> 28) & 0x1)
        pv[4] = ((nv[1] >>> 52) & 0x1)
        pv[5] = ((nv[2] >>> 12) & 0x1)
        pv[6] = ((nv[2] >>> 36) & 0x1)
        pv[7] = ((nv[2] >>> 60) & 0x1)
        pv[8] = ((nv[3] >>> 20) & 0x1)
        pv[9] = ((nv[3] >>> 44) & 0x1)
        pv[10] = ((nv[4] >>> 4) & 0x1)
        pv[11] = ((nv[4] >>> 28) & 0x1)
        pv[12] = ((nv[4] >>> 52) & 0x1)
        pv[13] = ((nv[5] >>> 12) & 0x1)
        pv[14] = ((nv[5] >>> 36) & 0x1)
        pv[15] = ((nv[5] >>> 60) & 0x1)
        pv[16] = ((nv[6] >>> 20) & 0x1)
        pv[17] = ((nv[6] >>> 44) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX4L[11:0][6]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 5) & 0x1)
        pv[3] = ((nv[1] >>> 29) & 0x1)
        pv[4] = ((nv[1] >>> 53) & 0x1)
        pv[5] = ((nv[2] >>> 13) & 0x1)
        pv[6] = ((nv[2] >>> 37) & 0x1)
        pv[7] = ((nv[2] >>> 61) & 0x1)
        pv[8] = ((nv[3] >>> 21) & 0x1)
        pv[9] = ((nv[3] >>> 45) & 0x1)
        pv[10] = ((nv[4] >>> 5) & 0x1)
        pv[11] = ((nv[4] >>> 29) & 0x1)
        pv[12] = ((nv[4] >>> 53) & 0x1)
        pv[13] = ((nv[5] >>> 13) & 0x1)
        pv[14] = ((nv[5] >>> 37) & 0x1)
        pv[15] = ((nv[5] >>> 61) & 0x1)
        pv[16] = ((nv[6] >>> 21) & 0x1)
        pv[17] = ((nv[6] >>> 45) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX4L[11:0][7]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 6) & 0x1)
        pv[3] = ((nv[1] >>> 30) & 0x1)
        pv[4] = ((nv[1] >>> 54) & 0x1)
        pv[5] = ((nv[2] >>> 14) & 0x1)
        pv[6] = ((nv[2] >>> 38) & 0x1)
        pv[7] = ((nv[2] >>> 62) & 0x1)
        pv[8] = ((nv[3] >>> 22) & 0x1)
        pv[9] = ((nv[3] >>> 46) & 0x1)
        pv[10] = ((nv[4] >>> 6) & 0x1)
        pv[11] = ((nv[4] >>> 30) & 0x1)
        pv[12] = ((nv[4] >>> 54) & 0x1)
        pv[13] = ((nv[5] >>> 14) & 0x1)
        pv[14] = ((nv[5] >>> 38) & 0x1)
        pv[15] = ((nv[5] >>> 62) & 0x1)
        pv[16] = ((nv[6] >>> 22) & 0x1)
        pv[17] = ((nv[6] >>> 46) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX4L[11:0][8]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 7) & 0x1)
        pv[3] = ((nv[1] >>> 31) & 0x1)
        pv[4] = ((nv[1] >>> 55) & 0x1)
        pv[5] = ((nv[2] >>> 15) & 0x1)
        pv[6] = ((nv[2] >>> 39) & 0x1)
        pv[7] = ((nv[2] >>> 63) & 0x1)
        pv[8] = ((nv[3] >>> 23) & 0x1)
        pv[9] = ((nv[3] >>> 47) & 0x1)
        pv[10] = ((nv[4] >>> 7) & 0x1)
        pv[11] = ((nv[4] >>> 31) & 0x1)
        pv[12] = ((nv[4] >>> 55) & 0x1)
        pv[13] = ((nv[5] >>> 15) & 0x1)
        pv[14] = ((nv[5] >>> 39) & 0x1)
        pv[15] = ((nv[5] >>> 63) & 0x1)
        pv[16] = ((nv[6] >>> 23) & 0x1)
        pv[17] = ((nv[6] >>> 47) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX4L[11:0][9]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        pv[10] = ((nv[4] >>> 8) & 0x1)
        pv[11] = ((nv[4] >>> 32) & 0x1)
        pv[12] = ((nv[4] >>> 56) & 0x1)
        pv[13] = ((nv[5] >>> 16) & 0x1)
        pv[14] = ((nv[5] >>> 40) & 0x1)
        pv[15] = ((nv[6] >>> 0) & 0x1)
        pv[16] = ((nv[6] >>> 24) & 0x1)
        pv[17] = ((nv[6] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX4L[11:0][10]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        pv[10] = ((nv[4] >>> 9) & 0x1)
        pv[11] = ((nv[4] >>> 33) & 0x1)
        pv[12] = ((nv[4] >>> 57) & 0x1)
        pv[13] = ((nv[5] >>> 17) & 0x1)
        pv[14] = ((nv[5] >>> 41) & 0x1)
        pv[15] = ((nv[6] >>> 1) & 0x1)
        pv[16] = ((nv[6] >>> 25) & 0x1)
        pv[17] = ((nv[6] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX4L[11:0][11]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        pv[10] = ((nv[4] >>> 10) & 0x1)
        pv[11] = ((nv[4] >>> 34) & 0x1)
        pv[12] = ((nv[4] >>> 58) & 0x1)
        pv[13] = ((nv[5] >>> 18) & 0x1)
        pv[14] = ((nv[5] >>> 42) & 0x1)
        pv[15] = ((nv[6] >>> 2) & 0x1)
        pv[16] = ((nv[6] >>> 26) & 0x1)
        pv[17] = ((nv[6] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX4L[11:0][12]
        pv[1] = ((nv[9] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        pv[10] = ((nv[4] >>> 11) & 0x1)
        pv[11] = ((nv[4] >>> 35) & 0x1)
        pv[12] = ((nv[4] >>> 59) & 0x1)
        pv[13] = ((nv[5] >>> 19) & 0x1)
        pv[14] = ((nv[5] >>> 43) & 0x1)
        pv[15] = ((nv[6] >>> 3) & 0x1)
        pv[16] = ((nv[6] >>> 27) & 0x1)
        pv[17] = ((nv[6] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
    # model MX4H[11:0] (KM_MX_16X1B, mid 8), n=12, ng=17
        # MX4H[11:0][1]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        pv[10] = ((nv[4] >>> 12) & 0x1)
        pv[11] = ((nv[4] >>> 36) & 0x1)
        pv[12] = ((nv[4] >>> 60) & 0x1)
        pv[13] = ((nv[5] >>> 20) & 0x1)
        pv[14] = ((nv[5] >>> 44) & 0x1)
        pv[15] = ((nv[6] >>> 4) & 0x1)
        pv[16] = ((nv[6] >>> 28) & 0x1)
        pv[17] = ((nv[6] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX4H[11:0][2]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        pv[10] = ((nv[4] >>> 13) & 0x1)
        pv[11] = ((nv[4] >>> 37) & 0x1)
        pv[12] = ((nv[4] >>> 61) & 0x1)
        pv[13] = ((nv[5] >>> 21) & 0x1)
        pv[14] = ((nv[5] >>> 45) & 0x1)
        pv[15] = ((nv[6] >>> 5) & 0x1)
        pv[16] = ((nv[6] >>> 29) & 0x1)
        pv[17] = ((nv[6] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX4H[11:0][3]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        pv[10] = ((nv[4] >>> 14) & 0x1)
        pv[11] = ((nv[4] >>> 38) & 0x1)
        pv[12] = ((nv[4] >>> 62) & 0x1)
        pv[13] = ((nv[5] >>> 22) & 0x1)
        pv[14] = ((nv[5] >>> 46) & 0x1)
        pv[15] = ((nv[6] >>> 6) & 0x1)
        pv[16] = ((nv[6] >>> 30) & 0x1)
        pv[17] = ((nv[6] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX4H[11:0][4]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        pv[10] = ((nv[4] >>> 15) & 0x1)
        pv[11] = ((nv[4] >>> 39) & 0x1)
        pv[12] = ((nv[4] >>> 63) & 0x1)
        pv[13] = ((nv[5] >>> 23) & 0x1)
        pv[14] = ((nv[5] >>> 47) & 0x1)
        pv[15] = ((nv[6] >>> 7) & 0x1)
        pv[16] = ((nv[6] >>> 31) & 0x1)
        pv[17] = ((nv[6] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # MX4H[11:0][5]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        pv[10] = ((nv[4] >>> 16) & 0x1)
        pv[11] = ((nv[4] >>> 40) & 0x1)
        pv[12] = ((nv[5] >>> 0) & 0x1)
        pv[13] = ((nv[5] >>> 24) & 0x1)
        pv[14] = ((nv[5] >>> 48) & 0x1)
        pv[15] = ((nv[6] >>> 8) & 0x1)
        pv[16] = ((nv[6] >>> 32) & 0x1)
        pv[17] = ((nv[6] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # MX4H[11:0][6]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        pv[10] = ((nv[4] >>> 17) & 0x1)
        pv[11] = ((nv[4] >>> 41) & 0x1)
        pv[12] = ((nv[5] >>> 1) & 0x1)
        pv[13] = ((nv[5] >>> 25) & 0x1)
        pv[14] = ((nv[5] >>> 49) & 0x1)
        pv[15] = ((nv[6] >>> 9) & 0x1)
        pv[16] = ((nv[6] >>> 33) & 0x1)
        pv[17] = ((nv[6] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # MX4H[11:0][7]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        pv[10] = ((nv[4] >>> 18) & 0x1)
        pv[11] = ((nv[4] >>> 42) & 0x1)
        pv[12] = ((nv[5] >>> 2) & 0x1)
        pv[13] = ((nv[5] >>> 26) & 0x1)
        pv[14] = ((nv[5] >>> 50) & 0x1)
        pv[15] = ((nv[6] >>> 10) & 0x1)
        pv[16] = ((nv[6] >>> 34) & 0x1)
        pv[17] = ((nv[6] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # MX4H[11:0][8]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        pv[10] = ((nv[4] >>> 19) & 0x1)
        pv[11] = ((nv[4] >>> 43) & 0x1)
        pv[12] = ((nv[5] >>> 3) & 0x1)
        pv[13] = ((nv[5] >>> 27) & 0x1)
        pv[14] = ((nv[5] >>> 51) & 0x1)
        pv[15] = ((nv[6] >>> 11) & 0x1)
        pv[16] = ((nv[6] >>> 35) & 0x1)
        pv[17] = ((nv[6] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # MX4H[11:0][9]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        pv[10] = ((nv[4] >>> 20) & 0x1)
        pv[11] = ((nv[4] >>> 44) & 0x1)
        pv[12] = ((nv[5] >>> 4) & 0x1)
        pv[13] = ((nv[5] >>> 28) & 0x1)
        pv[14] = ((nv[5] >>> 52) & 0x1)
        pv[15] = ((nv[6] >>> 12) & 0x1)
        pv[16] = ((nv[6] >>> 36) & 0x1)
        pv[17] = ((nv[6] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # MX4H[11:0][10]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        pv[10] = ((nv[4] >>> 21) & 0x1)
        pv[11] = ((nv[4] >>> 45) & 0x1)
        pv[12] = ((nv[5] >>> 5) & 0x1)
        pv[13] = ((nv[5] >>> 29) & 0x1)
        pv[14] = ((nv[5] >>> 53) & 0x1)
        pv[15] = ((nv[6] >>> 13) & 0x1)
        pv[16] = ((nv[6] >>> 37) & 0x1)
        pv[17] = ((nv[6] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # MX4H[11:0][11]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        pv[10] = ((nv[4] >>> 22) & 0x1)
        pv[11] = ((nv[4] >>> 46) & 0x1)
        pv[12] = ((nv[5] >>> 6) & 0x1)
        pv[13] = ((nv[5] >>> 30) & 0x1)
        pv[14] = ((nv[5] >>> 54) & 0x1)
        pv[15] = ((nv[6] >>> 14) & 0x1)
        pv[16] = ((nv[6] >>> 38) & 0x1)
        pv[17] = ((nv[6] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # MX4H[11:0][12]
        pv[1] = ((nv[10] >>> 16) & 0xf)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        pv[10] = ((nv[4] >>> 23) & 0x1)
        pv[11] = ((nv[4] >>> 47) & 0x1)
        pv[12] = ((nv[5] >>> 7) & 0x1)
        pv[13] = ((nv[5] >>> 31) & 0x1)
        pv[14] = ((nv[5] >>> 55) & 0x1)
        pv[15] = ((nv[6] >>> 15) & 0x1)
        pv[16] = ((nv[6] >>> 39) & 0x1)
        pv[17] = ((nv[6] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : (((_r1) == 8 ? pv[10] : (((_r1) == 9 ? pv[11] : (((_r1) == 10 ? pv[12] : (((_r1) == 11 ? pv[13] : (((_r1) == 12 ? pv[14] : (((_r1) == 13 ? pv[15] : (((_r1) == 14 ? pv[16] : (((_r1) == 15 ? pv[17] : zero(UInt64)))))))))))))))))))))))))))))))))
        nv[15] = (nv[15] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
    # model MX5L[11:0] (KM_MX_8X1B, mid 8), n=12, ng=9
        # MX5L[11:0][1]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 0) & 0x1)
        pv[3] = ((nv[1] >>> 24) & 0x1)
        pv[4] = ((nv[1] >>> 48) & 0x1)
        pv[5] = ((nv[2] >>> 8) & 0x1)
        pv[6] = ((nv[2] >>> 32) & 0x1)
        pv[7] = ((nv[2] >>> 56) & 0x1)
        pv[8] = ((nv[3] >>> 16) & 0x1)
        pv[9] = ((nv[3] >>> 40) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffffe) | (((ov[1] >>> 0) & 0x1) << 0)
        # MX5L[11:0][2]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 1) & 0x1)
        pv[3] = ((nv[1] >>> 25) & 0x1)
        pv[4] = ((nv[1] >>> 49) & 0x1)
        pv[5] = ((nv[2] >>> 9) & 0x1)
        pv[6] = ((nv[2] >>> 33) & 0x1)
        pv[7] = ((nv[2] >>> 57) & 0x1)
        pv[8] = ((nv[3] >>> 17) & 0x1)
        pv[9] = ((nv[3] >>> 41) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffffd) | (((ov[1] >>> 0) & 0x1) << 1)
        # MX5L[11:0][3]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 2) & 0x1)
        pv[3] = ((nv[1] >>> 26) & 0x1)
        pv[4] = ((nv[1] >>> 50) & 0x1)
        pv[5] = ((nv[2] >>> 10) & 0x1)
        pv[6] = ((nv[2] >>> 34) & 0x1)
        pv[7] = ((nv[2] >>> 58) & 0x1)
        pv[8] = ((nv[3] >>> 18) & 0x1)
        pv[9] = ((nv[3] >>> 42) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffffb) | (((ov[1] >>> 0) & 0x1) << 2)
        # MX5L[11:0][4]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 3) & 0x1)
        pv[3] = ((nv[1] >>> 27) & 0x1)
        pv[4] = ((nv[1] >>> 51) & 0x1)
        pv[5] = ((nv[2] >>> 11) & 0x1)
        pv[6] = ((nv[2] >>> 35) & 0x1)
        pv[7] = ((nv[2] >>> 59) & 0x1)
        pv[8] = ((nv[3] >>> 19) & 0x1)
        pv[9] = ((nv[3] >>> 43) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffff7) | (((ov[1] >>> 0) & 0x1) << 3)
        # MX5L[11:0][5]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 4) & 0x1)
        pv[3] = ((nv[1] >>> 28) & 0x1)
        pv[4] = ((nv[1] >>> 52) & 0x1)
        pv[5] = ((nv[2] >>> 12) & 0x1)
        pv[6] = ((nv[2] >>> 36) & 0x1)
        pv[7] = ((nv[2] >>> 60) & 0x1)
        pv[8] = ((nv[3] >>> 20) & 0x1)
        pv[9] = ((nv[3] >>> 44) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffffef) | (((ov[1] >>> 0) & 0x1) << 4)
        # MX5L[11:0][6]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 5) & 0x1)
        pv[3] = ((nv[1] >>> 29) & 0x1)
        pv[4] = ((nv[1] >>> 53) & 0x1)
        pv[5] = ((nv[2] >>> 13) & 0x1)
        pv[6] = ((nv[2] >>> 37) & 0x1)
        pv[7] = ((nv[2] >>> 61) & 0x1)
        pv[8] = ((nv[3] >>> 21) & 0x1)
        pv[9] = ((nv[3] >>> 45) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffffdf) | (((ov[1] >>> 0) & 0x1) << 5)
        # MX5L[11:0][7]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 6) & 0x1)
        pv[3] = ((nv[1] >>> 30) & 0x1)
        pv[4] = ((nv[1] >>> 54) & 0x1)
        pv[5] = ((nv[2] >>> 14) & 0x1)
        pv[6] = ((nv[2] >>> 38) & 0x1)
        pv[7] = ((nv[2] >>> 62) & 0x1)
        pv[8] = ((nv[3] >>> 22) & 0x1)
        pv[9] = ((nv[3] >>> 46) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffffbf) | (((ov[1] >>> 0) & 0x1) << 6)
        # MX5L[11:0][8]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 7) & 0x1)
        pv[3] = ((nv[1] >>> 31) & 0x1)
        pv[4] = ((nv[1] >>> 55) & 0x1)
        pv[5] = ((nv[2] >>> 15) & 0x1)
        pv[6] = ((nv[2] >>> 39) & 0x1)
        pv[7] = ((nv[2] >>> 63) & 0x1)
        pv[8] = ((nv[3] >>> 23) & 0x1)
        pv[9] = ((nv[3] >>> 47) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffff7f) | (((ov[1] >>> 0) & 0x1) << 7)
        # MX5L[11:0][9]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 8) & 0x1)
        pv[3] = ((nv[1] >>> 32) & 0x1)
        pv[4] = ((nv[1] >>> 56) & 0x1)
        pv[5] = ((nv[2] >>> 16) & 0x1)
        pv[6] = ((nv[2] >>> 40) & 0x1)
        pv[7] = ((nv[3] >>> 0) & 0x1)
        pv[8] = ((nv[3] >>> 24) & 0x1)
        pv[9] = ((nv[3] >>> 48) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffeff) | (((ov[1] >>> 0) & 0x1) << 8)
        # MX5L[11:0][10]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 9) & 0x1)
        pv[3] = ((nv[1] >>> 33) & 0x1)
        pv[4] = ((nv[1] >>> 57) & 0x1)
        pv[5] = ((nv[2] >>> 17) & 0x1)
        pv[6] = ((nv[2] >>> 41) & 0x1)
        pv[7] = ((nv[3] >>> 1) & 0x1)
        pv[8] = ((nv[3] >>> 25) & 0x1)
        pv[9] = ((nv[3] >>> 49) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffdff) | (((ov[1] >>> 0) & 0x1) << 9)
        # MX5L[11:0][11]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 10) & 0x1)
        pv[3] = ((nv[1] >>> 34) & 0x1)
        pv[4] = ((nv[1] >>> 58) & 0x1)
        pv[5] = ((nv[2] >>> 18) & 0x1)
        pv[6] = ((nv[2] >>> 42) & 0x1)
        pv[7] = ((nv[3] >>> 2) & 0x1)
        pv[8] = ((nv[3] >>> 26) & 0x1)
        pv[9] = ((nv[3] >>> 50) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffffbff) | (((ov[1] >>> 0) & 0x1) << 10)
        # MX5L[11:0][12]
        pv[1] = ((nv[9] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 11) & 0x1)
        pv[3] = ((nv[1] >>> 35) & 0x1)
        pv[4] = ((nv[1] >>> 59) & 0x1)
        pv[5] = ((nv[2] >>> 19) & 0x1)
        pv[6] = ((nv[2] >>> 43) & 0x1)
        pv[7] = ((nv[3] >>> 3) & 0x1)
        pv[8] = ((nv[3] >>> 27) & 0x1)
        pv[9] = ((nv[3] >>> 51) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffff7ff) | (((ov[1] >>> 0) & 0x1) << 11)
    # model MX5H[11:0] (KM_MX_8X1B, mid 8), n=12, ng=9
        # MX5H[11:0][1]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 12) & 0x1)
        pv[3] = ((nv[1] >>> 36) & 0x1)
        pv[4] = ((nv[1] >>> 60) & 0x1)
        pv[5] = ((nv[2] >>> 20) & 0x1)
        pv[6] = ((nv[2] >>> 44) & 0x1)
        pv[7] = ((nv[3] >>> 4) & 0x1)
        pv[8] = ((nv[3] >>> 28) & 0x1)
        pv[9] = ((nv[3] >>> 52) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffefff) | (((ov[1] >>> 0) & 0x1) << 12)
        # MX5H[11:0][2]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 13) & 0x1)
        pv[3] = ((nv[1] >>> 37) & 0x1)
        pv[4] = ((nv[1] >>> 61) & 0x1)
        pv[5] = ((nv[2] >>> 21) & 0x1)
        pv[6] = ((nv[2] >>> 45) & 0x1)
        pv[7] = ((nv[3] >>> 5) & 0x1)
        pv[8] = ((nv[3] >>> 29) & 0x1)
        pv[9] = ((nv[3] >>> 53) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffdfff) | (((ov[1] >>> 0) & 0x1) << 13)
        # MX5H[11:0][3]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 14) & 0x1)
        pv[3] = ((nv[1] >>> 38) & 0x1)
        pv[4] = ((nv[1] >>> 62) & 0x1)
        pv[5] = ((nv[2] >>> 22) & 0x1)
        pv[6] = ((nv[2] >>> 46) & 0x1)
        pv[7] = ((nv[3] >>> 6) & 0x1)
        pv[8] = ((nv[3] >>> 30) & 0x1)
        pv[9] = ((nv[3] >>> 54) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffffbfff) | (((ov[1] >>> 0) & 0x1) << 14)
        # MX5H[11:0][4]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 15) & 0x1)
        pv[3] = ((nv[1] >>> 39) & 0x1)
        pv[4] = ((nv[1] >>> 63) & 0x1)
        pv[5] = ((nv[2] >>> 23) & 0x1)
        pv[6] = ((nv[2] >>> 47) & 0x1)
        pv[7] = ((nv[3] >>> 7) & 0x1)
        pv[8] = ((nv[3] >>> 31) & 0x1)
        pv[9] = ((nv[3] >>> 55) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffff7fff) | (((ov[1] >>> 0) & 0x1) << 15)
        # MX5H[11:0][5]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 16) & 0x1)
        pv[3] = ((nv[1] >>> 40) & 0x1)
        pv[4] = ((nv[2] >>> 0) & 0x1)
        pv[5] = ((nv[2] >>> 24) & 0x1)
        pv[6] = ((nv[2] >>> 48) & 0x1)
        pv[7] = ((nv[3] >>> 8) & 0x1)
        pv[8] = ((nv[3] >>> 32) & 0x1)
        pv[9] = ((nv[3] >>> 56) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffeffff) | (((ov[1] >>> 0) & 0x1) << 16)
        # MX5H[11:0][6]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 17) & 0x1)
        pv[3] = ((nv[1] >>> 41) & 0x1)
        pv[4] = ((nv[2] >>> 1) & 0x1)
        pv[5] = ((nv[2] >>> 25) & 0x1)
        pv[6] = ((nv[2] >>> 49) & 0x1)
        pv[7] = ((nv[3] >>> 9) & 0x1)
        pv[8] = ((nv[3] >>> 33) & 0x1)
        pv[9] = ((nv[3] >>> 57) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffdffff) | (((ov[1] >>> 0) & 0x1) << 17)
        # MX5H[11:0][7]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 18) & 0x1)
        pv[3] = ((nv[1] >>> 42) & 0x1)
        pv[4] = ((nv[2] >>> 2) & 0x1)
        pv[5] = ((nv[2] >>> 26) & 0x1)
        pv[6] = ((nv[2] >>> 50) & 0x1)
        pv[7] = ((nv[3] >>> 10) & 0x1)
        pv[8] = ((nv[3] >>> 34) & 0x1)
        pv[9] = ((nv[3] >>> 58) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffffbffff) | (((ov[1] >>> 0) & 0x1) << 18)
        # MX5H[11:0][8]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 19) & 0x1)
        pv[3] = ((nv[1] >>> 43) & 0x1)
        pv[4] = ((nv[2] >>> 3) & 0x1)
        pv[5] = ((nv[2] >>> 27) & 0x1)
        pv[6] = ((nv[2] >>> 51) & 0x1)
        pv[7] = ((nv[3] >>> 11) & 0x1)
        pv[8] = ((nv[3] >>> 35) & 0x1)
        pv[9] = ((nv[3] >>> 59) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xfffffffffff7ffff) | (((ov[1] >>> 0) & 0x1) << 19)
        # MX5H[11:0][9]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 20) & 0x1)
        pv[3] = ((nv[1] >>> 44) & 0x1)
        pv[4] = ((nv[2] >>> 4) & 0x1)
        pv[5] = ((nv[2] >>> 28) & 0x1)
        pv[6] = ((nv[2] >>> 52) & 0x1)
        pv[7] = ((nv[3] >>> 12) & 0x1)
        pv[8] = ((nv[3] >>> 36) & 0x1)
        pv[9] = ((nv[3] >>> 60) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffefffff) | (((ov[1] >>> 0) & 0x1) << 20)
        # MX5H[11:0][10]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 21) & 0x1)
        pv[3] = ((nv[1] >>> 45) & 0x1)
        pv[4] = ((nv[2] >>> 5) & 0x1)
        pv[5] = ((nv[2] >>> 29) & 0x1)
        pv[6] = ((nv[2] >>> 53) & 0x1)
        pv[7] = ((nv[3] >>> 13) & 0x1)
        pv[8] = ((nv[3] >>> 37) & 0x1)
        pv[9] = ((nv[3] >>> 61) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffdfffff) | (((ov[1] >>> 0) & 0x1) << 21)
        # MX5H[11:0][11]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 22) & 0x1)
        pv[3] = ((nv[1] >>> 46) & 0x1)
        pv[4] = ((nv[2] >>> 6) & 0x1)
        pv[5] = ((nv[2] >>> 30) & 0x1)
        pv[6] = ((nv[2] >>> 54) & 0x1)
        pv[7] = ((nv[3] >>> 14) & 0x1)
        pv[8] = ((nv[3] >>> 38) & 0x1)
        pv[9] = ((nv[3] >>> 62) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffffbfffff) | (((ov[1] >>> 0) & 0x1) << 22)
        # MX5H[11:0][12]
        pv[1] = ((nv[10] >>> 20) & 0x7)
        pv[2] = ((nv[1] >>> 23) & 0x1)
        pv[3] = ((nv[1] >>> 47) & 0x1)
        pv[4] = ((nv[2] >>> 7) & 0x1)
        pv[5] = ((nv[2] >>> 31) & 0x1)
        pv[6] = ((nv[2] >>> 55) & 0x1)
        pv[7] = ((nv[3] >>> 15) & 0x1)
        pv[8] = ((nv[3] >>> 39) & 0x1)
        pv[9] = ((nv[3] >>> 63) & 0x1)
        _r1 = pv[1]
        ov[1] = (((_r1) == 0 ? pv[2] : (((_r1) == 1 ? pv[3] : (((_r1) == 2 ? pv[4] : (((_r1) == 3 ? pv[5] : (((_r1) == 4 ? pv[6] : (((_r1) == 5 ? pv[7] : (((_r1) == 6 ? pv[8] : (((_r1) == 7 ? pv[9] : zero(UInt64)))))))))))))))))
        nv[16] = (nv[16] & 0xffffffffff7fffff) | (((ov[1] >>> 0) & 0x1) << 23)
end
_gen_reg!(FPK("f7ab73672518e344"), km_coeff_mux4_yml)
function km_coeff_mux4_yml_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    loaded = cx.loaded
    fill!(loaded, false)
    for _ in 1:8
        km_coeff_mux4_yml(cx, cur, off, nxt, depth)
        changed = false
        changed || break
    end
    return nothing
end
function km_coeff_mux4_yml_final(cx::Ctx, off::Int, nxt::Vector{UInt64})
    nv = cx.netval
    pv = cx.pv
    fpres = cx.fpres
    forced = cx.forced
    cprevf = cx.cprevf
    dprevf = cx.dprevf
    return nothing
end
_gen_reg_settle!(FPK("f7ab73672518e344"), km_coeff_mux4_yml_settle, km_coeff_mux4_yml_final)
