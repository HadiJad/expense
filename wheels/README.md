# Offline wheels

`install.sh` and `update.sh` try this directory first:

```bash
pip install --no-index --find-links wheels -r ../requirements.txt
```

## Included set

The repository ships a complete runtime set for **CPython 3.14 on x86_64
Linux** (`manylinux_2_27` / `manylinux_2_28`):

| Package | Version |
|---|---|
| Django | 5.2.19 |
| asgiref | 3.13.0 |
| sqlparse | 0.6.1 |
| jdatetime | 6.1.1 |
| jalali-core | 1.0.0 |
| Pillow | 11.3.0 (cp314, x86_64) |
| pytesseract | 0.3.13 |
| packaging | 26.3 |
| gunicorn | 23.0.0 |
| whitenoise | 6.12.0 |
| tzdata | 2026.6 |

If the target server uses another Python version, OS or CPU architecture,
rebuild the set. Wheels are platform-specific; a `cp314` Pillow wheel cannot
be installed on Python 3.12.

## Rebuilding

Build wheels on a machine with the same OS, CPU architecture and Python
version as the target server:

```bash
bash ../scripts/build_wheels.sh
```

For a different architecture, download into a subdirectory with a platform
tag, for example:

```bash
python3 -m pip download -r ../requirements.txt -d aarch64 \
  --only-binary=:all: --platform manylinux2014_aarch64 \
  --python-version 3.12 --implementation cp --abi cp312
```

Every subdirectory is added as a `--find-links` source automatically.
