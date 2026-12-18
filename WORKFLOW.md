# Simulation workflow

How a design change goes from an edited netlist to a pass/fail verdict and a report, and how
this repository is produced. Everything is driven from the command line; no simulator GUI is
opened. The editing machine (Windows, Git Bash) only holds text; the simulator runs on a Linux
machine reached over a key-based remote shell.

```
edit netlist / test bench  ->  vm.sh push  ->  run_*.sh on the simulation machine
        ^                                           |  sp (slot limit, timeout, disk check) -> Spectre
        |                                           |  *_meas.py reads the waveform file -> results/*.json
        |                                           v  waveform data deleted once the JSON exists
 make_tables.py + plots + LaTeX  <-  vm.sh pull  <-  results/*.json, *.txt
        |
 check_spec.py  ->  PASS / FAIL per run and overall
```

## 1. Files involved

| File | Role |
|---|---|
| `common/vm.sh` | `run`, `push`, `pull` against the simulation machine; strips CR line ends on upload |
| `common/sp` | starts one Spectre job: waits for one of `NSLOT` slots (file locks), hard timeout, refuses to start when the disk is nearly full, prints the last log lines and the error count |
| `common/gov.sh` | optional governor for a shared machine: while ramp jobs are running it pauses one of this project's solver processes (`SIGSTOP`) when more than 18 solvers are active in total, and resumes them (`SIGCONT`) when there is room; it only touches processes whose working folder is this project's |
| `common/psf_ascii.py` | reader for Spectre's PSF-ASCII waveform files (`parse_file(path).values[name]`) |
| `common/char_*.scs` | device characterisation decks used to size the transistors |
| `*/netlist/*.spi` | the deliverable circuit (SPICE syntax) |
| `*/netlist/tb_*.scs` | Spectre test benches; every swept quantity is a `parameters` entry with a default |
| `*/scripts/run_*.sh` | one run = copy the test bench with the parameters replaced, simulate, measure, delete the waveform data |
| `*/scripts/*meas.py`, `dbg.py` | turn a waveform file into numbers (JSON plus a readable text file) |
| `*/scripts/check_spec.py` | compares all result files with the assignment limits |
| `*/scripts/make_tables.py`, `plot_*.py` | build every number, table and plot used in the report from `results/` |

## 2. One-time setup

1. In `common/vm.sh` and `common/sp`, replace `%SSH_KEY%`, `<VM_IP>`, the user name and
   `%REMOTE_ROOT%` with your own. Log-in is by key only; the scripts never ask for a password.
2. On the simulation machine create `%REMOTE_ROOT%/common/mos_tt.scs`, `mos_ss.scs`, `mos_ff.scs`,
   `mos_sf.scs`, `mos_fs.scs`. Each one includes your own model deck at that corner and defines
   subcircuits named with the aliases used here (`nmos_lvt`, `pmos_svt`, ...) that wrap the
   real devices. These wrapper files and the model deck are not part of the repository.
3. The remote folders are flat: netlists, test benches and scripts of one project sit together
   (`mid/` for the filter, `adc/` for the converter), next to `common/`.

## 3. Sending the inputs

```bash
cd midterm_sc_filter/netlist && ../../common/vm.sh push mid filter.spi tb_tran.scs
cd ../scripts               && ../../common/vm.sh push mid run_case.sh meas.py dbg.py
cd ../../common             && ./vm.sh push common sp psf_ascii.py
```

`push` packs the named files with `tar`, unpacks them in `%REMOTE_ROOT%/<folder>/` and removes
CR characters from text files, so files edited on Windows run unchanged.

## 4. Running

A run script takes the operating point on its command line, writes a copy of the test bench with
those values substituted (`sed`), and calls `sp`:

```bash
# filter: corner, supply, input frequency, stop time, samples used by the fit, [temperature]
common/vm.sh run 'cd mid && nohup ./run_case.sh tt 0.8 100k 60u 512 >/dev/null 2>&1 &'
# converter, sine test: corner, supply, input bin of the 256-point record, [temperature]
common/vm.sh run 'cd adc && nohup ./run_sine.sh ss 0.72 119 >/dev/null 2>&1 &'
# converter, ramp test: corner, supply, number of parallel segments
common/vm.sh run 'cd adc && nohup ./run_ramp.sh tt 0.8 8 >/dev/null 2>&1 &'
# converter, internal timing: corner, supply (short run of tb_dbg.scs, analysed by dbg.py)
common/vm.sh run 'cd adc && nohup ./run_dbg.sh ss 0.72 >/dev/null 2>&1 &'
```

