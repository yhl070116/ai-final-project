import config
import main


def test_normal_row_is_kept():
    rows = [{"날짜": "2026-03-02", "음식종류": "치킨", "금액": "19861"}]

    kept, discarded = main.정제(rows, config.설정())

    assert kept == [("2026-03-02", "치킨", 19861)]
    assert discarded == {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}


def test_empty_amount_increments_missing_value_count():
    rows = [{"날짜": "2026-04-10", "음식종류": "분식", "금액": ""}]

    kept, discarded = main.정제(rows, config.설정())

    assert kept == []
    assert discarded["수치가 비어 있음"] == 1


def test_maximum_amount_is_kept():
    rows = [{"날짜": "2026-05-03", "음식종류": "중식", "금액": "80000"}]

    kept, discarded = main.정제(rows, config.설정())

    assert kept == [("2026-05-03", "중식", 80000)]
    assert discarded["범위 밖"] == 0