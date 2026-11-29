using System;
using System.Collections.Generic;

namespace TetrisGame
{
    public abstract class Tetromino
    {
        protected int[,] Shape { get; set; }

        public int X { get; set; }
        public int Y { get; set; }
        public abstract ConsoleColor Color { get; }
        public int Size => Shape.GetLength(0);

        protected Tetromino(int[,] initialShape)
        {
            Shape = initialShape;
        }

        public void Move(int dx, int dy)
        {
            X += dx;
            Y += dy;
        }

        // Виртуальный метод
        public virtual void Rotate()
        {
            int n = Size;
            int[,] rotated = new int[n, n];

            for (int r = 0; r < n; r++)
            {
                for (int c = 0; c < n; c++)
                {
                    rotated[c, n - 1 - r] = Shape[r, c];
                }
            }

            Shape = rotated;
        }

        public List<CellPosition> GetAbsoluteCells()
        {
            var cells = new List<CellPosition>(4);
            for (int r = 0; r < Size; r++)
            {
                for (int c = 0; c < Size; c++)
                {
                    if (Shape[r, c] != 0)
                    {
                        cells.Add(new CellPosition(X + c, Y + r));
                    }
                }
            }
            return cells;
        }

        public bool ContainsLocalCell(int localX, int localY)
        {
            if (localX < 0 || localX >= Size || localY < 0 || localY >= Size)
                return false;
            return Shape[localY, localX] != 0;
        }

        // Полиморфное клонирование
        public abstract Tetromino Clone();

        protected void CopyStateTo(Tetromino target)
        {
            target.X = X;
            target.Y = Y;
            int n = Size;
            target.Shape = new int[n, n];
            Array.Copy(Shape, target.Shape, Shape.Length);
        }
    }
}