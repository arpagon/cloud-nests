import argparse


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "command", choices=["shortlist", "solve", "simulate", "compare", "render", "preflight"]
    )
    p.add_argument("--stage", choices=["verify", "explore", "main", "sensitivity"])
    args = p.parse_args()
    if args.command == "shortlist":
        from .prototypes import run

        run()
    elif args.command == "solve":
        from .search import solve

        solve()
    elif args.command == "simulate":
        from .runner import run

        run(args.stage)
    elif args.command == "compare":
        from .analysis import compare

        compare()
    elif args.command == "render":
        from .render import render

        render()
    elif args.command == "preflight":
        from .preflight import check

        check()


if __name__ == "__main__":
    main()
