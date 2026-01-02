# read verilog
read_verilog -sv -I sources/vmod/include \
    sources/vmod/vlibs/AN*.v \
    sources/vmod/vlibs/CK*.v \
    sources/vmod/vlibs/HLS_*.v \
    sources/vmod/vlibs/LN*.v \
    sources/vmod/vlibs/MUX*.v \
    sources/vmod/vlibs/NV_BLKBOX_*.v \
    sources/vmod/vlibs/NV_CLK_*.v \
    sources/vmod/vlibs/NV_DW02_*.v \
    sources/vmod/vlibs/NV_DW_minmax.v \
    sources/vmod/vlibs/oneHotClk_*.v \
    sources/vmod/vlibs/OR*.v \
    sources/vmod/vlibs/PGAOPV_*.v \
    sources/vmod/vlibs/p_*.v \
    sources/vmod/vlibs/ScanShareSel_*.v \
    sources/vmod/vlibs/SDF*.v \
    sources/vmod/vlibs/sync*.v
read_verilog -sv -I sources/vmod/include sources/vmod/rams/model/*.v
read_verilog -sv -I sources/vmod/include sources/vmod/rams/synth/*.v
read_verilog -sv -I sources/vmod/include sources/vmod/nvdla/rubik/NV_NVDLA_RUBIK_rf_rcmd.v
read_verilog -sv -I sources/vmod/include sources/vmod/nvdla/rubik/NV_NVDLA_RUBIK_rf_wcmd.v
read_verilog -sv -I sources/vmod/include sources/vmod/nvdla/rubik/NV_NVDLA_RUBIK_rf_ctrl.v
read_verilog -sv -I sources/vmod/include sources/vmod/nvdla/retiming/NV_NVDLA_RT_cacc2glb.v
  
# elaborate design hierarchy
hierarchy -check -top NV_NVDLA_RT_cacc2glb

# Synthesis check
check -noinit -initdrv -assert

# the high-level stuff
proc; opt; fsm; opt; memory; opt

# mapping to internal cell library
techmap; opt

# generic synthesis
synth -top NV_NVDLA_RT_cacc2glb
clean

# write synthetized design
write_verilog -noattr sources/netlist.v