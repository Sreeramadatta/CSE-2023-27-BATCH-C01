"""Run acquisition stages sequentially, or rebuild offline by default."""
import argparse
import runpy
import warnings

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Fetch uncached pilot sources")
    args = parser.parse_args()
    warnings.simplefilter("error", FutureWarning)
    if args.online:
        for stage in ("discover", "download", "results", "annual", "offers", "supplement", "sources"):
            runpy.run_module(stage, run_name="__main__")
    for stage in ("acquire", "market", "review"):
        runpy.run_module(stage, run_name="__main__")
