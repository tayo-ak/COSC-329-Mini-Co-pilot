# Sources

The models are trained and tested on 12 open-source Python repositories. The
exact commits are also in `data/sources.csv`, which `download_corpus.py` reads.
The code itself is not included in this repo.

| Repo | Used for | License | License file | Commit |
|---|---|---|---|---|
| [django](https://github.com/django/django) | Testing | BSD-3-Clause | [LICENSE](https://github.com/django/django/blob/5b0c26e7f6165433e212b27939e6e7940e0eb471/LICENSE) | [`5b0c26e7f6`](https://github.com/django/django/tree/5b0c26e7f6165433e212b27939e6e7940e0eb471) |
| [scikit-learn](https://github.com/scikit-learn/scikit-learn) | Training | BSD-3-Clause | [COPYING](https://github.com/scikit-learn/scikit-learn/blob/990620c9c9e9b331e18da617dfb0c7ebddfe5a96/COPYING) | [`990620c9c9`](https://github.com/scikit-learn/scikit-learn/tree/990620c9c9e9b331e18da617dfb0c7ebddfe5a96) |
| [pandas](https://github.com/pandas-dev/pandas) | Training | BSD-3-Clause | [LICENSE](https://github.com/pandas-dev/pandas/blob/b7c5ab1ce34ffe264204b86cd25090bc42a98cf4/LICENSE) | [`b7c5ab1ce3`](https://github.com/pandas-dev/pandas/tree/b7c5ab1ce34ffe264204b86cd25090bc42a98cf4) |
| [flask](https://github.com/pallets/flask) | Testing | BSD-3-Clause | [LICENSE.txt](https://github.com/pallets/flask/blob/49943b5a94413a530761350f04e896f76e8d620e/LICENSE.txt) | [`49943b5a94`](https://github.com/pallets/flask/tree/49943b5a94413a530761350f04e896f76e8d620e) |
| [requests](https://github.com/psf/requests) | Testing | Apache-2.0 | [LICENSE](https://github.com/psf/requests/blob/3c7baaa05ab4aa49cc819ce3a819d260de19c157/LICENSE) | [`3c7baaa05a`](https://github.com/psf/requests/tree/3c7baaa05ab4aa49cc819ce3a819d260de19c157) |
| [sqlalchemy](https://github.com/sqlalchemy/sqlalchemy) | Testing | MIT | [LICENSE](https://github.com/sqlalchemy/sqlalchemy/blob/b0f97f56cc71a1ec96f39c76bdef36f453b81cc6/LICENSE) | [`b0f97f56cc`](https://github.com/sqlalchemy/sqlalchemy/tree/b0f97f56cc71a1ec96f39c76bdef36f453b81cc6) |
| [sympy](https://github.com/sympy/sympy) | Training | BSD-3-Clause | [LICENSE](https://github.com/sympy/sympy/blob/62a9bf72e1f5fcd338e804809d83721a180aaad3/LICENSE) | [`62a9bf72e1`](https://github.com/sympy/sympy/tree/62a9bf72e1f5fcd338e804809d83721a180aaad3) |
| [numpy](https://github.com/numpy/numpy) | Training | BSD-3-Clause | [LICENSE.txt](https://github.com/numpy/numpy/blob/744cbe9133741f740da7a548d1ef6f873c4b0fcf/LICENSE.txt) | [`744cbe9133`](https://github.com/numpy/numpy/tree/744cbe9133741f740da7a548d1ef6f873c4b0fcf) |
| [click](https://github.com/pallets/click) | Testing | BSD-3-Clause | [LICENSE.txt](https://github.com/pallets/click/blob/08b803cf32ceb2ae6a772c62d5da42757a897d44/LICENSE.txt) | [`08b803cf32`](https://github.com/pallets/click/tree/08b803cf32ceb2ae6a772c62d5da42757a897d44) |
| [scrapy](https://github.com/scrapy/scrapy) | Training | BSD-3-Clause | [LICENSE](https://github.com/scrapy/scrapy/blob/7cfd335975661534e9f6b7d6e267f01ff1c79bca/LICENSE) | [`7cfd335975`](https://github.com/scrapy/scrapy/tree/7cfd335975661534e9f6b7d6e267f01ff1c79bca) |
| [thealgorithms](https://github.com/TheAlgorithms/Python) | Training | MIT | [LICENSE.md](https://github.com/TheAlgorithms/Python/blob/30507bbe41397065728167fb09aa820f9fce8dc7/LICENSE.md) | [`30507bbe41`](https://github.com/TheAlgorithms/Python/tree/30507bbe41397065728167fb09aa820f9fce8dc7) |
| [geekcomputers](https://github.com/geekcomputers/Python) | Testing | MIT | [LICENSE.md](https://github.com/geekcomputers/Python/blob/ee2d9142bd9e14c45ab0d3fdcd222b48ff4f9c87/LICENSE.md) | [`ee2d9142bd`](https://github.com/geekcomputers/Python/tree/ee2d9142bd9e14c45ab0d3fdcd222b48ff4f9c87) |

## Software

- Python 3.12 (tokenize, ast, Tkinter)
- [NumPy](https://numpy.org): fast n-gram counting
- [tree-sitter](https://tree-sitter.github.io) and [tree-sitter-python](https://github.com/tree-sitter/tree-sitter-python): syntax trees for the AST model
- [Matplotlib](https://matplotlib.org): the accuracy chart
- [pytest](https://pytest.org): tests
