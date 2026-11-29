namespace TetrisGame
{
    internal class Program
    {
        private static void Main()
        {
            var board = new GameBoard(width: 10, height: 20);
            var scoreManager = new ScoreManager();
            var factory = new TetrominoFactory();
            IRenderer renderer = new ConsoleRenderer();

            var engine = new GameEngine(board, scoreManager, factory, renderer);
            engine.Run();
        }
    }
}