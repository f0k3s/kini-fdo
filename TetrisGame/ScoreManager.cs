using System;

namespace TetrisGame
{
    public class ScoreManager
    {
        public int Score { get; private set; }
        public int LinesCleared { get; private set; }
        public int Level => (LinesCleared / 10) + 1;

        public int DropIntervalMs => Math.Max(100, 650 - (Level - 1) * 55);

        public void AddLines(int count)
        {
            if (count <= 0) return;

            int basePoints = count switch
            {
                1 => 100,
                2 => 300,
                3 => 500,
                4 => 800,
                _ => count * 200
            };

            Score += basePoints * Level;
            LinesCleared += count;
        }

        public void AddDropPoints(int cells)
        {
            if (cells > 0)
            {
                Score += cells;
            }
        }

        public void Reset()
        {
            Score = 0;
            LinesCleared = 0;
        }
    }
}