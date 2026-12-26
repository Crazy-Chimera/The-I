from the_i.math.engine import State, compute_e, find_best_path, list_formula_ids

def test_elegance():
    assert compute_e(10, 0.5) == 20.0

def test_path():
    path, m = find_best_path(State(phi=0.5, r=4), State(phi=0.95, r=12), candidates=3)
    assert "J_I" in m

def test_formulas():
    assert "F2.1" in list_formula_ids()
