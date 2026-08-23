from src.optimization import recommend_fleet

def test_recommend_fleet():
    assert recommend_fleet(100, 0.10) == 110
