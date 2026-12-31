# scripts/

Repository helper scripts. Run them from anywhere — each script resolves the
repository root before doing its work.

## `dev.sh`

Install workspace dependencies and start the landing development server.

```bash
scripts/dev.sh
```

## `install-local.sh`

Install the Qt desktop application from a local clone, run it from source, or
print the hosted landing URL.

```bash
scripts/install-local.sh --desktop
```

## `install.sh`

Remote installer intended for `curl | sh`; it downloads a repository archive
and delegates to `install-local.sh`.

## `verify.sh`

Run the main local verification suite through `make ci`.
