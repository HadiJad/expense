# Offline wheels

`install.sh` and `update.sh` try this directory first:

```bash
pip install --no-index --find-links wheels -r ../requirements.txt
```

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
