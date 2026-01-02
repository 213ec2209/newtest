import os
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from cocotb_tools.runner import get_runner


@cocotb.test()
async def test_NV_NVDLA_RT_cacc2glb_hidden(dut):
    """
    Verify:
    1. Active-low reset clears pipeline registers
    2. Exactly 2-cycle latency from src_pd to dst_pd
    """

    # ------------------------------------------------------------
    # 1. Clock generation (10ns period)
    # ------------------------------------------------------------
    cocotb.start_soon(Clock(dut.nvdla_core_clk, 10, unit="ns").start())

    # ------------------------------------------------------------
    # 2. Reset sequence
    # ------------------------------------------------------------
    dut._log.info("Applying reset")

    dut.nvdla_core_rstn.value = 0
    dut.cacc2glb_done_intr_src_pd.value = 0

    await Timer(50, unit="ns")

    dut.nvdla_core_rstn.value = 1

    # Allow reset to propagate
    await RisingEdge(dut.nvdla_core_clk)
    await RisingEdge(dut.nvdla_core_clk)

    assert dut.cacc2glb_done_intr_dst_pd.value.integer == 0, \
        "Output not cleared after reset"

    dut._log.info("Reset behavior verified")

    # ------------------------------------------------------------
    # 3. Drive stimulus (IMPORTANT: before clock edge)
    # ------------------------------------------------------------
    test_vector = 0b10
    dut._log.info(f"Driving input = {test_vector:02b}")

    dut.cacc2glb_done_intr_src_pd.value = test_vector
    await RisingEdge(dut.nvdla_core_clk)

    # ------------------------------------------------------------
    # 4. Check latency (exactly 2 cycles)
    # ------------------------------------------------------------

    # After 1 cycle → still zero
    await RisingEdge(dut.nvdla_core_clk)
    assert dut.cacc2glb_done_intr_dst_pd.value.integer == 0, \
        "Output asserted too early (latency < 2)"

    # After 2 cycles → must match input
    await RisingEdge(dut.nvdla_core_clk)
    assert dut.cacc2glb_done_intr_dst_pd.value.integer == test_vector, \
        "Output did not appear after 2 cycles"

    dut._log.info("2-cycle latency verified")

    # ------------------------------------------------------------
    # 5. Stability check
    # ------------------------------------------------------------
    await RisingEdge(dut.nvdla_core_clk)
    assert dut.cacc2glb_done_intr_dst_pd.value.integer == test_vector, \
        "Output not stable after assertion"

    dut._log.info("Output stability verified")
    dut._log.info("TEST PASSED ✅")

# -----------------------------------------------------------------------------
# RUNNER
# -----------------------------------------------------------------------------
def test_NV_NVDLA_RT_cacc2glb_hidden_runner():
    """Pytest wrapper."""
    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent.parent
    
   # RTL source file
    sources = [
        proj_path / "sources/vmod/nvdla/retiming/NV_NVDLA_RT_cacc2glb.v",
    ]
    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="NV_NVDLA_RT_cacc2glb",
        always=True,
    )
    
    runner.test(
        hdl_toplevel="NV_NVDLA_RT_cacc2glb",
        hdl_toplevel_lang="verilog",  
        test_module="test_NV_NVDLA_RT_cacc2glb_hidden",
        waves=True
    )

if __name__ == "__main__":
    test_NV_NVDLA_RT_cacc2glb_runner()