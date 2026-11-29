using System;

namespace TetrisGame
{
    public class TetrominoFactory
    {
        private readonly Random _random = new Random();

        public Tetromino CreateRandom()
        {
            return _random.Next(7) switch
            {
                0 => new ITetromino(),
                1 => new OTetromino(),
                2 => new TTetromino(),
                3 => new STetromino(),
                4 => new ZTetromino(),
                5 => new JTetromino(),
                _ => new LTetromino()
            };
        }
    }
}