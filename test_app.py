from app import calc_pnl


def test_long_win():
    assert calc_pnl("NQ", "long", 1, 20000, 20010) == 200


def test_short_loss():
    assert calc_pnl("MES", "short", 2, 6000, 6005) == -50