* `nohup ... &` detaches the job, so the remote shell returns at once and many operating points
  can be queued; `sp` keeps at most `NSLOT` of them running and the rest wait for a slot.
  Set `NSLOT` to the number of cores you may use on a shared machine.
* Progress: `common/vm.sh run 'cd mid && tail -n 3 *.log'`; a finished run leaves
  `results/<name>.json`, `<name>.txt` (measurement) and `<name>.sp.txt` (simulator status).
* A run that fails leaves no JSON and keeps its waveform data and log for inspection. Always
  read `<name>.sp.txt` and the error count before trusting a number.
* The solver option is passed through `SPX` (`+aps` for the filter, `+preset=mx` for the
  converter; the two gave the same SNDR within 0.02 dB on the 6.8-MHz case).

## 5. Reading the outputs

The measurement scripts run on the simulation machine, right after the simulation, so the
large waveform files never leave it:

* `midterm_sc_filter/scripts/meas.py` fits a sine at the input frequency to the sampled output
  over the last N clock periods, and reports gain, phase, the same two numbers for the ideal
  z-domain transfer function, their difference, the fit residue, the output extremes, the
  common-mode levels and the average supply current.
* `final_adc/scripts/sine_meas.py` latches the output code once per conversion, takes a
  256-point FFT of a coherent record and reports SNDR, ENOB, SFDR, the code range and the supply
  and reference currents.
* `final_adc/scripts/ramp_meas.py` joins the ramp segments, finds every code transition and
  reports DNL, INL (end-point fit), missing codes and monotonicity.
* `dbg.py` prints internal timing (clock phases, conversion time, boosted gate voltage).

Once the JSON file exists the waveform directory is deleted by the run script. Results come
back with `common/vm.sh pull mid/results '*.json' '*.txt'`.

## 6. Deciding whether the design meets the specification

```bash
cd midterm_sc_filter/scripts && python check_spec.py
cd final_adc/scripts         && python check_spec.py
```

Each prints one line per run with the measured value, the limit and PASS or FAIL, then
`OVERALL PASS` or `OVERALL FAIL`; the exit status is 0 only when every check passed and the
required typical-corner runs are present.

| Project | Checked | Limit |
|---|---|---|
| filter | gain at 20 kHz and 100 kHz | 0 dB ± 1 dB |
| filter | gain at 2580 kHz | ≤ −46 dB |
| filter | differential output at 20 kHz | reaches ±0.5 V, fit residue < 1 % |
| converter | SNDR at 6.8 MHz / 47.6 MHz | ≥ 45 dB / ≥ 42 dB |
| converter | DNL / INL | within ±0.5 LSB / ±1 LSB, no missing code, monotonic |
| converter | conversion time | shorter than the 9766-ps clock period |

The `vs ideal` column (simulated gain minus the ideal z-domain gain at that frequency) is the
tuning signal for the filter: it isolates what the transistors add to the capacitor-ratio
response. Power is reported, not judged.

After the checks pass, `make_tables.py` and the plotting scripts regenerate `report/numbers.tex`,
the tables and the figures, and the report is rebuilt with `pdflatex`. No simulated number in the
report is typed by hand.

## 7. Producing this repository

The working folder uses the real device, model and machine names. The published copy is built
by two scripts in `tools/publish/`, driven by a private rules file kept outside the repository:

```bash
python -I tools/publish/sanitize.py <rules.json> <working folder> <out>   # rewrite names, copy
python -I tools/publish/scan.py     <rules.json> <out>                    # must print TOTAL 0
# commit in <out> with a neutral identity, run scan.py again (it also reads the git history), push
```

`rules.example.json` shows the format with made-up names. The scan covers file names, text,
the text and properties of PDF files, and commit messages and identities; any hit blocks the push.

## 8. Known gaps

* The model wrapper files are not included (section 2).
