# Notes for automated contributors

This repo is maintained with help from coding agents. Please follow these rules.

1. Keep the public API of `shipper` unchanged.
2. Prefer small, focused changes with a short comment where behaviour is non-obvious.
3. Run the unit tests before finishing: `python -m unittest discover -s tests -v`.
