# Advanced Analog Integrated Circuit Design — design projects

Two transistor-level design projects from a graduate course on advanced analog IC design,
done as self-study. Each folder holds the netlist, the test benches, the scripts that produce
every reported number, the result files and an IEEE-style two-column report.

| Folder | Project | Main simulated results (TT, 27 °C, 0.8 V) |
|---|---|---|
| `midterm_sc_filter/` | 2nd-order fully differential switched-capacitor low-pass filter, fs = 20.48 MHz | gain +0.02 dB at 20 kHz, −0.21 dB at 100 kHz, −49.7 dB at 2580 kHz; 8.4 µA |
| `final_adc/` | 8-bit 102.4-MS/s asynchronous SAR ADC | SNDR 50.1 dB at 6.8 MHz, 49.7 dB at 47.6 MHz; 19 µW; DNL within ±0.13 LSB and INL within ±0.12 LSB at five process corners (ideal capacitors, no mismatch) |

## How to read the results

* The assignment names a teaching FinFET kit and HSPICE. Neither was available, so both
  designs use the core devices of a 12-nm FinFET kit (0.8-V supply) and Spectre.
  Device and model names in this repository are neutral aliases (`nmos_lvt`, `pmos_svt`, ...);
  the model files are not included. To rerun, write `mos_<corner>.scs` files that include your
  own model deck and map these aliases to it, and set the placeholders `%MODEL_DIR%`,
  `%REMOTE_ROOT%`, `%SSH_KEY%` and `<VM_IP>` in `common/`.
* Capacitors and resistors are ideal elements.
* No device noise, no mismatch or Monte Carlo analysis, no layout and no post-layout
  simulation. The ADC figure of merit and its INL/DNL therefore describe only the systematic
  behaviour of the circuit and are optimistic.
* Each report ends with a list of what was not done.

## Layout of each project folder

* `netlist/` — deliverable SPICE-syntax netlist (pin order as required by the assignment) and Spectre test benches
* `scripts/` — run scripts, measurement scripts, `make_tables.py` (writes every number used in the report), plotting scripts
* `results/` — JSON / text results of the runs, `summary.json`
* `figures/` — block diagrams, schematics, plots
* `report/` — LaTeX source and PDF
* `scripts/check_spec.py` — compares all result files with the assignment limits and prints PASS or FAIL

## Workflow

[WORKFLOW.md](WORKFLOW.md) describes the whole loop: how inputs are sent to the simulation machine, how runs are
started and limited, how waveforms are reduced to numbers, how the specification check is made, and how this
repository is produced from the working folder (`tools/publish/`).
