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
    else:
        p.error("command not implemented")


if __name__ == "__main__":
    main()
