"""用假的攝影機、假的時鐘、假的姿勢偵測跑「真正的」main.main()。

script 是 [(秒數, 人在不在畫面前), ...]，每秒 10 幀。
lean(t) 回傳第 t 秒左肩往下偏移多少 (畫面高度的比例)，用來模擬肩膀傾斜。
回傳最後一幀畫面上的文字、報表收到的參數、以及是否卡在迴圈裡。
"""
import sys
import types
import unittest.mock as mock

import numpy as np

FPS = 10
CODE_MODULES = ("main", "posture_score", "posture_history", "ui_painter",
                "voice_assistant", "report_generator")


class StuckInLoop(Exception):
    pass


def run(script, lean=lambda t: 0.0, camera_works=True, max_reads=20000):
    present = [p for seconds, p in script for _ in range(int(seconds * FPS))]
    clock = [1000.0]
    frame_no = [-1]
    texts = [[] for _ in present]
    report_calls = []

    class Landmark:
        def __init__(self, x, y):
            self.x, self.y = x, y

    def enum(v):
        return types.SimpleNamespace(value=v)

    landmark_ids = types.SimpleNamespace(LEFT_SHOULDER=enum(0), RIGHT_SHOULDER=enum(1),
                                         LEFT_EYE=enum(2), RIGHT_EYE=enum(3), NOSE=enum(4))

    class FakePose:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def process(self, frame):
            if not present[frame_no[0]]:
                return types.SimpleNamespace(pose_landmarks=None, segmentation_mask=None)
            d = lean(frame_no[0] / FPS)
            points = [Landmark(.7, .8 + d), Landmark(.3, .8), Landmark(.54, .4),
                      Landmark(.46, .4), Landmark(.5, .45)]
            return types.SimpleNamespace(segmentation_mask=None,
                                         pose_landmarks=types.SimpleNamespace(landmark=points))

    fake_mp = mock.MagicMock()
    fake_mp.solutions.pose.PoseLandmark = landmark_ids
    fake_mp.solutions.pose.Pose = FakePose

    fake_cv2 = mock.MagicMock()
    cap = fake_cv2.VideoCapture.return_value
    cap.isOpened.return_value = True
    blank = np.zeros((720, 1280, 3), np.uint8)

    def read():
        frame_no[0] += 1
        clock[0] += 1 / FPS
        if frame_no[0] >= max_reads:
            raise StuckInLoop
        return (True, blank.copy()) if camera_works else (False, None)

    cap.read.side_effect = read
    fake_cv2.cvtColor.side_effect = lambda f, code: f
    fake_cv2.putText.side_effect = lambda img, text, *a, **k: texts[frame_no[0]].append(text)
    fake_cv2.waitKey.side_effect = lambda n: ord("q") if frame_no[0] == len(present) - 1 else 255

    fake_report = types.ModuleType("report_generator")
    fake_report.generate_report = lambda *args: report_calls.append(args)

    for name in CODE_MODULES:
        sys.modules.pop(name, None)
    patches = {"cv2": fake_cv2, "mediapipe": fake_mp, "pyttsx3": mock.MagicMock(),
               "report_generator": fake_report}
    stuck = False
    with mock.patch.dict(sys.modules, patches), \
            mock.patch("time.time", lambda: clock[0]), \
            mock.patch("time.sleep", lambda s: None), \
            mock.patch("builtins.print"):
        import main
        try:
            main.main()
        except StuckInLoop:
            stuck = True
    for name in CODE_MODULES:
        sys.modules.pop(name, None)
    last = texts[-1] if texts and not stuck else []
    return types.SimpleNamespace(screen=last, reports=report_calls, stuck=stuck)


def screen_value(screen, prefix):
    """從畫面文字取出例如 'Good: 38.3%' 的數字。"""
    for text in screen:
        if text.startswith(prefix):
            return float(text.split(":", 1)[1].strip().rstrip("%s"))
    return None
