# Results

1,500 cut points (250 per test repo, seed 42). Share of test targets never seen in training: 20.5% (held-out files: 9.2%).

| Model | n | Top-1 | Top-5 | Edit dist | ms/pred | Held-out top-1 | Held-out top-5 |
|---|---|---|---|---|---|---|---|
| word | 1 | 7.4% | 18.8% | 0.825 | 3 | 5.6% | 15.6% |
| word | 2 | 14.7% | 30.7% | 0.760 | 10 | 14.0% | 31.2% |
| word | 3 | 19.5% | 35.5% | 0.717 | 18 | 27.2% | 45.6% |
| word | 4 | 19.7% | 35.8% | 0.714 | 20 | 26.8% | 46.0% |
| word | 5 | 20.1% | 35.4% | 0.710 | 20 | 27.6% | 47.6% |
| word | 6 | 20.1% | 35.3% | 0.707 | 22 | 28.4% | 47.6% |
| word | 7 | 20.3% | 35.2% | 0.704 | 24 | 28.0% | 47.6% |
| word | 8 | 19.5% | 35.0% | 0.711 | 25 | 28.4% | 47.2% |
| word | 9 | 19.7% | 35.0% | 0.709 | 27 | 28.8% | 46.8% |
| word | 10 | 19.6% | 34.9% | 0.710 | 24 | 29.2% | 46.4% |
| letter | 1 | 0.2% | 1.7% | 0.898 | 1 | 0.0% | 0.4% |
| letter | 2 | 0.1% | 1.5% | 0.922 | 2 | 0.0% | 1.6% |
| letter | 3 | 3.7% | 10.5% | 0.873 | 3 | 3.6% | 11.6% |
| letter | 4 | 11.7% | 27.7% | 0.800 | 5 | 10.8% | 31.6% |
| letter | 5 | 14.7% | 30.9% | 0.773 | 9 | 14.8% | 37.2% |
| letter | 6 | 18.1% | 33.3% | 0.739 | 12 | 19.6% | 40.8% |
| letter | 7 | 18.4% | 34.5% | 0.735 | 16 | 20.4% | 42.4% |
| letter | 8 | 19.1% | 35.2% | 0.729 | 24 | 21.2% | 42.4% |
| letter | 9 | 18.8% | 34.5% | 0.726 | 31 | 26.4% | 44.4% |
| letter | 10 | 19.3% | 34.3% | 0.723 | 14 | 25.6% | 45.6% |
| ast | - | 20.2% | 33.7% | 0.715 | 9 | 19.6% | 36.4% |

**Best model: ast** (top-5 33.7%, 9 ms). The highest top-5 is word n=4 (35.8%). 13 models are within 2.4 points of it, which counts as a tie, and the fastest of them wins.

![Accuracy against n](accuracy_vs_n.png)

## Top-5 per group at each model's best n (by test top-5)

| Group | word | letter | ast |
|---|---|---|---|
| sqlalchemy | 31.6% (n=4) | 33.2% (n=8) | 34.4% |
| requests | 42.4% (n=4) | 38.0% (n=8) | 34.4% |
| click | 35.2% (n=4) | 36.0% (n=8) | 36.8% |
| django | 36.0% (n=4) | 36.8% (n=8) | 34.8% |
| flask | 39.6% (n=4) | 39.6% (n=8) | 36.8% |
| geekcomputers | 30.0% (n=4) | 27.6% (n=8) | 25.2% |
| heldout | 46.0% (n=4) | 42.4% (n=8) | 36.4% |
