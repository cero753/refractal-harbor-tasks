# Size strings

Rotation and upload limits in `config/shipper.toml` are written as size strings and parsed by `shipper.units.parse_size`.

| Form | Meaning |
|---|---|
| `512`, `512B` | bytes |
| `kB` / `KB`, `MB`, `GB`, `TB` | decimal: 1000, 1000², 1000³, 1000⁴ |
| `KiB`, `MiB`, `GiB`, `TiB` | binary: 1024, 1024², 1024³, 1024⁴ |

- Unit matching is case-insensitive (`10mb`, `10MB`, `10Mb` are the same).
- Whitespace is allowed around the string and between number and unit (`" 1.5 GiB "`).
- Fractional numbers are allowed; the result is rounded down to whole bytes (`1.5KiB` = 1536, `0.0015kB` = 1).
- Empty strings, negative numbers and unknown units raise `ValueError`.

`should_rotate(current_bytes, limit)` returns True once the file has **reached** the limit (current size >= limit).
