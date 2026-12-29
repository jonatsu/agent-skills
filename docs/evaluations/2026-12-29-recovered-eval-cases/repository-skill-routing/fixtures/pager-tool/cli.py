import argparse
import sys

from pager import pages


def main() -> None:
    parser = argparse.ArgumentParser(prog="pager")
    parser.add_argument("--size", type=int, default=20)
    args = parser.parse_args()
    for page in pages(sys.stdin.read().splitlines(), args.size):
        print("\n".join(page))
        print("--")


if __name__ == "__main__":
    main()
