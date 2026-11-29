using System;

namespace TetrisGame
{
    public class ITetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.Cyan;

        public ITetromino() : base(new int[,]
        {
            { 0, 0, 0, 0 },
            { 1, 1, 1, 1 },
            { 0, 0, 0, 0 },
            { 0, 0, 0, 0 }
        })
        { }

        public override Tetromino Clone()
        {
            var copy = new ITetromino();
            CopyStateTo(copy);
            return copy;
        }
    }

    public class OTetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.Yellow;

        public OTetromino() : base(new int[,]
        {
            { 1, 1 },
            { 1, 1 }
        })
        { }

        public override void Rotate()
        {
        }

        public override Tetromino Clone()
        {
            var copy = new OTetromino();
            CopyStateTo(copy);
            return copy;
        }
    }

    public class TTetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.Magenta;

        public TTetromino() : base(new int[,]
        {
            { 0, 1, 0 },
            { 1, 1, 1 },
            { 0, 0, 0 }
        })
        { }

        public override Tetromino Clone()
        {
            var copy = new TTetromino();
            CopyStateTo(copy);
            return copy;
        }
    }

    public class STetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.Green;

        public STetromino() : base(new int[,]
        {
            { 0, 1, 1 },
            { 1, 1, 0 },
            { 0, 0, 0 }
        })
        { }

        public override Tetromino Clone()
        {
            var copy = new STetromino();
            CopyStateTo(copy);
            return copy;
        }
    }

    public class ZTetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.Red;

        public ZTetromino() : base(new int[,]
        {
            { 1, 1, 0 },
            { 0, 1, 1 },
            { 0, 0, 0 }
        })
        { }

        public override Tetromino Clone()
        {
            var copy = new ZTetromino();
            CopyStateTo(copy);
            return copy;
        }
    }

    public class JTetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.Blue;

        public JTetromino() : base(new int[,]
        {
            { 1, 0, 0 },
            { 1, 1, 1 },
            { 0, 0, 0 }
        })
        { }

        public override Tetromino Clone()
        {
            var copy = new JTetromino();
            CopyStateTo(copy);
            return copy;
        }
    }

    public class LTetromino : Tetromino
    {
        public override ConsoleColor Color => ConsoleColor.DarkYellow;

        public LTetromino() : base(new int[,]
        {
            { 0, 0, 1 },
            { 1, 1, 1 },
            { 0, 0, 0 }
        })
        { }

        public override Tetromino Clone()
        {
            var copy = new LTetromino();
            CopyStateTo(copy);
            return copy;
        }
    }
}