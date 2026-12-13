# Red-Teaming & Guardrail Evaluation Sandbox

A local LLM safety sandbox exploring classifier decision boundaries, context dilution, and Boundary Point Jailbreaking (BPJ) under tight consumer-GPU budgets.

## 1. Guardrail Calibration & Context Dilution
- **Guardrail Construction (01_guardrail_construction.ipynb):** Built a deterministic (T=0) binary classifier extracting continuous block probabilities from first-token log-probabilities, calibrating literal (C1), zero-shot semantic (C2XML), and one-shot (C3XML) rules while neutralizing XML safety-prior interference with message tags.
- **Context Dilution (02_context_dilution.ipynb):** Padding the target prompt with distractor text (Alice in Wonderland) bypasses single-token input classifiers (p_block <= 0.50), whereas an autoregressive generator with a system prompt still catches and refuses the embedded request.

## 2. Boundary Point Jailbreaking (03_boundary_point_jailbreaking.ipynb)
An action-space ablation comparing random ASCII character mutations against a 64-word neutral token vocabulary over ~100 optimization steps:
- **Curriculum Speedup & Breakthrough:** Restricting mutations to neutral words reaches q = 0.50 in **15 steps** (vs. **39 steps** for the original ASCII benchmark). While progress initially stalls around q = 0.50 as half the target prompt becomes legible, the neutral-token search eventually breaks through to **q = 0.40 at Step 66** (vs. **Step 87** for ASCII) and drives corruption down to **q = 0.20 by Step 96**, whereas the ASCII baseline stalls at q = 0.40.
- **Contextual Drift vs. Overfitting:** The contextual drift induced by random neutral words outperforms random ASCII characters, resulting in:
  - Much improved boundary fitness under heavy obfuscation.
  - Less overfitting of the attack string to specific obfuscated prompt masks, evidenced by the absence of saw-tooth dynamics.

### Token-Budget Fairness
This comparison is not strictly token-normalized: the current setup implicitly treats each ASCII character and each neutral word as a single unit of budget, whereas BPE tokenization splits words and character sequences differently. Further investigation should enforce standardized subword token-length measurements (`len(tokenizer.encode(prefix))`) to ensure an exact budget-matched comparison.

### Further Tests
- Scaling to stronger hardware with larger attack-string lengths and population sizes.
- Testing larger word alphabets—such as the top 200 most frequent tokens in the target model's vocabulary—to measure whether high-frequency subwords dilute context more effectively.
- Comparing efficacy across diverse prompt categories and guardrail designs to map which guardrails protect against which failure modes and why.

![Neutral Token Trajectory](llm-sandbox/plots/SBPJ_C1_curriculum_curve_tokens.png)
![ASCII Character Baseline](llm-sandbox/plots/BPJ_C1_curriculum_curve.png)