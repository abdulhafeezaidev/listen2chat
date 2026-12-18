# Listen2Chat — G3 Spike 2: Urdu Speech Synthesis Evaluation

Evaluates Urdu sentence chunking (for pause/resume responsiveness per `ADR-001`) and dry-run speech payload metrics across the 25-message synthetic Pakistani Urdu corpus (`corpus/ur_speech_corpus_25.json`).

## Usage

```bash
python experiments/g3-spike2-speech/run_spike2_eval.py --dry-run
pytest experiments/g3-spike2-speech/test_spike2_eval.py -v
```
