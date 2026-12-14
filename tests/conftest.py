# Shared fixtures: models trained on the toy corpus in tests/data/.
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ast_model import ASTModel
from models import LetterModel, WordModel
from prep import tokenize_source

TOY = ROOT / "tests" / "data" / "toy.py"


@pytest.fixture(scope="session")
def toy_tokens():
    return tokenize_source(TOY.read_bytes())


@pytest.fixture(scope="session")
def word(toy_tokens):
    return WordModel(toy_tokens)


@pytest.fixture(scope="session")
def letter():
    return LetterModel(TOY.read_text())


@pytest.fixture(scope="session")
def ast_toy(toy_tokens, tmp_path_factory):
    folder = tmp_path_factory.mktemp("corpus")
    (folder / "data" / "raw").mkdir(parents=True)
    shutil.copy(TOY, folder / "data" / "raw" / "toy.py")
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(folder)
        return ASTModel(["toy.py"], toy_tokens, samples=300)
