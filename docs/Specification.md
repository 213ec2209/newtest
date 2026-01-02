#NV_NVDLA_RT_cacc2glb Specification

## Module Location

**File Path:** `sources/vmod/nvdla/retiming/NV_NVDLA_RT_cacc2glb.v


## Overview

This module implements a 2-stage pipeline register to retime the CACC done interrupt signal before it reaches the Global (GLB) block. The primary purpose of this module is to break long wire paths and ensure timing closure for interrupt signals operating at high NVDLA core frequencies (400-500MHz).

The module performs pure retiming only. There is no functional modification of the interrupt payload.

## Module Interface

```verilog
module NV_NVDLA_RT_cacc2glb (
   input        nvdla_core_clk,
   input        nvdla_core_rstn,
   input  [1:0] cacc2glb_done_intr_src_pd,
   output [1:0] cacc2glb_done_intr_dst_pd
);```

## Signal Descriptions

### Clock and Reset
- **nvdla_core_clk**: System clock (positive edge triggered)
- **nvdla_core_rstn**: Active-low asynchronous reset:Clears all pipeline registers.

### Naming Convention
- **_src**: Source signal entering this module
- **_dst**: Destination signal exiting this module
- **_pd**: Payload data (the actual data bits)
- **_d0 / _d1 / _d2** : Pipeline stage indices

###CACC → GLB Interrupt Path (2-bit)
***Purpose***: Carries the CACC completion interrupt to the GLB block with added retiming.

- **cacc2glb_done_intr_src_pd[1:0]**:Source interrupt payload from CACC
- **cacc2glb_done_intr_dst_pd[1:0]**:Retimed interrupt payload delivered to GLB


## Functional Requirements

### 1. Pipeline Structure

The interrupt path must implement a 2-stage pipeline:

```
Input → Stage 0 (wire) → Stage 1 (FF) → Stage 2 (FF) → Output
           d0                d1            d2
```

**Latency**: 2 clock cycles from input to output

### 2. Valid Signal Behavior

Valid signals must:
- Be registered on positive clock edge
- Have asynchronous reset to 1'b0
- pipeline registers must reset to 2'b00
- Output must remain zero until valid data propagates
- Pass through all 2 stages with the data
- Reset sequence:
  ```verilog
  always @(posedge nvdla_core_clk or negedge nvdla_core_rstn) begin
   if (!nvdla_core_rstn)
        reg_d1 <= 2'b00;
    else
        reg_d1 <= reg_d0;
 end
  ```

### 3. Data Signal Behavior (Clock-Gating)

Data signals must:
- Data is registered on the positive edge of the clock
- No clock-gating or valid/ready handshaking is used
- Data updates every cycle
- Data is explicitly reset for deterministic interrupt behavior

**Implementation Pattern**:
```Verilog
always @(posedge nvdla_core_clk) begin
  if ((cmac2csb_resp_valid_d0) == 1'b1) begin
    cmac2csb_resp_pd_d1 <= cmac2csb_resp_pd_d0;
  end else if ((cmac2csb_resp_valid_d0) == 1'b0) begin
  end else begin
    cmac2csb_resp_pd_d1 <= 'bx; 
  end
end
```

**Why clock-gating?**
- Reduces dynamic power consumption
- Data doesn't toggle unnecessarily when invalid
- Common low-power design technique

### 4. Stage 0 (Wire Assignment)

Stage 0 is purely combinational:
```verilog
assign cacc2glb_done_intr_pd_d0 = cacc2glb_done_intr_src_pd;
```

### 5. Stage 1 and Stage 2 (Pipeline Registers)

Both stages sample data on the rising edge of nvdla_core_clk nd Both stages are cleared on reset:
```verilog
reg [1:0] cacc2glb_done_intr_pd_d1;
reg [1:0] cacc2glb_done_intr_pd_d2;
```

This is a simple pipeline with no flow control - it always accepts data.

### 6. Output Assignment

Final output is driven from the second pipeline stage::
```verilog
assign cacc2glb_done_intr_dst_pd = cacc2glb_done_intr_pd_d2;
```

## Timing Diagram

```
Clock: __|‾‾|__|‾‾|__|‾‾|__|‾‾|__|‾‾|__


Reset: _______|‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾


src_pd: XXXXXXXX| A | B |XXXXXXXXX


d0_pd: XXXXXXXX| A | B |XXXXXXXXX


d1_pd: ____________| A | B |XXXXX


d2_pd: __________________| A | B


dst_pd: __________________| A | B


        ├─ 2 cycle latency ─┤
```

**Key Observations**:
1. Data sent at cycle 1 appears at output at cycle 3
2. Total latency is 2 clock cycles
3. Data holds previous value when reset is low

## Register Requirements

You must declare the following registers:

**Wire Declarations (Stage 0)**:
```verilog
wire [1:0] cacc2glb_done_intr_pd_d0;
```

## Verification Requirements
The implementation must satisfy the following:

Latency

Exactly 2 cycles from source to destination

Stability

No combinational paths from input to output

Synthesizability

No latches

No inferred clock gating

1. **Reset Correctness**:
   - All registers reset to 2'b00


2. **Latency**:
   - Data must take exactly 2 cycles from input to output
   - No more, no less

5. **Stability**:
   - No combinational paths from input to output

6. **Synthesizability**:
   - No latches
   - No inferred clock gating

## Timing Optimization

This design slow interrupt path into two short, fast clocked paths using flip-flops.:
- Pipeline registers reduce long wire delay
- Improves timing closure at high frequencies
- Interrupt latency increase is negligible relative to compute time
- shortens wire delay per stage
- No impact on power closure

## Context
This module resides on the CACC → GLB interrupt path within NVDLA (NVIDIA Deep Learning Accelerator). Interrupt signals often traverse long physical distances across the chip; retiming ensures reliable delivery without violating setup or hold constraints.

This design follows the standard NVDLA RT (Register Transfer) retiming pattern.

Physical distance and heavy loading require pipeline stages to meet timing at 400-500MHz. Configuration latency is acceptable because:
- Config happens infrequently (once per layer)
- 2 cycles ≈ 6-15ns is negligible vs compute time (milliseconds)
- Trade: latency for frequency

## Implementation Notes

1. **Verilog vs SystemVerilog**:
   - Use .v extension (Verilog-2001)
   - Avoid SystemVerilog-only features for compatibility

2. **Coding Style**:
   - Use separate always blocks for valid and data
   - Valid: always @(posedge clk or negedge rst)
   - Data: always @(posedge clk)
   - Clear, readable code preferred over clever tricks

3. **Simulation vs Synthesis**:
   - The `'bx` assignment is for simulation only
   - Synthesizes away to don't-care
   - Helps catch uninitialized signals in testbench

4. **Comments**:
   - Include VCS coverage off/on pragmas for X-handling
   - Add Spyglass disable pragmas where needed (provided in starter code)

## Success Criteria

Your implementation passes if:
- ✅ Compiles without errors
- ✅ Reset drives output to zero
- ✅ Data appears at output after exactly 2 cycles
- ✅ No functional modification of payload
- ✅ Both pipelines work independently
- ✅ Fully synthesizable RTL

Good luck!
