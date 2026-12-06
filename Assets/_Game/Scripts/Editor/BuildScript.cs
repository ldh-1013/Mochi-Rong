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
    ///  - 기본은 개발 빌드 APK이고, 이때는 Unity 기본 디버그 서명을 쓴다. 환경 변수가 필요 없다 (Play 업로드는 불가).
    ///  - 커스텀 키스토어 서명은 MOCHIRONG_USE_CUSTOM_KEYSTORE=1 이거나 AAB 빌드(MOCHIRONG_BUILD_AAB=1 또는 -aab)일 때만 쓴다.
    ///    이 경로에서는 환경 변수 4개를 모두 요구한다 (파일에도 로그에도 값을 쓰지 않는다).
    ///      MOCHIRONG_KEYSTORE_PATH, MOCHIRONG_KEYSTORE_PASS, MOCHIRONG_KEYALIAS_NAME, MOCHIRONG_KEYALIAS_PASS
    ///  - 4개 중 일부만 설정된 경우는 어느 경로에서든 에러로 끝낸다 (설정을 잘못 둔 채 디버그 서명으로 빌드되는 일을 막는다).
    ///  - AAB는 기본 디버그 서명으로 만들 수 없다 (환경 변수 4개가 있어야만 진행한다).
    ///  - 선택 환경 변수: MOCHIRONG_BUILD_OUTPUT(출력 파일 경로), MOCHIRONG_BUILD_DRYRUN=1(빌드 없이 점검만).
    ///    MOCHIRONG_BUILD_SCENES(세미콜론으로 구분한 씬 경로): 있으면 Build Settings 대신 이 씬들로 빌드한다. 기술 검증 빌드용이고, 없으면 기존 동작 그대로다.
    ///  - 씬 목록은 Build Settings에서 켜져 있는 씬을 그대로 쓴다.
    ///  - 종료 코드: 성공 0, 실패(환경 변수 없음·키스토어 파일 없음·씬 없음·빌드 실패·예외) 1.
    ///  - 빌드가 끝나면 서명 관련 PlayerSettings를 원래 값으로 되돌려, 키스토어 경로가 ProjectSettings에 남지 않게 한다.
    /// </summary>
    public static class BuildScript
    {
        private const string EnvKeystorePath = "MOCHIRONG_KEYSTORE_PATH";
        private const string EnvKeystorePass = "MOCHIRONG_KEYSTORE_PASS";
        private const string EnvAliasName = "MOCHIRONG_KEYALIAS_NAME";
        private const string EnvAliasPass = "MOCHIRONG_KEYALIAS_PASS";
        private const string EnvUseCustomKeystore = "MOCHIRONG_USE_CUSTOM_KEYSTORE";
        private const string EnvAab = "MOCHIRONG_BUILD_AAB";
        private const string EnvOutput = "MOCHIRONG_BUILD_OUTPUT";
        private const string EnvDryRun = "MOCHIRONG_BUILD_DRYRUN";
        private const string EnvScenes = "MOCHIRONG_BUILD_SCENES";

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

            // 2) 형식과 서명 경로 결정: AAB이거나 MOCHIRONG_USE_CUSTOM_KEYSTORE=1이면 커스텀 키스토어, 아니면 기본 디버그 서명
            bool aab = Environment.GetEnvironmentVariable(EnvAab) == "1" || Environment.GetCommandLineArgs().Contains("-aab");
            bool dryRun = Environment.GetEnvironmentVariable(EnvDryRun) == "1";
            bool useCustom = aab || Environment.GetEnvironmentVariable(EnvUseCustomKeystore) == "1";

            // 3) 키스토어 환경 변수 4개 점검: 이름만 다루고 값은 절대 출력하지 않는다
            string[] keystoreEnvNames = { EnvKeystorePath, EnvKeystorePass, EnvAliasName, EnvAliasPass };
            List<string> missing = keystoreEnvNames.Where(n => string.IsNullOrEmpty(Environment.GetEnvironmentVariable(n))).ToList();
            bool anySet = missing.Count < keystoreEnvNames.Length;

            if (useCustom && missing.Count > 0)
            {
                // 커스텀 서명 경로인데 환경 변수가 모자란다 (전부 없음도, 일부만 있음도 같은 에러)
                Debug.LogError("[BuildAndroid] 커스텀 키스토어 서명에 필요한 환경 변수가 없다: " + string.Join(", ", missing)
                               + ". (이유: " + (aab ? "AAB 빌드" : EnvUseCustomKeystore + "=1") + "). AAB는 기본 디버그 서명으로 만들 수 없다.");
                return 1;
            }
            if (!useCustom && anySet && missing.Count > 0)
            {
                // 기본 경로인데 키스토어 변수가 일부만 설정돼 있다: 설정 실수로 보고 멈춘다
                Debug.LogError("[BuildAndroid] 키스토어 환경 변수가 일부만 설정돼 있다. 없는 것: " + string.Join(", ", missing)
                               + ". 4개를 모두 설정하거나 모두 지워라.");
                return 1;
            }

            string keystorePath = null;
            if (useCustom)
            {
                keystorePath = Environment.GetEnvironmentVariable(EnvKeystorePath);
                if (!File.Exists(keystorePath))
                {
                    Debug.LogError("[BuildAndroid] 키스토어 파일이 없다: " + EnvKeystorePath + "가 가리키는 경로를 확인해라.");
                    return 1;
                }
            }

            // 4) 씬: 기본은 Build Settings에서 켜져 있는 것. MOCHIRONG_BUILD_SCENES가 있으면 그 목록(세미콜론 구분)으로 대신한다.
            string[] scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            string sceneOverride = Environment.GetEnvironmentVariable(EnvScenes);
            if (!string.IsNullOrEmpty(sceneOverride))
            {
                scenes = sceneOverride.Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries).Select(p => p.Trim()).ToArray();
                string[] missingScenes = scenes.Where(p => !File.Exists(p)).ToArray();
                if (missingScenes.Length > 0)
                {
                    // 없는 씬이 있으면 BuildPlayer 호출 전에 실패한다 (경로만 출력)
                    Debug.LogError("[BuildAndroid] " + EnvScenes + "의 씬 파일이 없다: " + string.Join(", ", missingScenes));
                    return 1;
                }
                Debug.Log("[BuildAndroid] " + EnvScenes + "로 씬 목록을 바꿨다 (Build Settings 무시).");
            }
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
                      + string.Join(", ", scenes) + ", 출력=" + output);
            if (useCustom)
                Debug.Log("[BuildAndroid] 커스텀 키스토어 서명 사용, 환경 변수 4개 모두 설정됨");
            else
            {
                Debug.Log("[BuildAndroid] 기본 디버그 서명 사용, Play 업로드 불가");
                if (anySet)
                    Debug.Log("[BuildAndroid] 키스토어 환경 변수 4개가 설정돼 있지만 " + EnvUseCustomKeystore + "=1이 아니므로 쓰지 않는다.");
            }

            // 6) 서명 설정을 적용하고, 끝나면 반드시 원래 값으로 되돌린다
            //    - 기본 경로: useCustomKeystore만 false로 둔다 (이전 빌드·에디터 설정에서 남은 true가 새지 않게). 키스토어 값은 건드리지 않는다.
            //    - 커스텀 경로: 키스토어 4개 값과 useCustomKeystore를 적용하고, 끝나면 모두 복원한다.
            bool prevCustom = PlayerSettings.Android.useCustomKeystore;
            string prevName = null, prevPass = null, prevAlias = null, prevAliasPass = null;
            if (useCustom)
            {
                prevName = PlayerSettings.Android.keystoreName;
                prevPass = PlayerSettings.Android.keystorePass;
                prevAlias = PlayerSettings.Android.keyaliasName;
                prevAliasPass = PlayerSettings.Android.keyaliasPass;
            }
            bool prevAab = EditorUserBuildSettings.buildAppBundle;
            try
            {
                if (useCustom)
                {
                    PlayerSettings.Android.useCustomKeystore = true;
                    PlayerSettings.Android.keystoreName = keystorePath;
                    PlayerSettings.Android.keystorePass = Environment.GetEnvironmentVariable(EnvKeystorePass);
                    PlayerSettings.Android.keyaliasName = Environment.GetEnvironmentVariable(EnvAliasName);
                    PlayerSettings.Android.keyaliasPass = Environment.GetEnvironmentVariable(EnvAliasPass);
                }
                else
                {
                    PlayerSettings.Android.useCustomKeystore = false;
                }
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

                // 키스토어 값 복원은 커스텀 경로에서만 한다 (기본 경로에서는 건드리지 않았다)
                if (useCustom)
                {
                    // 원래 비어 있었으면 null로 되돌린다 (빈 문자열을 넣으면 Unity가 '{inproject}: '를 ProjectSettings에 남긴다)
                    PlayerSettings.Android.keystoreName = string.IsNullOrEmpty(prevName) ? null : prevName;
                    PlayerSettings.Android.keystorePass = prevPass;
                    PlayerSettings.Android.keyaliasName = prevAlias;
                    PlayerSettings.Android.keyaliasPass = prevAliasPass;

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
                EditorUserBuildSettings.buildAppBundle = prevAab;
            }
        }
    }
}
