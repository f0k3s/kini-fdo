using System;
using System.Collections.Generic;
using System.Text;

namespace TetrisGame
{
    public interface IRenderer
    {
        void Initialize();
        void Render(GameBoard board, Tetromino currentPiece, Tetromino nextPiece, ScoreManager score, bool isPaused);
        void RenderGameOver(ScoreManager score);
    }

    public class ConsoleRenderer : IRenderer
    {
        private int _lastWindowWidth = -1;
        private int _lastWindowHeight = -1;
        private int _lastStartX;
        private int _lastBottomY;

        public void Initialize()
        {
            Console.OutputEncoding = Encoding.UTF8;
            Console.CursorVisible = false;
            Console.Clear();
        }

        public void Render(GameBoard board, Tetromino currentPiece, Tetromino nextPiece, ScoreManager score, bool isPaused)
        {
            int winW = Console.WindowWidth;
            int winH = Console.WindowHeight;

            if (winW != _lastWindowWidth || winH != _lastWindowHeight)
            {
                _lastWindowWidth = winW;
                _lastWindowHeight = winH;
                Console.Clear();
                Console.CursorVisible = false;
            }

            bool largeMode = winH >= 44 && winW >= 74;
            int cellW = largeMode ? 4 : 2;
            int cellH = largeMode ? 2 : 1;

            int boardVisualWidth = board.Width * cellW + 2;
            int sidePanelWidth = 24;
            int totalWidth = boardVisualWidth + 3 + sidePanelWidth;
            int totalHeight = board.Height * cellH + 2;

            // Предупреждение о маленьком окне
            if (winW <= totalWidth || winH <= totalHeight)
            {
                Console.SetCursorPosition(0, 0);
                Console.ForegroundColor = ConsoleColor.Yellow;
                Console.Write($"Увеличьте окно (нужно {totalWidth + 1}x{totalHeight + 1})");
                Console.ResetColor();
                return;
            }

            // Чтобы тетрис был по центру окна
            int startX = (winW - totalWidth) / 2;
            int startY = (winH - totalHeight) / 2;
            _lastStartX = startX;
            _lastBottomY = startY + totalHeight;

            var activeCells = new Dictionary<(int x, int y), ConsoleColor>();
            foreach (CellPosition cell in currentPiece.GetAbsoluteCells())
            {
                activeCells[(cell.X, cell.Y)] = currentPiece.Color;
            }

            string filledBlock = new string('█', cellW);
            string emptyBlock = largeMode ? " ·  " : "· ";

            // Верхняя рамка
            Console.SetCursorPosition(startX, startY);
            Console.ForegroundColor = ConsoleColor.White;
            Console.Write("╔" + new string('═', board.Width * cellW) + "╗   ТЕТРИС");

            int totalRows = board.Height * cellH;
            for (int rowIdx = 0; rowIdx < totalRows; rowIdx++)
            {
                int y = rowIdx / cellH;
                Console.SetCursorPosition(startX, startY + 1 + rowIdx);

                Console.ForegroundColor = ConsoleColor.White;
                Console.Write("║");

                for (int x = 0; x < board.Width; x++)
                {
                    if (activeCells.TryGetValue((x, y), out ConsoleColor activeColor))
                    {
                        Console.ForegroundColor = activeColor;
                        Console.Write(filledBlock);
                    }
                    else
                    {
                        ConsoleColor? fixedColor = board.GetCell(x, y);
                        if (fixedColor.HasValue)
                        {
                            Console.ForegroundColor = fixedColor.Value;
                            Console.Write(filledBlock);
                        }
                        else
                        {
                            Console.ForegroundColor = ConsoleColor.DarkGray;
                            Console.Write(emptyBlock);
                        }
                    }
                }

                Console.ForegroundColor = ConsoleColor.White;
                Console.Write("║   ");
                DrawSidePanelLine(rowIdx, nextPiece, score, isPaused);
            }

            // Нижняя рамка
            Console.SetCursorPosition(startX, startY + 1 + totalRows);
            Console.ForegroundColor = ConsoleColor.White;
            Console.Write("╚" + new string('═', board.Width * cellW) + "╝");
            Console.ResetColor();
        }

        private void DrawSidePanelLine(int row, Tetromino nextPiece, ScoreManager score, bool isPaused)
        {
            switch (row)
            {
                case 0:
                    Console.Write($"Счёт:    {score.Score,-12}");
                    break;
                case 1:
                    Console.Write($"Линии:   {score.LinesCleared,-12}");
                    break;
                case 2:
                    Console.Write($"Уровень: {score.Level,-12}");
                    break;
                case 4:
                    Console.Write("Следующая:          ");
                    break;
                case 5:
                case 6:
                case 7:
                case 8:
                    int localY = row - 5;
                    for (int localX = 0; localX < 4; localX++)
                    {
                        if (nextPiece.ContainsLocalCell(localX, localY))
                        {
                            Console.ForegroundColor = nextPiece.Color;
                            Console.Write("██");
                        }
                        else
                        {
                            Console.Write("  ");
                        }
                    }
                    Console.ForegroundColor = ConsoleColor.White;
                    Console.Write("            ");
                    break;
                case 10:
                    Console.ForegroundColor = isPaused ? ConsoleColor.Yellow : ConsoleColor.Black;
                    Console.Write(isPaused ? "[ ПАУЗА ]           " : "                    ");
                    break;
                case 12:
                    Console.Write("Управление:         ");
                    break;
                case 13:
                    Console.Write("← → : влево/вправо  ");
                    break;
                case 14:
                    Console.Write("↑   : поворот       ");
                    break;
                case 15:
                    Console.Write("↓   : ускорить      ");
                    break;
                case 16:
                    Console.Write("Space: сброс        ");
                    break;
                case 17:
                    Console.Write("P   : пауза         ");
                    break;
                case 18:
                    Console.Write("Esc : выход         ");
                    break;
                default:
                    Console.Write("                    ");
                    break;
            }
        }

        public void RenderGameOver(ScoreManager score)
        {
            int y = Math.Min(_lastBottomY + 1, Math.Max(0, Console.WindowHeight - 4));
            Console.SetCursorPosition(_lastStartX, y);
            Console.ForegroundColor = ConsoleColor.Red;
            Console.Write("ИГРА ОКОНЧЕНА!");

            Console.SetCursorPosition(_lastStartX, y + 1);
            Console.ForegroundColor = ConsoleColor.White;
            Console.Write($"Итоговый счёт: {score.Score} | Линий: {score.LinesCleared}");

            Console.SetCursorPosition(_lastStartX, y + 2);
            Console.Write("Нажмите R для новой игры или Esc для выхода...");
            Console.ResetColor();
        }
    }
}