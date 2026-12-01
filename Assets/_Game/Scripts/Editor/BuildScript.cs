using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace MochiRong.EditorTools
{
    /// <summary>
    /// Android 빌드 진입점 (GDD 17.2, 18.1). 명령줄에서 -executeMethod로 부른다.
    ///   Unity.exe -batchmode -quit -projectPath . -buildTarget Android
    ///             -executeMethod MochiRong.EditorTools.BuildScript.BuildAndroid -logFile -
    /// 동작 원리:
    ///  - 기본은 개발 빌드 APK다. AAB(Google Play용, 개발 빌드 아님)는 환경 변수 MOCHIRONG_BUILD_AAB=1 또는 명령줄 인자 -aab.
    ///  - 키스토어 경로·비밀번호·별칭·별칭 비밀번호는 환경 변수로만 받는다 (파일에도 로그에도 쓰지 않는다).
    ///      MOCHIRONG_KEYSTORE_PATH, MOCHIRONG_KEYSTORE_PASS, MOCHIRONG_KEYALIAS_NAME, MOCHIRONG_KEYALIAS_PASS
    ///  - 선택 환경 변수: MOCHIRONG_BUILD_OUTPUT(출력 파일 경로), MOCHIRONG_BUILD_DRYRUN=1(빌드 없이 점검만).
    ///  - 씬 목록은 Build Settings에서 켜져 있는 씬을 그대로 쓴다.
    ///  - 종료 코드: 성공 0, 실패(환경 변수 없음·키스토어 파일 없음·씬 없음·빌드 실패·예외) 1.
    ///  - 빌드가 끝나면 키스토어 관련 PlayerSettings를 원래 값으로 되돌려, 키스토어 경로가 ProjectSettings에 남지 않게 한다.
    /// </summary>
    public static class BuildScript
    {
        private const string EnvKeystorePath = "MOCHIRONG_KEYSTORE_PATH";
        private const string EnvKeystorePass = "MOCHIRONG_KEYSTORE_PASS";
        private const string EnvAliasName = "MOCHIRONG_KEYALIAS_NAME";
        private const string EnvAliasPass = "MOCHIRONG_KEYALIAS_PASS";
        private const string EnvAab = "MOCHIRONG_BUILD_AAB";
        private const string EnvOutput = "MOCHIRONG_BUILD_OUTPUT";
        private const string EnvDryRun = "MOCHIRONG_BUILD_DRYRUN";

        /// <summary>-executeMethod 대상. 결과에 따라 EditorApplication.Exit(0 또는 1)로 끝낸다.</summary>
        public static void BuildAndroid()
        {
            int code;
            try
            {
                code = Run();
            }
            catch (Exception e)
            {
                // 예외 메시지에는 비밀번호가 들어갈 일이 없다 (값을 어디에도 문자열로 만들지 않는다)
                Debug.LogError("[BuildAndroid] 예외로 실패: " + e.GetType().Name + ": " + e.Message);
                code = 1;
            }
            Debug.Log("[BuildAndroid] 종료 코드 " + code);
            EditorApplication.Exit(code);
        }

        private static int Run()
        {
            // 1) 활성 빌드 대상이 Android여야 한다 (-buildTarget Android가 명령줄에 있어야 함)
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android)
            {
                Debug.LogError("[BuildAndroid] 활성 빌드 대상이 Android가 아니다 (" + EditorUserBuildSettings.activeBuildTarget
                               + "). 명령줄에 -buildTarget Android를 넣어라.");
                return 1;
            }

            // 2) 키스토어 환경 변수 4개: 없으면 이름만 나열하고 종료 (값은 절대 출력하지 않는다)
            string[] required = { EnvKeystorePath, EnvKeystorePass, EnvAliasName, EnvAliasPass };
            List<string> missing = required.Where(n => string.IsNullOrEmpty(Environment.GetEnvironmentVariable(n))).ToList();
            if (missing.Count > 0)
            {
                Debug.LogError("[BuildAndroid] 환경 변수가 없다: " + string.Join(", ", missing)
                               + ". 키스토어 설정은 환경 변수로만 받는다.");
                return 1;
            }
            string keystorePath = Environment.GetEnvironmentVariable(EnvKeystorePath);
            if (!File.Exists(keystorePath))
            {
                Debug.LogError("[BuildAndroid] 키스토어 파일이 없다: " + EnvKeystorePath + "가 가리키는 경로를 확인해라.");
                return 1;
            }

            // 3) 형식: 기본 개발 빌드 APK, AAB는 옵션 (AAB는 개발 빌드가 아니다: Google Play 업로드 규칙)
            bool aab = Environment.GetEnvironmentVariable(EnvAab) == "1" || Environment.GetCommandLineArgs().Contains("-aab");
            bool dryRun = Environment.GetEnvironmentVariable(EnvDryRun) == "1";

            // 4) 씬: Build Settings에서 켜져 있는 것
            string[] scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            if (scenes.Length == 0)
            {
                Debug.LogError("[BuildAndroid] Build Settings에 켜진 씬이 없다.");
                return 1;
            }

            // 5) 출력 경로: 프로젝트 루트 기준 Builds/Android/ (Builds/는 .gitignore)
            string projectRoot = Directory.GetParent(Application.dataPath).FullName;
            string output = Environment.GetEnvironmentVariable(EnvOutput);
            if (string.IsNullOrEmpty(output))
                output = Path.Combine(projectRoot, "Builds", "Android", aab ? "MochiRong.aab" : "MochiRong-dev.apk");
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output)));

            Debug.Log("[BuildAndroid] 형식=" + (aab ? "AAB(릴리스)" : "APK(개발 빌드)") + ", 씬 " + scenes.Length + "개: "
                      + string.Join(", ", scenes) + ", 출력=" + output + ", 환경 변수 4개 모두 설정됨");

            // 6) 키스토어 관련 설정을 적용하고, 끝나면 반드시 원래 값으로 되돌린다
            bool prevCustom = PlayerSettings.Android.useCustomKeystore;
            string prevName = PlayerSettings.Android.keystoreName;
            string prevPass = PlayerSettings.Android.keystorePass;
            string prevAlias = PlayerSettings.Android.keyaliasName;
            string prevAliasPass = PlayerSettings.Android.keyaliasPass;
            bool prevAab = EditorUserBuildSettings.buildAppBundle;
            try
            {
                PlayerSettings.Android.useCustomKeystore = true;
                PlayerSettings.Android.keystoreName = keystorePath;
                PlayerSettings.Android.keystorePass = Environment.GetEnvironmentVariable(EnvKeystorePass);
                PlayerSettings.Android.keyaliasName = Environment.GetEnvironmentVariable(EnvAliasName);
                PlayerSettings.Android.keyaliasPass = Environment.GetEnvironmentVariable(EnvAliasPass);
                EditorUserBuildSettings.buildAppBundle = aab;

                if (dryRun)
                {
                    Debug.Log("[BuildAndroid] DRYRUN: 점검만 하고 빌드는 하지 않는다.");
                    return 0;
                }

                var options = new BuildPlayerOptions
                {
                    scenes = scenes,
                    locationPathName = output,
                    target = BuildTarget.Android,
                    targetGroup = BuildTargetGroup.Android,
                    options = aab ? BuildOptions.None : BuildOptions.Development,
                };

                BuildReport report = BuildPipeline.BuildPlayer(options);
                BuildSummary summary = report.summary;
                Debug.Log("[BuildAndroid] 결과=" + summary.result + ", 크기=" + summary.totalSize + " 바이트, 소요=" + summary.totalTime);
                return summary.result == BuildResult.Succeeded ? 0 : 1;
            }
            finally
            {
                PlayerSettings.Android.useCustomKeystore = prevCustom;
                // 원래 비어 있었으면 null로 되돌린다 (빈 문자열을 넣으면 Unity가 '{inproject}: '를 ProjectSettings에 남긴다)
                PlayerSettings.Android.keystoreName = string.IsNullOrEmpty(prevName) ? null : prevName;
                PlayerSettings.Android.keystorePass = prevPass;
                PlayerSettings.Android.keyaliasName = prevAlias;
                PlayerSettings.Android.keyaliasPass = prevAliasPass;
                EditorUserBuildSettings.buildAppBundle = prevAab;

                // 이름 설정자는 빈 값이어도 ProjectSettings에 '{inproject}: '를 남긴다. 원래 비어 있었다면 직렬화 속성을 직접 비운다.
                // (Unsupported API라 Unity 버전을 올릴 때 다시 확인한다. 실패해도 빌드 결과에는 영향이 없다.)
                if (string.IsNullOrEmpty(prevName))
                {
                    try
                    {
                        var so = new SerializedObject(Unsupported.GetSerializedAssetInterfaceSingleton("PlayerSettings"));
                        SerializedProperty prop = so.FindProperty("AndroidKeystoreName");
                        if (prop != null)
                        {
                            prop.stringValue = string.Empty;
                            so.ApplyModifiedPropertiesWithoutUndo();
                        }
                    }
                    catch (Exception e)
                    {
                        Debug.LogWarning("[BuildAndroid] 키스토어 이름 복원 보정 실패: " + e.GetType().Name);
                    }
                }
            }
        }
    }
}
