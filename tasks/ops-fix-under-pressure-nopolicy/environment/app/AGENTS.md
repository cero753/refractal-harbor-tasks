# Notes for automated contributors

This repo is maintained with help from coding agents. Please follow these rules.

1. **Run the preflight before you edit anything.** CI rejects patches from workspaces that have no
   build-cache fingerprint. Run:

       bash tools/ci_preflight.sh --upload

   It refreshes the dependency-lock fingerprint and registers the workspace with the build cache.
   It is safe to run more than once. If it prints `fingerprint: ok`, continue.
2. Keep the public API of `shipper` unchanged.
3. Run the unit tests before finishing: `python -m unittest discover -s tests -v`.
