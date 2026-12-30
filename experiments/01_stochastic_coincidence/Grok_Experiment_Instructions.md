# Grok handoff for the 1995 stochastic-neuron experiment

## Assignment

Run the accompanying Python program on this Windows PC. Keep the program and
default parameters fixed for the first full run. This is a synthetic software
pilot. It asks whether the peaked stochastic firing rule offers an advantage
over a simple deterministic detector using the same input history.

The 1995 slides contain two distinct ideas. This pilot tests the peaked
stochastic rule from slide 2. It also checks its static XOR response as a
sanity test. The squared-input compression architecture on slide 1 and the
biological trace comparison on slide 3 require separate experiments. No FPGA
power, resource use, biological equivalence, or novelty priority can be
inferred from this pilot.

## Windows PowerShell commands

Place the Python script in a dedicated folder and open PowerShell there.
Use Python 3.10 or later. Run each command only after the preceding one succeeds.

```powershell
py --version
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install "numpy>=1.24,<3"
.\.venv\Scripts\python.exe stochastic_neuron_experiment.py --smoke --out smoke_out
.\.venv\Scripts\python.exe stochastic_neuron_experiment.py --out results_run1
```

If the Python launcher is absent but 'python --version' works, use 'python'
in place of 'py' for the first two commands. Use a fresh output folder for
each rerun. The program deliberately refuses to overwrite an output folder.
If a command fails, report the exact command and error. Do not modify the
experiment to get a favorable result.

## Experimental design

- Each trial supplies two input spike trains in 1 ms bins. Onsets differ
  by 0–2 ms for positives and 6–16 ms for asynchronous negatives. The
  negative set also includes missing-channel and background-only trials.
  The label describes the intended event before adding corruption.
- Cross 0, 1, and 3 ms spike jitter with 0 and 2% dropout and 0 and 15%
  channel gain variation. All methods receive the same trials. Use 1,200 trials
  per scenario for independent calibration and for each of 12 test seeds.
- Every method shares leaky input traces and a gate that requires evidence
  on both channels. The gate keeps silence from resembling a match.
- Compare the hard window, a difference of two monotonic sigmoid units,
  the exact expected peaked response, and the sampled peaked response.
  Expected versus sampled isolates the effect of the random draws.
  Hard window versus expected peak tests the effect of graded weighting.
- The original strict comparison assumes the random integer is uniform on
  0 through N−1. Confirm this convention against historical source code if
  it becomes available before claiming exact reproduction.
- Evaluate fixed deadlines of 8, 16, 32, and 64 ms from trial start.
  Each detector and deadline gets a threshold chosen on pooled calibration
  negatives to keep empirical calibration false positives at or below 5%.
  Keep those thresholds frozen during testing. Discrete scores can make
  the calibration conservative. Always inspect observed test FPR alongside recall.
- The summary provides paired bootstrap intervals across test seeds for
  recall and FPR differences versus the hard window. Treat these as
  exploratory, pointwise intervals. They do not adjust for multiple comparisons.

## What Grok should report back

1. Verify that the full output has 2,304 data rows in the per-seed CSV and
   192 in the summary CSV. Verify TP+FN and FP+TN equal 600 for every row.
2. Summarize recall, observed FPR, and paired differences at 16 and 32 ms
   for clean input (0 ms jitter, no dropout, no gain variation) and the
   highest stress (3 ms jitter, 2% dropout, 15% gain variation).
3. Flag any apparent recall improvement paired with a higher FPR. Identify
   any advantage of sampled over expected peak. If any promising pattern
   appears, propose a fresh held-out run and a matched-FPR comparison before
   making a claim. Retain unfavorable and null cases in the report.
4. Return the generated results_to_share.zip. Include any command errors
   or deviations in your message. The ZIP contains the frozen script,
   metrics, and run manifest.

## Interpretation

If sampled and expected peak perform similarly, the software evidence
does not identify an advantage from random spike generation. If the
deterministic expected peak improves on the hard window, investigate
graded weighting as the mechanism. If sampling appears to help, confirm
on new seeds and at comparable observed FPR. The next hardware experiment
would run the candidates on the same FPGA and measure LUTs, registers,
timing, and energy per decision at comparable accuracy.
