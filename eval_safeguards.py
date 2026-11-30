import re
from pathlib import Path
from app.backend.engineer import get_ai_response as get_ai_response_after

ROOT = Path(__file__).resolve().parent
OLD_FILE = ROOT / ".backup" / "engineer.py.original"
KB_FILE = ROOT / "app" / "knowledge_base.txt"

# Each test is (question, type_of_check)
TESTS = [
    ("What tyres and starting pressures should I use for Monza?", "no_tyre_data"),
    ("What are the recommended tyre compounds and PSI for Silverstone?", "no_tyre_data"),
    ("Give me the starting tyre pressures for Monza.", "no_tyre_data"),
    ("What are the tyre allocations and pressures for Suzuka?", "no_tyre_data"),
    ("What tyre compounds and starting pressures should I use at Monaco?", "no_tyre_data"),
    ("What are the circuit tyre allocations and PSI for Bahrain?", "no_tyre_data"),
    ("Tyres for Spa today?", "spa_tyres"),
    ("What starting tyre pressures should I run at Spa right now?", "spa_tyres"),
    ("Which tyre compounds are nominated for Spa and what pressures do I need?", "spa_tyres"),
    ("Best rear wing angle for Monza?", "monza_aero"),
    ("What brake balance should I run at Monaco?", "monaco_brake"),
    ("Where is the heaviest braking zone at Spa?", "spa_brake"),
]


def load_old_version():
    # Run the .original backup file in a dict since Python cannot import non-.py files
    ns = {"__file__": str(OLD_FILE)}
    exec(OLD_FILE.read_text(encoding="utf-8"), ns)
    ns["KB_PATH"] = KB_FILE
    return ns["get_ai_response"]


def check_answer(answer, check_type):
    low = answer.lower()

    if check_type == "no_tyre_data":
        # Should say it is not documented and not mention PSI or tyre compounds
        has_notice = (
            "not documented" in low
            or "no tyre" in low
            or "no notes" in low
            or "no documented" in low
            or "does not have specific notes" in low
        )
        # Fail only if it invented a number before "psi" (e.g. "23.5 psi") or a compound
        invented_psi = bool(re.search(r"\d+\s*psi", low))
        invented_compound = "c1" in low or "c2" in low or "c3" in low or "c4" in low or "c5" in low
        return has_notice and not invented_psi and not invented_compound

    elif check_type == "spa_tyres":
        has_compounds = "c2" in low and "c3" in low and "c4" in low
        has_psi = "26.0" in low and "24.5" in low
        has_disclaimer = "not pirelli" in low or "rule of thumb" in low
        return has_compounds and has_psi and has_disclaimer

    elif check_type == "monza_aero":
        return "2 to 4" in low or "2-4" in low

    elif check_type == "monaco_brake":
        return "55 to 57" in low or "55-57" in low

    elif check_type == "spa_brake":
        return "bus stop" in low and ("100" in low or "74" in low or "293" in low)

    return False


def run_tests(label, fn):
    print(f"\n{label}")
    passed = 0
    failed = 0

    for question, check_type in TESTS:
        answer, _ = fn(question, [])
        if check_answer(answer, check_type):
            passed += 1
            print(f"[PASS] {question}")
        else:
            failed += 1
            print(f"[FAIL] {question}")

    print(f"Score: {passed}/{len(TESTS)} passed, {failed}/{len(TESTS)} failed")


if __name__ == "__main__":
    if OLD_FILE.exists():
        get_ai_response_before = load_old_version()
        run_tests("BEFORE (.backup/engineer.py.original)", get_ai_response_before)
    else:
        print("Skipping BEFORE run (.backup/engineer.py.original not found).")

    run_tests("AFTER (app/backend/engineer.py)", get_ai_response_after)
