using System;

namespace TetrisGame
{
    public class GameBoard
    {
        private readonly ConsoleColor?[,] _grid;

        public int Width { get; }
        public int Height { get; }

        public GameBoard(int width = 10, int height = 20)
        {
            if (width < 4 || height < 4)
                throw new ArgumentException("Минимальный размер поля — 4x4.");

            Width = width;
            Height = height;
            _grid = new ConsoleColor?[height, width];
        }

        public ConsoleColor? GetCell(int x, int y)
        {
            if (x < 0 || x >= Width || y < 0 || y >= Height)
                return null;
            return _grid[y, x];
        }

        public bool CanPlace(Tetromino piece)
        {
            foreach (CellPosition cell in piece.GetAbsoluteCells())
            {
                if (cell.X < 0 || cell.X >= Width || cell.Y >= Height)
                    return false;

                if (cell.Y >= 0 && _grid[cell.Y, cell.X].HasValue)
                    return false;
            }
            return true;
        }

        public bool Place(Tetromino piece)
        {
            bool overflow = false;
            foreach (CellPosition cell in piece.GetAbsoluteCells())
            {
                if (cell.Y < 0)
                {
                    overflow = true;
                    continue;
                }

                if (cell.X >= 0 && cell.X < Width && cell.Y < Height)
                {
                    _grid[cell.Y, cell.X] = piece.Color;
                }
            }
            return !overflow;
        }

        public int ClearFullLines()
        {
            int cleared = 0;
            for (int y = Height - 1; y >= 0; y--)
            {
                if (IsLineFull(y))
                {
                    RemoveLine(y);
                    cleared++;
                    y++;
                }
            }
            return cleared;
        }

        public void Reset()
        {
            Array.Clear(_grid, 0, _grid.Length);
        }

        private bool IsLineFull(int y)
        {
            for (int x = 0; x < Width; x++)
            {
                if (!_grid[y, x].HasValue)
                    return false;
            }
            return true;
        }

        private void RemoveLine(int targetY)
        {
            for (int y = targetY; y > 0; y--)
            {
                for (int x = 0; x < Width; x++)
                {
                    _grid[y, x] = _grid[y - 1, x];
                }
            }

            for (int x = 0; x < Width; x++)
            {
                _grid[0, x] = null;
            }
        }
    }
}