# Yardmaster

Yardmaster is a release management tool for Flatcar Container Linux. It automates release orchestration across multiple channels (Alpha, Beta, Stable, LTS) and provides commands to prepare, validate, and tag releases.

## Requirements

- Python 3.9+ (project currently uses 3.13 in local env)
- `uv` for environment and dependency management (recommended)

## Install (from source)

```bash
uv venv .venv
source .venv/bin/activate
uv pip install -e .
```

## Initialize configuration

Yardmaster expects a `.yardmaster.yaml` file in the current working directory by default.

```bash
yardmaster init
```

This creates a template config you can edit. You can also supply a custom path with `-c`.

```bash
yardmaster -c /path/to/config.yaml status
```

### Required environment variables

The default config template references these env vars:

- `JENKINS_USER` and `JENKINS_TOKEN` for Jenkins
- `GPG_KEY_ID` if GPG signing is enabled

Export them before running release commands.

## Common usage

### Release

Release one or more channels, each as `CHANNEL:VERSION`:

```bash
yardmaster release alpha:3800.0.0 --dry-run
```

Useful options:

- `--dry-run`: show actions without executing them
- `--force`: force tag creation if it already exists
- `--skip-jenkins`: skip triggering Jenkins builds
- `-v`: verbose logging

### Retag

Retag a release with optional repo refs:

```bash
yardmaster retag alpha:3800.0.0 --force \
  --scripts-ref <commit> \
  --overlay-ref <commit> \
  --portage-ref <commit>
```

### Status

View configured channels and release URLs:

```bash
yardmaster status
```

Options:

- `--show-sdk`: include SDK detection (heuristic)
- `--json`: output JSON for scripting

## Notes

- Default config path: `.yardmaster.yaml`
- Workspace default: `~/.yardmaster/workspace`
- Logs default: `~/.yardmaster/yardmaster.log`

## Troubleshooting

If you see `Config file not found`, run:

```bash
yardmaster init
```

or provide the config file with `-c`.
