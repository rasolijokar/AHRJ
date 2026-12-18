# Private validation protocol

These workflows are separate from the podcast benchmark. Run them only on a machine approved for the data. Do not add clinical files, participant codes, paths, recordings, transcripts, or derived participant-level outputs to the repository. Do not send patient audio to a cloud service.

## Prepare before accessing private data

Use the Python environment in the README. While connected to the internet with no private data loaded, fetch and verify public model files.

```bash
python -c "from features import modelpath; modelpath('wavlm'); modelpath('whisper')"
```

Keep the same STUTTER_WORK and MODEL_PATH for the local scripts. Then run offline. Set HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1. Both labels and model inputs must cover the same speaker, time range and speech sample. Document how the raters count blocks, repetitions, revisions, overlapping events, syllables and denominator exclusions. Each affected syllable is counted once. Interjections do not automatically count as stuttered syllables. Select one prespecified observation per participant. Repeated observations require a multilevel analysis. Set a clinical tolerance, required precision and sample size before reviewing agreement.

## A. A separate sample-level %SS estimate is available

Copy clinical_template.csv outside the project directory. Add one row per held-out speaker. speaker_code and sample_code are anonymous study IDs. Set held_out_and_matched to yes only after verifying sample alignment, use permission, and separation from model fitting and calibration. model_pct_ss must be a genuine independent estimate of percent syllables stuttered in units 0–100. Never enter a window score, a number of flagged windows, or a human score in this field. Columns stuttered_1, total_1, stuttered_2 and total_2 hold the two clinicians' integer syllable counts.

```bash
python clinical.py /secure/paired_filled.csv /secure/paired_results
```

The primary clinician is fixed before scoring. The script compares model against clinician 1, clinician 2 against clinician 1 and model against clinician 2. Results include ICC(A,1), signed bias, mean absolute error, limits of agreement and 10,000 participant bootstrap draws. JSON arrays contain estimate, 2.5th percentile, 97.5th percentile, and finite resample count. Check sample size, range restriction, floor effects and heteroscedasticity. The three-participant minimum only prevents trivial calculations. It is not a power recommendation.

## B. Clinician counts and licensed speech, without a %SS model

Use private_samples.csv outside the project. Require a prespecified split of different speakers into calibration and external. Supply paths relative to the CSV to isolated target-speaker recordings, multiples of three seconds covering exactly the rated interval. Never shorten an interval just to make it fit. Any required boundary change must be reviewed and both raters must score the exact target interval. Do not remove silent blocks. If the script stops on silence, review the recording and protocol.

```bash
python private_calibration.py /secure/private_samples_filled.csv /secure/new_private_results
```

An exploratory fixed-penalty ridge regression maps means of the five event scores and one event-window risk to the primary rater's %SS on calibration speakers. Outputs are clipped to 0–100. No direct syllable counter is implemented. The untouched external speakers supply the paired comparisons above. This is a separately trained estimator that must be validated locally. A fitted slope or correlation alone is insufficient. If there is no disjoint calibration sample, do not use the evaluation ratings to build this mapping.

## C. FluencyBank only after documented authorization

Check [access levels](https://talkbank.org/fluency/access.html) and [ground rules](https://talkbank.org/0share/rules.html). Respect corpus-specific restrictions. No FluencyBank media or transcripts are part of this release. The helper copies raw CHAT main tiers and bullets for human checking. Manually align target utterances and expand CHAT notation, retracing, partial words and filler tokens consistently. Keep a separate tier for unspoken events.

```bash
python chat_review.py /secure/input.cha PAR /secure/tiers.csv
python private_asr.py /secure/private_asr_filled.csv /secure/new_private_asr
```

Change PAR to the relevant speaker tier. Fill private_asr_template.csv with reviewed literal English speech, timing in milliseconds, a local audio path, 0/1 flags for intended word repetitions and um/uh, and yes after checking boundaries and permission. Use short utterances, ideally three seconds to compare to the public experiment. The private study resamples speakers. Preserve the full local output for error review. Never pool private rows with the public audit.
