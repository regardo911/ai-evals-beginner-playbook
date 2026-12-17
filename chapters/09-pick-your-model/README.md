# Chapter 9: pick your model with your own test

Three models, your own 36 cases, one table: passes, dollars per finished task, seconds per task, and an obstacle case that takes the refund tool away.

```bash
rsync -a --exclude README.md chapters/09-pick-your-model/ .
python evals/compare_models.py claude-sonnet-5-5 claude-fable-5-2 claude-haiku-5-5
```

`evals/rates.py` ships with every rate at zero, the book's rule, because a printed price is wrong the day it changes. Copy each model's input and output dollars per million tokens from its pricing page on the day you run it. Until you do, the cost column prints `0.0000`. A model missing from `RATES` stops the script with a `KeyError`, so add its line first. The table itself comes from your runs on your key; the numbers in Chapter 9 are made up for the example.

For a local column, `agent.py` now sends any model named `local/...` to Ollama. Start `ollama serve` in its own window (or open the Ollama app), run `ollama pull qwen3.5:9b`, and add `local/qwen3.5:9b` to the command.

Your decision note, filled from your own table:

```
Model decision (Day __)
Compared: __, __, __ (effort: __)
__ cases x 3 runs, set v__
Numbers: __ vs __, noise band +/-__
Decision: switch / keep / split by task
Re-run when: __
```

Done when the table is filled from your runs with your rates typed in, each model's effort is noted, and the decision cites at least 2 numbers from it.

On your own agent, change only the model ID between columns, and rewrite `obstacle()` in `compare_models.py` to take away the tool your agent leans on most.
