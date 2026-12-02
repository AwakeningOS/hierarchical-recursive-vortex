"""CLI entry point to advance and checkpoint a closed HRV v2.1 universe."""
import argparse

from .checkpoint import load, save
from .world import ARMS, World


def main():
    parser = argparse.ArgumentParser(description="Advance a closed HRV v2.1 universe to an absolute tick.")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--until", type=int, required=True)
    parser.add_argument("--resume")
    parser.add_argument("--checkpoint", required=True)
    args = parser.parse_args()
    if args.resume:
        w = load(args.resume)
        if (args.arm is not None and args.arm != w.arm) or (args.seed is not None and args.seed != w.seed):
            parser.error("seed and treatment must match the checkpoint")
    else:
        w = World(0 if args.seed is None else args.seed, args.arm or "full_v2_1")
    w.run(args.until)
    print(save(w, args.checkpoint))


if __name__ == "__main__":
    main()
