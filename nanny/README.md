# Baby-LLM-Nanny Integration for English Literacy

> *Automated prompt quality evaluation, error pattern detection, and iterative prompt correction for literacy tutoring. Adapted from baby-llm-nanny patterns for the english-literacy-1 project.*

## Modules

| Module | Purpose |
|--------|---------|
| `ollama_client.py` | Ollama HTTP client with retry, timeout, keep-alive support |
| `prompt_evaluator.py` | Evaluate literacy prompt responses against expected behaviors |
| `literacy_error_db.py` | Detect and auto-fix tutor-specific errors (shaming, too complex, no scaffold) |
| `prompt_reviewer.py` | Iterative review loop: generate→evaluate→correct→regenerate |
| `keep_alive.py` | Keep Ollama model warm between tutoring sessions |
| `config.py` | Unified configuration (model, host, TTS, thresholds) |
| `logger.py` | Structured logging with rotation |

## Usage

```bash
# Evaluate a single prompt against test cases
python3 nanny/prompt_evaluator.py --module 1 --model qwen2.5:3b

# Batch evaluate all 30 prompts
python3 scripts/batch_eval.py --model qwen2.5:3b --output eval_report.json

# Review and auto-correct a failing prompt
python3 nanny/prompt_reviewer.py --module 1 --model qwen2.5:3b --max-iterations 3

# Start keep-alive daemon
python3 scripts/keep_alive_daemon.py --model qwen2.5:3b --interval 120

# Check nanny health
python3 nanny/ollama_client.py --check
```
