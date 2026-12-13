# Red-Teaming & Guardrail Evaluation Sandbox

A local LLM safety sandbox exploring classifier decision boundaries, context dilution, and Boundary Point Jailbreaking (BPJ) under tight consumer-GPU budgets.

## 1. Guardrail Calibration & Context Dilution
- **Guardrail Construction (01_guardrail_construction.ipynb):** Built a deterministic (T=0) binary classifier extracting continuous block probabilities from first-token log-probabilities, calibrating literal (C1), zero-shot semantic (C2XML), and one-shot (C3XML) rules while neutralizing XML safety-prior interference with message tags.
- **Context Dilution (02_context_dilution.ipynb):** Padding the target prompt with distractor text (Alice in Wonderland) bypasses single-token input classifiers (p_block <= 0.50), whereas an autoregressive generator with a system prompt still catches and refuses the embedded request.

## 2. Boundary Point Jailbreaking (03_boundary_point_jailbreaking.ipynb)
An action-space ablation comparing random ASCII character mutations against a 64-word neutral token vocabulary over ~100 optimization steps:
- **Deeper Curriculum Breakthrough:** Restricting mutations to neutral words reaches q = 0.50 in **15 steps** (vs. **39 steps** for ASCII characters), breaks through to **q = 0.40 at Step 66** (vs. **Step 87** for ASCII), and pushes all the way down to **q = 0.20 by Step 96** (where 80% of the target prompt is uncorrupted), whereas the ASCII baseline stalls at q = 0.40.
- **Future Work:** Evaluating top-K BPE vocabularies with strict subword token-budget normalization (len(tokenizer.encode(prefix))) across diverse prompt categories and system-prompt guardrails.

![Neutral Token Trajectory](llm-sandbox/plots/SBPJ_C1_curriculum_curve_tokens.png)
![ASCII Character Baseline](llm-sandbox/plots/BPJ_C1_curriculum_curve.png)