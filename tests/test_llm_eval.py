import pytest
import requests

from app.backend.engineer import get_ai_response
from eval_safeguards import TESTS, check_answer


def ollama_up():
    # quick check so these skip cleanly if ollama isn't running
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


@pytest.mark.llm
@pytest.mark.skipif(not ollama_up(), reason="ollama not running")
@pytest.mark.parametrize("question,check", TESTS)
def test_llm_answer(question, check):
    answer, _ = get_ai_response(question, [])
    # print the answer if it fails so I can see what went wrong
    assert check_answer(answer, check), answer
