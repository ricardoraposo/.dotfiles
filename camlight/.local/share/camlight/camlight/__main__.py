import sys

if sys.argv[1:] == ["--watch"]:
    from .watch import run

    run()
else:
    from .app import main

    sys.exit(main())
