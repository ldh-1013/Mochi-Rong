using System;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using MochiRong.TechChecks;

namespace MochiRong.EditorTools
{
    /// <summary>
    /// T1 씬을 해상도별로 그려 PNG로 저장한다 (GDD 18.1 T1, 에디터 단계).
    ///   Unity.exe -batchmode -quit -projectPath . -executeMethod MochiRong.EditorTools.T1Capture.Run -logFile -
    /// 방식: 공식 API만 쓴다. 해상도마다 RenderTexture(W x H)를 만들어 카메라의 targetTexture로 지정하고
    ///       Camera.Render() → ReadPixels → EncodeToPNG로 저장한다.
    ///       PixelPerfectCamera는 targetTexture가 있으면 그 크기를 화면 크기처럼 쓴다 (URP 17.3.0 소스 PixelPerfectCamera.cs의 cameraRTSize).
    /// 한계 (보고서에 그대로 적는다):
    ///  - 이것은 "Game 뷰" 캡처가 아니다. Game 뷰 해상도를 바꾸려면 비공식·내부 API(UnityEditor.GameView, GameViewSizes 리플렉션)가 필요해서 쓰지 않았다.
    ///  - 따라서 노치·세이프 에어리어·실제 화면 출력(최종 블릿)과 UI 캔버스 동작은 이 캡처로 알 수 없다 (실기기 단계에서 측정).
    /// 결과: production/qa/evidence/week1/T1/editor/<가로>x<세로>.png 와 capture_log.txt.
    /// </summary>
    public static class T1Capture
    {
        // 해상도 후보 (제안, 실기기 값으로 나중에 교체). production/qa/evidence/week1/T1/resolution_table.md와 같게 유지한다.
        private static readonly Vector2Int[] Resolutions =
        {
            new Vector2Int(1080, 1920), new Vector2Int(1080, 2340), new Vector2Int(1080, 2400),
            new Vector2Int(720, 1280), new Vector2Int(1440, 3120),
        };

        private const string OutDir = "production/qa/evidence/week1/T1/editor";

        /// <summary>-executeMethod 대상. 성공 0, 실패 1.</summary>
        public static void Run()
        {
            int code = 0;
            try { RunInternal(); }
            catch (Exception e)
            {
                Debug.LogError("[T1Capture] 실패: " + e.GetType().Name + ": " + e.Message);
                code = 1;
            }
            EditorApplication.Exit(code);
        }

        private static void RunInternal()
        {
            if (!File.Exists(T1SceneBuilder.ScenePath))
                throw new FileNotFoundException("씬이 없다. 먼저 T1SceneBuilder.Build를 돌려라: " + T1SceneBuilder.ScenePath);

            EditorSceneManager.OpenScene(T1SceneBuilder.ScenePath, OpenSceneMode.Single);
            Camera cam = Camera.main;
            if (cam == null) throw new InvalidOperationException("MainCamera가 없다");
            var ppc = cam.GetComponent<PixelPerfectCamera>();
            if (ppc == null) throw new InvalidOperationException("PixelPerfectCamera가 없다");
            var overlay = UnityEngine.Object.FindFirstObjectByType<T1DebugOverlay>();
            if (overlay != null) overlay.visible = false;                    // 판정용 캡처에 글자가 섞이지 않게 (Camera.Render에는 OnGUI가 안 나오지만 명시)

            Directory.CreateDirectory(OutDir);
            var log = new StringBuilder();
            log.AppendLine("해상도\tPPC.pixelRatio\torthographicSize\tcamera.pixelRect\t저장 파일");

            foreach (Vector2Int r in Resolutions)
            {
                // sRGB 기본 포맷 RT: 선형 색 공간 프로젝트에서도 읽어 낸 값이 화면에 보이는 sRGB 값과 같다
                var rt = new RenderTexture(r.x, r.y, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default) { filterMode = FilterMode.Point };
                rt.Create();
                cam.targetTexture = rt;
                cam.Render();                                                // 1회차: PixelPerfectCamera가 카메라 설정을 갱신
                cam.Render();                                                // 2회차: 갱신된 설정으로 실제 그림

                RenderTexture.active = rt;
                var tex = new Texture2D(r.x, r.y, TextureFormat.RGBA32, false);
                tex.ReadPixels(new Rect(0, 0, r.x, r.y), 0, 0);
                tex.Apply();
                RenderTexture.active = null;

                string file = Path.Combine(OutDir, r.x + "x" + r.y + ".png");
                File.WriteAllBytes(file, tex.EncodeToPNG());
                log.AppendLine(r.x + "x" + r.y + "\t" + ppc.pixelRatio + "\t" + ppc.orthographicSize + "\t" + cam.pixelRect + "\t" + file.Replace('\\', '/'));
                Debug.Log("[T1Capture] " + r.x + "x" + r.y + " 저장: pixelRatio=" + ppc.pixelRatio + " ortho=" + ppc.orthographicSize + " pixelRect=" + cam.pixelRect);

                cam.targetTexture = null;
                rt.Release();
                UnityEngine.Object.DestroyImmediate(rt);
                UnityEngine.Object.DestroyImmediate(tex);
            }
            File.WriteAllText(Path.Combine(OutDir, "capture_log.txt"), log.ToString(), new UTF8Encoding(false));
            Debug.Log("[T1Capture] 완료: " + Resolutions.Length + "장");
        }
    }
}
