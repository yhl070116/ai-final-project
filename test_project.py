from pathlib import Path

import pytest

import config
import main


def _row(settings, amount, date="2026-06-11", category="테스트"):
    return {
        settings["날짜열"]: date,
        settings["분류열"]: category,
        settings["수치열"]: amount,
    }


def _empty_discard_counts():
    return {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}


@pytest.mark.parametrize(
    ("amount", "date", "category"),
    [
        ("0", "2026-03-02", "치킨"),
        ("19861", "2026-03-03", "피자"),
        ("27431", "2026-03-04", "한식"),
        (str(config.설정()["최댓값"] - 1), "2026-05-02", "분식"),
        (str(config.설정()["최댓값"]), "2026-05-03", "중식"),
    ],
)
def test_valid_values_are_kept_in_order(amount, date, category):
    settings = config.설정()
    rows = [_row(settings, amount, date, category)]
    expected_amount = int(amount)

    kept, discarded = main.정제(rows, settings)

    assert kept == [(date, category, expected_amount)]
    assert discarded == _empty_discard_counts()


@pytest.mark.parametrize("amount", ["", " ", "\t", None])
def test_empty_amounts_are_counted(amount):
    settings = config.설정()

    kept, discarded = main.정제([_row(settings, amount)], settings)

    assert kept == []
    assert discarded == {
        "수치가 비어 있음": 1,
        "숫자가 아님": 0,
        "범위 밖": 0,
    }


@pytest.mark.parametrize("amount", ["many", "12.5", "1,234"])
def test_non_integer_amounts_are_counted_as_non_numeric(amount):
    settings = config.설정()

    kept, discarded = main.정제([_row(settings, amount)], settings)

    assert kept == []
    assert discarded == {
        "수치가 비어 있음": 0,
        "숫자가 아님": 1,
        "범위 밖": 0,
    }


@pytest.mark.parametrize(
    "amount",
    ["-1", str(config.설정()["최댓값"] + 1)],
)
def test_values_outside_configured_range_are_discarded(amount):
    settings = config.설정()

    kept, discarded = main.정제([_row(settings, amount)], settings)

    assert kept == []
    assert discarded == {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 1,
    }


def test_main_reads_delivery_csv_and_prints_results(monkeypatch, capsys):
    settings = config.설정()
    csv_path = Path(__file__).parent / settings["파일"]
    monkeypatch.setattr(
        config,
        "설정",
        lambda: {**settings, "파일": str(csv_path)},
    )

    main.main()

    output = capsys.readouterr().out
    assert "=== 배달주문 분석 ===" in output
    assert "읽은 행 수: 105" in output
    assert "분석할 행 수: 101" in output
    assert "버린 행 수: 4  (수치가 비어 있음 4 · 숫자가 아님 0 · 범위 밖 0)" in output

    maximum_section = output.split("[분류별 최댓값]", 1)[1]
    assert "80,000 원" in maximum_section
