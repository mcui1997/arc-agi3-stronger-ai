## 1. Prediction accuracy vs. a null predictor

Null predictor: always predict that the grid will change, on the same moves.

| Model | Game | Checked | Model accuracy | Null accuracy |
|---|---|---|---|---|
| Claude Haiku 5.5 | cn04 | 615 | 0.84 | 0.97 |
| Claude Haiku 5.5 | ft09 | 456 | 0.39 | 0.26 |
| Claude Haiku 5.5 | ls20 | 592 | 0.79 | 0.99 |
| Claude Haiku 5.5 | r11l | 513 | 0.72 | 1.00 |
| Claude Haiku 5.5 | vc33 | 495 | 0.65 | 1.00 |
| Claude Haiku 5.5 | all | 2671 | 0.69 | 0.87 |
| Claude Sonnet 5.5 | cn04 | 467 | 0.93 | 0.97 |
| Claude Sonnet 5.5 | ft09 | 395 | 0.74 | 0.72 |
| Claude Sonnet 5.5 | ls20 | 459 | 0.94 | 0.97 |
| Claude Sonnet 5.5 | r11l | 447 | 0.90 | 1.00 |
| Claude Sonnet 5.5 | vc33 | 443 | 0.88 | 1.00 |
| Claude Sonnet 5.5 | all | 2211 | 0.88 | 0.94 |

## 2. Information efficiency from the model's confidences

Entropy in bits of the normalized confidences of the hypotheses held at each move.
Net reduction per action = (entropy at first move - entropy at last move) / actions.

| Model | Runs | Mean entropy, first move | Mean entropy, last move | Net reduction per action |
|---|---|---|---|---|
| Claude Haiku 5.5 | 15 | 1.02 | 0.90 | 0.0015 |
| Claude Sonnet 5.5 | 15 | 0.51 | 0.76 | -0.0031 |

## 3. Adaptation variant: only game overs before the last level progress

| Agent | Game | Seed | A_d (paper) | A_d (variant) | Verdict (paper) | Verdict (variant) |
|---|---|---|---|---|---|---|
| Rule-based | r11l | 1 | 0.00 | 1.00 | Weak | Stronger |
| Claude Haiku 5.5 | r11l | 3 | 0.00 | 1.00 | Weak | Stronger |
| Claude Sonnet 5.5 | ft09 | 2 | 0.00 | 1.00 | Weak | Stronger |
| Claude Sonnet 5.5 | r11l | 1 | 0.00 | 1.00 | Weak | Stronger |
| Claude Sonnet 5.5 | r11l | 2 | 0.00 | 1.00 | Weak | Stronger |
| Claude Sonnet 5.5 | r11l | 3 | 0.00 | 1.00 | Weak | Stronger |

Stronger verdicts per agent (paper rule -> variant): Rule-based 0 -> 1, Claude Haiku 5.5 0 -> 1, Random 0 -> 0, Claude Sonnet 5.5 4 -> 8

## 4. Runs that completed a level and later hit a game over

| Agent | Game | Seed | Level done at action | First later game over at action | Actions left after it |
|---|---|---|---|---|---|
| Rule-based | r11l | 1 | 58 | 68 | 13 |
| Claude Haiku 5.5 | r11l | 3 | 31 | 42 | 39 |
| Claude Sonnet 5.5 | ft09 | 2 | 14 | 55 | 26 |
| Claude Sonnet 5.5 | r11l | 1 | 7 | 25 | 56 |
| Claude Sonnet 5.5 | r11l | 2 | 21 | 48 | 33 |
| Claude Sonnet 5.5 | r11l | 3 | 18 | 78 | 3 |
