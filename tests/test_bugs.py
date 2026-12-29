"""2026-12-30 修正的 bug，每個都有對應的測試。修正前這些測試會失敗。"""
import numpy as np

from fake_camera import run, screen_value


def test_normal_session_runs_and_scores():
    r = run([(20, 1)])
    assert any(t.startswith("Break in") for t in r.screen)
    assert screen_value(r.screen, "Good") == 100.0


def test_leaving_during_calibration_does_not_freeze_the_timer():
    # 校正到一半離開 3 秒再回來：以前計時器永遠顯示 PAUSED，也不再評分
    r = run([(4, 1), (3, 0), (60, 1)])
    assert "Timer: PAUSED" not in r.screen
    assert any(t.startswith("Break in") or t == "TIME TO STAND UP!" for t in r.screen)
    assert screen_value(r.screen, "Good") is not None


def slouch_after_17s(t):
    return 0.3 if t > 17 else 0.0


def test_time_away_is_not_counted_as_posture_time():
    # 同樣的駝背，中間離開 10 分鐘，統計應該和沒離開時一樣
    stayed = run([(20, 1), (10, 1)], slouch_after_17s)
    left = run([(20, 1), (600, 0), (10, 1)], slouch_after_17s)
    assert screen_value(left.screen, "Max Bad Streak") < 15     # 以前是 612.8 秒
    assert screen_value(left.screen, "Bad") < 70                 # 以前是 98.7%
    assert abs(screen_value(left.screen, "Bad") - screen_value(stayed.screen, "Bad")) < 15


def test_leaving_again_during_return_check_keeps_the_whole_absence():
    # 離開 300 秒、回來 2 秒 (還在 3 秒確認期)、又離開 300 秒：報表要記約 600 秒
    r = run([(20, 1), (300, 0), (2, 1), (300, 0), (10, 1)])
    away_periods = r.reports[0][2]
    total = sum(end - start for start, end in away_periods)
    assert 600 <= total <= 610          # 以前只記 303 秒


def test_camera_without_frames_ends_the_program_and_still_writes_a_report():
    r = run([(5, 1)], camera_works=False)
    assert not r.stuck                  # 以前永遠卡在迴圈裡
    assert len(r.reports) == 1


def test_report_good_ratio_matches_the_screen():
    from report_generator import good_posture_ratio
    # 肩膀斜約 8 度 → 每幀 90 分 (有扣分，但高於 80)
    r = run([(20, 1)], lambda t: 0.1 if t >= 8 else 0.0)
    score_log, _, _, summary = r.reports[0]
    scores = [s for _, s in score_log]
    on_screen = screen_value(r.screen, "Good")
    assert abs(good_posture_ratio(scores, summary) - on_screen) < 0.1   # 以前報表寫 100%、畫面 0%
    assert good_posture_ratio(scores) == 0.0     # 沒有 summary 時也是同一個定義


def test_privacy_blur_covers_the_whole_frame_when_nobody_is_detected():
    import importlib
    import sys
    sys.modules.pop("main", None)
    main = importlib.import_module("main")
    rng = np.random.default_rng(0)
    room = (rng.random((72, 128, 3)) * 255).astype(np.uint8)
    out = main.apply_privacy_blur(room, None)       # 沒偵測到人 → 沒有遮罩
    assert out.shape == room.shape
    assert not (out == room).all()                  # 以前原圖照樣顯示
    mask = np.zeros((72, 128), np.float32)
    mask[20:50, 40:90] = 1.0                        # 有人：人保留原圖，背景模糊
    out = main.apply_privacy_blur(room, mask)
    assert (out[20:50, 40:90] == room[20:50, 40:90]).all()
    assert not (out[:10] == room[:10]).all()
