using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using MochiRong.TechChecks;

namespace MochiRong.EditorTools
{
    /// <summary>
    /// T1(Pixel Perfect 정수 배율, GDD 18.1) 씬을 코드로 만든다.
    ///   Unity.exe -batchmode -quit -projectPath . -executeMethod MochiRong.EditorTools.T1SceneBuilder.Build -logFile -
    /// 하는 일:
    ///  1) T1_TestFrame.png(tools/qa/make_t1_sprite.py가 만든 270x480)의 임포트 설정을 맞춘다.
    ///     Sprite Single, PPU 32, Point(no filter), 압축 없음, 밉맵 끔, NPOT 크기 조정 없음.
    ///  2) 씬 T1_PixelPerfect.unity를 새로 만든다: 2D 카메라 1대 + PixelPerfectCamera + 테스트 스프라이트 + 디버그 오버레이.
    ///  3) PixelPerfectCamera 설정은 GDD 기준 그대로: Crop Frame None, Grid Snapping Upscale Render Texture, PPU 32, 기준 해상도 270x480.
    ///     쓴 프로퍼티는 모두 URP 17.3.0 소스(PixelPerfectCamera.cs)에서 확인한 공개 프로퍼티다.
    /// 필터 모드(RetroAA/Point)는 GDD에 정해진 값이 없고 공개 프로퍼티도 없어서(내부 필드 m_FilterMode) 건드리지 않는다 (기본 RetroAA).
    /// </summary>
    public static class T1SceneBuilder
    {
        public const string TechDir = "Assets/_Game/Scenes/Tech";
        public const string SpritePath = TechDir + "/T1_TestFrame.png";
        public const string ScenePath = TechDir + "/T1_PixelPerfect.unity";

        /// <summary>-executeMethod 대상. 성공 0, 실패 1로 끝낸다.</summary>
        public static void Build()
        {
            int code = 0;
            try { BuildInternal(); }
            catch (Exception e)
            {
                Debug.LogError("[T1SceneBuilder] 실패: " + e.GetType().Name + ": " + e.Message);
                code = 1;
            }
            EditorApplication.Exit(code);
        }

        private static void BuildInternal()
        {
            if (!File.Exists(SpritePath))
                throw new FileNotFoundException("테스트 스프라이트가 없다. 먼저 python tools/qa/make_t1_sprite.py를 돌려라: " + SpritePath);

            // 1) 임포트 설정
            AssetDatabase.ImportAsset(SpritePath, ImportAssetOptions.ForceUpdate);
            var ti = (TextureImporter)AssetImporter.GetAtPath(SpritePath);
            ti.textureType = TextureImporterType.Sprite;
            ti.spriteImportMode = SpriteImportMode.Single;
            ti.spritePixelsPerUnit = 32;
            ti.filterMode = FilterMode.Point;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            ti.mipmapEnabled = false;
            ti.npotScale = TextureImporterNPOTScale.None;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.alphaIsTransparency = false;
            ti.SaveAndReimport();
            Sprite sprite = AssetDatabase.LoadAssetAtPath<Sprite>(SpritePath);
            if (sprite == null) throw new InvalidOperationException("스프라이트를 불러오지 못했다: " + SpritePath);

            // 2) 씬
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var camGo = new GameObject("Main Camera");
            camGo.tag = "MainCamera";
            camGo.transform.position = new Vector3(0f, 0f, -10f);
            var cam = camGo.AddComponent<Camera>();
            cam.orthographic = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color32(0x2a, 0x1a, 0x22, 255);      // palette.json ink.eye: 프레임 밖을 구분하는 색
            cam.nearClipPlane = 0.3f;
            cam.farClipPlane = 20f;

            // 3) Pixel Perfect Camera (GDD 18.1 T1 / Unity 6.3 URP 문서 설정)
            var ppc = camGo.AddComponent<PixelPerfectCamera>();
            ppc.assetsPPU = 32;
            ppc.refResolutionX = 270;
            ppc.refResolutionY = 480;
            ppc.cropFrame = PixelPerfectCamera.CropFrame.None;
            ppc.gridSnapping = PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;

            var frameGo = new GameObject("T1_TestFrame");
            frameGo.transform.position = Vector3.zero;                      // 270x480 PPU32 = 8.4375 x 15 유닛, 가운데 피벗
            frameGo.AddComponent<SpriteRenderer>().sprite = sprite;

            var overlayGo = new GameObject("T1_DebugOverlay");
            overlayGo.AddComponent<T1DebugOverlay>();

            EditorSceneManager.SaveScene(scene, ScenePath);
            AssetDatabase.SaveAssets();

            Debug.Log("[T1SceneBuilder] 씬 저장: " + ScenePath);
            Debug.Log("[T1SceneBuilder] PPC 확인: PPU=" + ppc.assetsPPU + " ref=" + ppc.refResolutionX + "x" + ppc.refResolutionY
                      + " crop=" + ppc.cropFrame + " snapping=" + ppc.gridSnapping);
            Debug.Log("[T1SceneBuilder] 스프라이트 임포트: filter=" + ti.filterMode + " compression=" + ti.textureCompression
                      + " mip=" + ti.mipmapEnabled + " PPU=" + ti.spritePixelsPerUnit + " mode=" + ti.spriteImportMode);
        }
    }
}
