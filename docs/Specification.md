### Module Overview: NV_NVDLA_partition_c

**Partition c** serves as a top-level structural wrapper for the Convolution DAM (CDAM), Convolution Buffer (CBUF), and Convolution Sequence Controller (CSC). unit within the NVDLA (NVIDIA Deep Learning Accelerator) architecture. Its primary purpose is to encapsulate the CDAM, CBUF, and CSC logic while managing system-level integration tasks, such as reset synchronization, clock gating overrides, data valid, and handshake, before passing signals to the Convolutional MAC (CMAC) unit.

In the context of the NVDLA pipeline, this partition sits between the MCIF/SRAMIF (Partition B) and Convolution MAC arrays.

---

### 1. Architecture & Functionality

The module is composed of eight main functional blocks:

1. Reset Synchronization (`_NVDLA_reset):
 -Combines the architectural reset (dla_reset_rstn) and the direct hard reset (direct_reset_).
-Synchronizes these resets to the local nvdla_core_clk to generate a safe, glitch-free nvdla_core_rstn for the internal logic.


2. Clock Gating Synchronization (NV_NVDLA_sync3d, NV_NVDLA_sync3d_s):
-Synchronizes clock override signals (nvdla_clk_ovr_on, global_clk_ovr_on) across clock domains (or simply aligns them to the core clock tree) to ensure stable clock gating control.


3. Convolution DMA  Core (NV_NVDLA_cdma)
-This is the main payload of the partition. It fetches data from SRAM/DRAM for the convolution operation and stores it in a buffer (Convolution Buffer or CBUF) in the order required by the convolution engine. Supported input formats are: Pixel data, Feature data, Uncompressed/compressed weight, WMB, WGS
-Two read channels connect from CDMA to the AXI interface. These are the weight read channel and the data read channel. To fetch the input formats listed above, the channels are configured for those formats.
-Convolution DMA sends memory read requests only. All memory read requests sent by Convolution DMA are 64-byte aligned.
-CDMA consists of three sub-modules to fetch pixel data or feature data for convolution: CDMA_DC, CDMA_WG, and CDMA_IMG. The procedures of these submodules are similar, but differ in how they order the data into the CBUF RAM. At any time, only one of the submodules is activated to fetch pixel/feature data.
-CDMA maintains and communicates status of both the weight buffer and input data buffer in CBUF. 

4. Convolution Buffer  core (NV_NVDLA_cbuf)
  -It contains a total of 512KB of SRAM. The SRAMs cache input pixel data, input feature data, weight data and WMB data from CDMA module, and are read by      the convolution sequence generator module. CBUF has two write ports and three read ports.
   -It takes data from CDMA for Convolution Sequence Controller.

5. Convolution Sequence Controller core (NV_NVDLA_csc)
  -The Convolution Sequence Controller (CSC) is responsible for loading input feature data, pixel data, and weight data from CBUF and sending it to the Convolution MAC unit. It’s the key module computing and controlling the convolution sequence.
  -The Convolution Sequence Controller (CSC) includes three sub modules: CSC_SG, CSC_WL and CSC_DL.
  -CSC_SG is the convolution sequence generator. This module generates the sequence to control convolution operation.
  -CSC_DL is the convolution data loader. This module contains the logic to execute the feature/pixel loading sequence. It receives packages from sequence generator, loads feature/pixel data from CBUF and sends them to the Convolution MAC. It also maintains the data buffer status and communicates with CDMA to keep the status up to date. For winograd mode, it also performs PRA (pre-addition) to transform the input feature data.
   -CSC_WL is short of convolution weight loader. This module contains the logic to execute the weight loading sequence. It receives packages from the sequence generator, loads weights from CBUF, and does necessary decompression and sends them to convolution MAC. It maintains the weight buffer status and communicates with CDMA_WT to keep the status up to date.

6. Retiming path csc->cmac_b                   
- it maintain timing between  CSC to CMAC unit.


7.  Retiming path csb->cmac_b 
- it maintain timing between  CSB to CMAC unit.

8.Retiming path csb<->cacc 
- it maintain timing between  CSB to CACC unit.

---

### 2. Interface Specification

The interface is divided into System, Configuration, Data Path (MMCIF/SRAMIF Input), Data Path (CSC Output), and Flow Control.

#### 2.1 System Interfaces

| Port Name          | Direction | Width | Description |
| ---                | ---       | --- | --- |
| `nvdla_core_clk`   | Input     | 1 | Main core clock for the accelerator. |
| `dla_reset_rstn`   | Input     | 1 | Architectural active-low reset. |
| `direct_reset_`    | Input     | 1 | Direct hardware active-low reset. |
| `test_mode`        | Input     | 1 | DFT/Test mode enable. |
| `pwrbus_ram_pd`    | Input     | 32 | Power down control for internal RAMs. |
| `nvdla_clk_ovr_on` | Input     | 1 | Local clock gating override. |
| `global_clk_ovr_on` | Input    | 1 | Global clock gating override. |
| `tmc2slcg_disable_...| Input   | 1 | Disable clock gating from TMC (Test Mode Controller). |

#### 2.2 Configuration Interface (CSB)

This interface allows the CPU/Microcontroller to program the CDMA, CBUF, and CSC registers.
| Port Name                | Direction | Width | Description |
| :---                     | :---      | :--- | :--- |
| `csb2cdma_req_dst_pvld`  | Input     | 1 | Request valid signal. |
| `csb2cdma_req_dst_pd`    | Input     | 63 | Request payload (Addr + Data + Op). |
| `csb2cdma_req_dst_prdy`  | Output    | 1 | Request ready (handshake). |
| `cdma2csb_resp_src_valid`| Output    | 1 | Response valid signal. |
| `cdma2csb_resp_src_pd`   | Output    | 34 | Response payload (Read Data + Status). |
| `csb2csc_req_dst_pvld`  | Input     | 1 | Request valid signal. |
| `csb2csc_req_dst_pd`    | Input     | 63 | Request payload (Addr + Data + Op). |
| `csb2csc_req_dst_prdy`  | Output    | 1 | Request ready (handshake). |
| `csc2csb_resp_src_valid`| Output    | 1 | Response valid signal. |
| `csc2csb_resp_src_pd`   | Output    | 34 | Response payload (Read Data + Status). |
| `csb2cbuf_req_dst_pvld`  | Input     | 1 | Request valid signal. |
| `csb2cbuf_req_dst_pd`    | Input     | 63 | Request payload (Addr + Data + Op). |
| `csb2cbuf_req_dst_prdy`  | Output    | 1 | Request ready (handshake). |
| `cbuf2csb_resp_src_valid`| Output    | 1 | Response valid signal. |
| `cbuf2csb_resp_src_pd`   | Output    | 34 | Response payload (Read Data + Status). |




#### **2.3 SRAMIF/MICIF Input Interface (from Partition B)

Receives pixel, weight, and feature vector values from SRAMIF/MICF.


#### 2.4 CSC Output Interface (to CMAC)

Sends the final accumulated values to the Single Data Processor.
| Port Name | Direction | Width | Description |
| :--- | :--- | :--- | :--- |
| `sc2mac_wt_dst_pvld` | Output | 1 | Data valid output. |
| `sc2mac_dat_dst_pvld` | Output | 1 | Data valid output. |
| ` sc2mac_wt_src_pvld` | Input | 1 | Backpressure signal from CMAC. |
| ` sc2mac_dat_src_pvld` | Input | 1 | Backpressure signal from CMAC. |
| `sc2mac_wt_dst_mask` | Output | 128 | Wide output bus carrying weight value. |
| `sc2mac_dat_dst_mask` | Output | 128 | Wide output bus carrying feature/pixel vector. |




#### 2.5 Flow Control & Interrupts

| Port Name            | Direction   | Width | Description |
| ---                  | ---         | ---   | --- |
| `cacc2glb_done_intr...` | Output  | 2 | Interrupt trigger to Global Unit (Block done). |
| `cdma_dat2glb_done_intr_pd ` | Output  | 2 | Interrupt trigger to Global Unit (Block done). |
| `cdma_wt2glb_done_intr_pd; ` | Output  | 2 | Interrupt trigger to Global Unit (Block done). |



---

### 3. Submodule Hierarchy

The module `NV_NVDLA_partition_c` instantiates the following modules:

1. `u_partition_c_reset` (Type: `NV_NVDLA_reset`)**
   Input:`dla_reset_rstn`, `direct_reset_`, `test_mode`, `nvdla_core_clk`
   Output:`nvdla_core_rstn` (Synced Reset)
   Description:Ensures the entire Partition C comes out of reset synchronously with the clock.

2. `u_csc_dla_clk_ovr_on_sync` (Type: `NV_NVDLA_sync3d`)
   Input:`nvdla_clk_ovr_on`
   Output:`csc_dla_clk_ovr_on_sync`
   Description:Syncs the unit-level clock override signal.

3. `u_cdma_dla_clk_ovr_on_sync ` (Type: `NV_NVDLA_sync3d`)
   Input:`nvdla_clk_ovr_on`
   Output:`cdma_dla_clk_ovr_on_sync`
   Description: Syncs the unit-level clock override signal.

4. `u_global_csc_clk_ovr_on_sync ` (Type: `NV_NVDLA_sync3d_s`)
    Input:`global_clk_ovr_on`
    Output:`csc_global_clk_ovr_on_sync`
    Description:Syncs the global clock override signal.

5. `u_global_cdma_clk_ovr_on_sync` (Type: `NV_NVDLA_sync3d_s`)
    Input:`global_clk_ovr_on`
    Output:`cdma_global_clk_ovr_on_sync`
    Description:** Syncs the global clock override signal.

6. `u_NV_NVDLA_cdma` (Type: `NV_NVDLA_cdma`)
Description: The core logic block. It connects all the synchronized control signals and the raw data buses (MICIF/SRAMIF input, CBUF output, CSB).

7. `u_NV_NVDLA_cbuf` (Type: `NV_NVDLA_cbuf`)
Description: The core logic block. It connects all the synchronized control signals and the raw data buses (CDMA input, CSC output, CSB).


9. `u_NV_NVDLA_csc` (Type: `NV_NVDLA_csc`)
Description: The core logic block. It connects all the synchronized control signals and the raw data buses (CBUF input, CMAC output, CSB).

10.u_NV_NVDLA_RT_csc2cmac_b (NV_NVDLA_RT_csc2cmac_b)
Description: Retiming path between csc unit to CMAC unit

11. u_NV_NVDLA_RT_csb2cmac  (NV_NVDLA_RT_csb2cmac)
Description: Retiming path between csb unit to CMAC unit

12. u_NV_NVDLA_RT_csb2cmac  (NV_NVDLA_RT_csb2cmac)
Description: Retiming path between csb unit to CMAC unit


---

### **4. Implementation Notes**

* **Wide Data Buses:** The MAC interface inputs are massive (approx. bits total bandwidth per cycle). This implies this module is physically located very close to the MICIF/SRAMIF (Partition B) to minimize routing congestion.
* **Clock Gating:** The module supports aggressive clock gating (SLCG) controlled by the `clk_ovr` signals and the `tmc2slcg` disable signal. This is critical for power efficiency in deep learning accelerators.
* **Reset Strategy:** The design uses an asynchronous assert, synchronous de-assert strategy managed by `NV_NVDLA_reset`