using UnityEngine;
#if UNITY_EDITOR || DEVELOPMENT_BUILD
using UnityEngine.Rendering.Universal;
#endif

namespace MochiRong.TechChecks
{
    /// <summary>
    /// T1(Pixel Perfect 정수 배율, GDD 18.1) 확인용 디버그 오버레이.
    /// 화면 왼쪽 위에 해상도·카메라 영역·Pixel Perfect 배율·세이프 에어리어·DPI를 글자로 보여 준다.
    /// 릴리스 빌드 제외 방식:
    ///  - 클래스 껍데기는 항상 컴파일되지만(씬이 이 컴포넌트를 참조해도 "Missing Script"가 나지 않게),
    ///    내용(OnGUI와 Pixel Perfect 참조)은 전부 <c>#if UNITY_EDITOR || DEVELOPMENT_BUILD</c> 안에 있다.
    ///    그래서 릴리스 빌드에서는 아무것도 그리지 않고 URP 타입도 참조하지 않는다.
    ///  - 이 씬(T1_PixelPerfect)은 Build Settings 씬 목록에 넣지 않는다 (18.1 "기술 검증용 씬").
    /// 쓰는 값은 공식 프로퍼티뿐이다: Screen.width/height/dpi/safeArea, Camera.pixelRect,
    /// PixelPerfectCamera.pixelRatio·orthographicSize·cropFrame·gridSnapping·assetsPPU·refResolutionX/Y (URP 17.3.0 소스 확인).
    /// </summary>
    public class T1DebugOverlay : MonoBehaviour
    {
        /// <summary>false로 두면 아무것도 그리지 않는다 (캡처 때 화면을 가리지 않게).</summary>
        public bool visible = true;

        /// <summary>
        /// 시작 후 이 초가 지나면 오버레이를 그리지 않는다 (기본 8초). 판정용 캡처를 오버레이 없이 찍기 위한 값이다.
        /// 씬 파일을 다시 만들지 않아도 되게 직렬화 필드의 기본값으로 둔다 (씬에 값이 저장돼 있지 않으면 이 초기값을 쓴다).
        /// 0 이하이면 시간이 지나도 숨기지 않는다.
        /// </summary>
        public float hideAfterSeconds = 8f;

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        private Camera _camera;                    // 측정 대상 카메라 (없으면 Camera.main)
        private PixelPerfectCamera _ppc;           // 같은 카메라의 Pixel Perfect 컴포넌트
        private GUIStyle _style;                   // 글자 스타일 (해상도에 따라 크기를 맞춘다)
        private float _startTime;                  // 시작 시각 (Time.realtimeSinceStartup 기준, hideAfterSeconds 계산용)

        private void Awake()
        {
            _startTime = Time.realtimeSinceStartup;
        }

        private void OnGUI()
        {
            if (!visible) return;
            if (hideAfterSeconds > 0f && Time.realtimeSinceStartup - _startTime >= hideAfterSeconds) return;   // 시간이 지나면 그리지 않는다
            if (_camera == null) _camera = Camera.main;
            if (_camera != null && _ppc == null) _ppc = _camera.GetComponent<PixelPerfectCamera>();
            // 줄바꿈을 끈다: 켜 두면 긴 줄이 두 줄로 접혀 계산한 상자 높이보다 글자가 길어져 마지막 줄이 잘렸다
            if (_style == null) _style = new GUIStyle(GUI.skin.label) { richText = false, alignment = TextAnchor.UpperLeft, wordWrap = false };
            _style.normal.textColor = Color.white;

            Rect sa = Screen.safeArea;
            string text =
                "Screen " + Screen.width + "x" + Screen.height + "  dpi " + Screen.dpi + "\n" +
                "safeArea x" + sa.x + " y" + sa.y + " w" + sa.width + " h" + sa.height + "\n" +
                (_camera != null ? "camera.pixelRect " + _camera.pixelRect + "\n" : "camera 없음\n") +
                (_ppc != null
                    ? "PPC pixelRatio " + _ppc.pixelRatio + "  orthoSize " + _ppc.orthographicSize + "\n" +
                      "PPC crop " + _ppc.cropFrame + "  snap " + _ppc.gridSnapping + "\n" +
                      "PPC PPU " + _ppc.assetsPPU + "  ref " + _ppc.refResolutionX + "x" + _ppc.refResolutionY
                    : "PixelPerfectCamera 없음");

            // 글자 크기: 화면 높이에 비례하되, 가장 긴 줄이 화면 폭 안에 들어올 때까지 줄인다 (오른쪽이 잘리지 않게)
            _style.fontSize = Mathf.Max(14, Screen.height / 60);
            Vector2 size = _style.CalcSize(new GUIContent(text));
            while (size.x > Screen.width - 28 && _style.fontSize > 10)
            {
                _style.fontSize--;
                size = _style.CalcSize(new GUIContent(text));
            }

            // 글자 뒤에 반투명 검정 상자를 깐다 (격자 위에서도 읽히게). 높이는 줄 수만큼 계산하고 여유 한 줄을 더한다
            Rect box = new Rect(8, 8, size.x + 12, size.y + _style.lineHeight + 8);
            Color prev = GUI.color;
            GUI.color = new Color(0f, 0f, 0f, 0.6f);
            GUI.DrawTexture(box, Texture2D.whiteTexture);
            GUI.color = prev;
            GUI.Label(new Rect(box.x + 6, box.y + 4, size.x, size.y + _style.lineHeight), text, _style);
        }
#endif
    }
}
