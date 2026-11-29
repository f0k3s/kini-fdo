using System;
using System.Diagnostics;
using System.Threading;

namespace TetrisGame
{
    public class GameEngine
    {
        private readonly GameBoard _board;
        private readonly ScoreManager _scoreManager;
        private readonly TetrominoFactory _factory;
        private readonly IRenderer _renderer;

        private Tetromino _currentPiece = null!;
        private Tetromino _nextPiece = null!;
        private bool _isGameOver;
        private bool _isPaused;
        private bool _exitRequested;

        public GameEngine(
            GameBoard board,
            ScoreManager scoreManager,
            TetrominoFactory factory,
            IRenderer renderer)
        {
            _board = board;
            _scoreManager = scoreManager;
            _factory = factory;
            _renderer = renderer;
        }

        public void Run()
        {
            _renderer.Initialize();

            while (!_exitRequested)
            {
                StartNewGame();
                GameLoop();

                if (_exitRequested)
                    break;

                _renderer.RenderGameOver(_scoreManager);
                WaitForRestartOrExit();
            }
        }

        private void StartNewGame()
        {
            _board.Reset();
            _scoreManager.Reset();
            _isGameOver = false;
            _isPaused = false;
            _nextPiece = _factory.CreateRandom();
            SpawnNextPiece();
            Console.Clear();
        }

        private void GameLoop()
        {
            var stopwatch = Stopwatch.StartNew();
            long lastDropTime = 0;

            while (!_isGameOver && !_exitRequested)
            {
                HandleInput();

                if (!_isPaused && stopwatch.ElapsedMilliseconds - lastDropTime >= _scoreManager.DropIntervalMs)
                {
                    StepDown();
                    lastDropTime = stopwatch.ElapsedMilliseconds;
                }

                _renderer.Render(_board, _currentPiece, _nextPiece, _scoreManager, _isPaused);
                Thread.Sleep(25);
            }
        }

        private void HandleInput()
        {
            while (Console.KeyAvailable)
            {
                ConsoleKey key = Console.ReadKey(intercept: true).Key;

                if (key == ConsoleKey.Escape)
                {
                    _exitRequested = true;
                    return;
                }

                if (key == ConsoleKey.P)
                {
                    _isPaused = !_isPaused;
                    continue;
                }

                if (_isPaused)
                    continue;

                switch (key)
                {
                    case ConsoleKey.LeftArrow:
                    case ConsoleKey.A:
                        TryMove(-1, 0);
                        break;

                    case ConsoleKey.RightArrow:
                    case ConsoleKey.D:
                        TryMove(1, 0);
                        break;

                    case ConsoleKey.DownArrow:
                    case ConsoleKey.S:
                        if (TryMove(0, 1))
                            _scoreManager.AddDropPoints(1);
                        break;

                    case ConsoleKey.UpArrow:
                    case ConsoleKey.W:
                        TryRotate();
                        break;

                    case ConsoleKey.Spacebar:
                        HardDrop();
                        break;
                }
            }
        }

        private bool TryMove(int dx, int dy)
        {
            Tetromino candidate = _currentPiece.Clone();
            candidate.Move(dx, dy);

            if (_board.CanPlace(candidate))
            {
                _currentPiece = candidate;
                return true;
            }
            return false;
        }

        private void TryRotate()
        {
            Tetromino candidate = _currentPiece.Clone();
            candidate.Rotate();

            int[] offsets = { 0, -1, 1, -2, 2 };
            foreach (int offset in offsets)
            {
                Tetromino shifted = candidate.Clone();
                shifted.Move(offset, 0);
                if (_board.CanPlace(shifted))
                {
                    _currentPiece = shifted;
                    return;
                }
            }
        }

        private void HardDrop()
        {
            int dropped = 0;
            while (TryMove(0, 1))
            {
                dropped++;
            }
            _scoreManager.AddDropPoints(dropped * 2);
            LockCurrentPiece();
        }

        private void StepDown()
        {
            if (!TryMove(0, 1))
            {
                LockCurrentPiece();
            }
        }

        private void LockCurrentPiece()
        {
            if (!_board.Place(_currentPiece))
            {
                _isGameOver = true;
                return;
            }

            int cleared = _board.ClearFullLines();
            _scoreManager.AddLines(cleared);
            SpawnNextPiece();
        }

        private void SpawnNextPiece()
        {
            _currentPiece = _nextPiece;
            _currentPiece.X = (_board.Width - _currentPiece.Size) / 2;
            _currentPiece.Y = 0;

            _nextPiece = _factory.CreateRandom();

            if (!_board.CanPlace(_currentPiece))
            {
                _isGameOver = true;
            }
        }

        private void WaitForRestartOrExit()
        {
            while (true)
            {
                ConsoleKey key = Console.ReadKey(intercept: true).Key;
                if (key == ConsoleKey.R)
                    return;
                if (key == ConsoleKey.Escape)
                {
                    _exitRequested = true;
                    return;
                }
            }
        }
    }
}