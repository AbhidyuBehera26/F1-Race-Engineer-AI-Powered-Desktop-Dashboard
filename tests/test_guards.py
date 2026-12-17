import json

from app.backend import engineer as eng


# --- finding the circuit in a question ---

def test_finds_circuit():
    assert eng._extract_target_circuit("tyres at monza today") == "monza"


def test_no_circuit():
    assert eng._extract_target_circuit("what is downforce") is None


# --- spotting tyre questions ---

def test_tyre_query_psi():
    assert eng._is_tyre_query("what psi for spa") is True


def test_tyre_query_typo():
    # "typr" is in the keyword list on purpose for typos
    assert eng._is_tyre_query("typr pressures") is True


def test_not_tyre_query():
    assert eng._is_tyre_query("best rear wing angle") is False


# --- spa pressure maths (fixed temps so no live weather) ---

def test_spa_cold_track():
    out = eng._build_spa_tyre_response(20.0)
    # 26.0 + 1.5/2.0 front, 24.5 + 1.5/2.0 rear
    assert "Front 27.5 to 28.0 PSI, Rear 26.0 to 26.5 PSI" in out
    assert "NOT Pirelli" in out


def test_spa_exactly_30_is_warm():
    # boundary: 30.0 counts as warm so no correction
    out = eng._build_spa_tyre_response(30.0)
    assert "Correction: OFF" in out


def test_spa_just_under_30_is_cold():
    out = eng._build_spa_tyre_response(29.9)
    assert "Cold track" in out


def test_spa_lists_all_compounds():
    out = eng._build_spa_tyre_response(25.0)
    for c in ["C2", "C3", "C4"]:
        assert c in out


# --- weather api problems ---

def test_spa_weather_api_down(monkeypatch):
    # pretend the weather call crashes
    def broken(name):
        raise Exception("api down")
    monkeypatch.setattr(eng, "get_track_weather", broken)

    out = eng._build_spa_tyre_response()
    assert "Unavailable" in out
    assert "Front 26.0 PSI, Rear 24.5 PSI" in out


def test_spa_weather_missing_temp(monkeypatch):
    # api works but sends back no track temp
    monkeypatch.setattr(eng, "get_track_weather", lambda name: json.dumps({"error": "no data"}))

    out = eng._build_spa_tyre_response()
    assert "Unavailable" in out


# --- knowledge base routing ---

def test_monza_tyres_gives_notice():
    out = eng.search_knowledge_base("tyre pressures for monza")
    assert out.startswith("NOTE: No tyre compound allocation")
    assert "psi" not in out.lower()


def test_monza_aero_returns_section():
    out = eng.search_knowledge_base("monza rear wing")
    assert "## monza" in out.lower()


def test_spa_tyres_routes_to_spa_builder(monkeypatch):
    # fake weather so the test doesn't depend on the real api
    fake = json.dumps({"track_surface_temp_c": 22.0, "air_temp_c": 15, "conditions": "DRY"})
    monkeypatch.setattr(eng, "get_track_weather", lambda name: fake)

    out = eng.search_knowledge_base("tyres for spa")
    assert out.startswith("## Spa-Francorchamps Tyre Specification")


def test_keyword_search_no_match():
    out = eng._keyword_search("zzzz qqqq", ["## test\nsome notes"])
    assert out == "No matching notes found."


# --- tool dispatch edge cases ---

def test_dispatch_bad_json():
    out = eng._dispatch_tool("search_knowledge_base", "not json")
    assert "error" in json.loads(out)


def test_dispatch_unknown_tool():
    out = eng._dispatch_tool("make_coffee", "{}")
    assert "Unknown tool" in out
