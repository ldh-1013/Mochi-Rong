using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using UnityEngine;

namespace MochiRong.Tests.EditMode.Economy
{
    /// <summary>
    /// 레벨별 필요 EXP 표(GDD 7.1)가 정본 데이터와 같은지 확인하는 첫 샘플 테스트.
    /// 동작 원리: Assets/_Game/Data/level_table.csv를 읽어 Lv→exp_to_next 사전을 만들고 기대값과 비교한다.
    /// </summary>
    public class LevelTableTests
    {
        // 데이터 파일 검증용 예외: 단위 테스트는 보통 파일 시스템에 의존하지 않지만(test-standards),
        // GDD 7.1이 이 CSV를 정본 데이터로 정했고 게임 코드가 아직 없어서 파일 자체를 검증한다.
        private const string CsvPath = "_Game/Data/level_table.csv";

        /// <summary>CSV를 읽어 레벨 → 다음 레벨까지 필요 EXP 사전으로 만든다. '#' 줄과 빈 줄, 머리글은 건너뛴다.</summary>
        private static Dictionary<int, long> LoadExpToNext()
        {
            string path = Path.Combine(Application.dataPath, CsvPath);
            Assert.IsTrue(File.Exists(path), "level_table.csv가 없다: " + path);

            var table = new Dictionary<int, long>();
            foreach (string line in File.ReadAllLines(path))
            {
                if (string.IsNullOrWhiteSpace(line) || line.StartsWith("#") || line.StartsWith("Lv,")) continue;
                string[] cells = line.Split(',');                    // Lv, exp_to_next, cumulative_exp, stage
                table[int.Parse(cells[0])] = long.Parse(cells[1]);
            }
            return table;
        }

        [Test]
        public void Levels1To5_ExpToNextMatchesGdd()
        {
            // Arrange: GDD 7.1이 정한 Lv1~5 값 (초반 바닥값 26/30/34/38/42)
            long[] expected = { 26, 30, 34, 38, 42 };

            // Act
            Dictionary<int, long> table = LoadExpToNext();

            // Assert
            for (int i = 0; i < expected.Length; i++)
            {
                int level = i + 1;
                Assert.IsTrue(table.ContainsKey(level), "Lv" + level + " 행이 없다");
                Assert.AreEqual(expected[i], table[level], "Lv" + level + " exp_to_next");
            }
        }
    }
}
