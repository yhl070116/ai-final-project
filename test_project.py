import config
import main


def _run_csv(tmp_path, monkeypatch, capsys, rows):
    settings = config.설정()
    csv_path = tmp_path / "배달주문.csv"
    csv_path.write_text(
        "날짜,음식종류,금액\n" + "\n".join(rows) + "\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        config,
        "설정",
        lambda: {**settings, "파일": str(csv_path)},
    )

    main.main()
    return capsys.readouterr().out


def test_normal_rows_are_read_and_kept(tmp_path, monkeypatch, capsys):
    output = _run_csv(
        tmp_path,
        monkeypatch,
        capsys,
        [
            "2026-07-14,한식,31542",
            "2026-08-03,치킨,12703",
            "2026-09-22,피자,49599",
        ],
    )

    assert "읽은 행 수: 3" in output
    assert "분석할 행 수: 3" in output
    assert "버린 행 수: 0" in output

    totals = output.split("[분류별 합계]", 1)[1]
    assert "한식" in totals
    assert "31,542 원" in totals
    assert "치킨" in totals
    assert "12,703 원" in totals
    assert "피자" in totals
    assert "49,599 원" in totals


def test_empty_amount_is_counted_as_exception(tmp_path, monkeypatch, capsys):
    output = _run_csv(
        tmp_path,
        monkeypatch,
        capsys,
        [
            "2026-07-14,한식,31542",
            "2026-08-21,중식,",
            "2026-09-22,피자,49599",
        ],
    )

    assert "읽은 행 수: 3" in output
    assert "분석할 행 수: 2" in output
    assert "버린 행 수: 1  (수치가 비어 있음 1 · 숫자가 아님 0 · 범위 밖 0)" in output
    assert "CSV 3행: 날짜=2026-08-21, 분류=중식, 수치='' -> 수치가 비어 있음" in output


def test_configured_maximum_amount_is_kept(tmp_path, monkeypatch, capsys):
    maximum = config.설정()["최댓값"]
    output = _run_csv(
        tmp_path,
        monkeypatch,
        capsys,
        [f"2026-12-01,분식,{maximum}"],
    )

    assert "읽은 행 수: 1" in output
    assert "분석할 행 수: 1" in output
    assert "버린 행 수: 0  (수치가 비어 있음 0 · 숫자가 아님 0 · 범위 밖 0)" in output
    assert f"{maximum:,} 원" in output
