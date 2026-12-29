# Scanners (optional)

Tools that find what reading code does not: leaked secrets in git history, known-vulnerable packages, unsafe settings in build and deploy files. None is required. Propose them in the plan (`METHOD.md` step 3) and run only what the owner approved.

Rules for every run:

- No row matches (for example no lockfile and no package manifest): skip the tool and say so in the plan.
- Check first whether the tool is installed (`command -v <tool>`). Never install one without the owner's OK.
- Tools that compile or run the project (Slither, Foundry) write build output and execute code the project controls (a Hardhat config is JavaScript; Foundry tests can run shell commands when `foundry.toml` sets `ffi = true`). Check for `ffi = true` first, and run them on a copy of the project in a sandbox with no secrets.
- Never let secret values reach your output: filter scanner results so that only rule, path, line and kind are shown, and write no raw result to disk.
- Run inside the project folder, read-only. No `fix` or `--fix` commands during an audit (OP-1).
- A result is a lead, not a finding. Confirm it in the code before you report it.
- Secret scanners: always redact, and report location and kind only (OP-6).
- Several tools download rules or query a public vulnerability database. Say so in the plan when the project is private.

| Tool | Finds | When | Command | Supports rules |
|---|---|---|---|---|
| Package manager audit | Known-vulnerable dependencies | A lockfile for npm, pnpm or Bun exists | `npm audit`, `pnpm audit` or `bun audit` (use the one that matches the lockfile). Scan the full tree: development and build dependencies run on developer machines and in CI. `--omit=dev` or `--prod` is only for ranking the results | SUP-2 |
| [osv-scanner](https://github.com/google/osv-scanner) | Known-vulnerable dependencies in many ecosystems (npm, PyPI, Cargo, Go and more) | Any lockfile it supports, also outside JavaScript (for example Python, Rust, Go); the only dependency scanner here for those | `osv-scanner scan -r .` | SUP-2 |
| [gitleaks](https://github.com/gitleaks/gitleaks) | Secrets in git history and in files | Always | `gitleaks git --redact .` for the history, `gitleaks dir --redact .` for the working files | SEC-1 |
| [trufflehog](https://github.com/trufflesecurity/trufflehog) | Secrets, with an optional check whether they still work | When the owner wants a second secret scan | See "Commands that filter their output" below. Without `--no-verification` it tries each secret against its provider: ask the owner first | SEC-1 |
| [semgrep](https://github.com/semgrep/semgrep) | Unsafe code patterns (injection, weak crypto, unsafe sinks) | Any source code | See "Commands that filter their output" below | INJ, CRYPTO, OP-8 |
| [trivy](https://github.com/aquasecurity/trivy) | Vulnerable packages, unsafe Dockerfile, Kubernetes and Terraform settings, vulnerable images | Containers or infrastructure files exist | `trivy fs .` for the project, `trivy fs --scanners misconfig .` for settings only, `trivy image <image>` for a built image | SUP-2, CTR, K8S |
| [hadolint](https://github.com/hadolint/hadolint) | Dockerfile mistakes | A Dockerfile exists | `hadolint Dockerfile` | CTR-1, CTR-2 |
| [zizmor](https://github.com/zizmorcore/zizmor) | Unsafe GitHub Actions workflows (unpinned actions, wide token permissions, injection through `${{ }}`) | `.github/workflows/` exists | `zizmor .` | SUP-5 |
| [ShellCheck](https://www.shellcheck.net/) | Quoting and other shell script bugs | Shell scripts exist | `shellcheck <script>` | LOCAL-1 to LOCAL-9 |
| `systemd-analyze security` | Missing sandbox options in a service unit | A systemd unit is installed | `systemd-analyze security <unit>` (`--user` for user units) | LOCAL-56 to LOCAL-58 |
| `checksec` | Missing hardening in a compiled binary | A C or C++ binary is built | `checksec --file=<binary>` (the option differs between versions: see `checksec --help`) | LOCAL-41 |
| [Slither](https://github.com/crytic/slither) | Known bug classes in Solidity and Vyper | Contract source exists | `slither .` (compiles the project: see the rule above) | WEB3-43 to WEB3-51 |
| Foundry | Contract unit, fuzz and invariant tests | `foundry.toml` exists | `forge test` (runs project code: see the rule above) | WEB3-43 to WEB3-51 |

Not listed on purpose: scanners that attack a running site (nuclei, ZAP) and load testers. They are allowed only against a local or explicitly authorized target (OP-5), and only when the owner asks for them.

Commands were checked against each tool's own documentation in December 2026. Tools change their options: when a command fails, read `<tool> --help` and do not guess.

## Commands that filter their output

Both tools print the matching text, which can be a secret. Pipe the result through `jq` so that only the place reaches your output and nothing is written to disk. Without `jq`, do not run them.

```
trufflehog git file://. --no-verification --json \
  | jq -c '{DetectorName, git: (.SourceMetadata.Data.Git | {commit, file, line})}'

semgrep scan --config p/default --metrics off --json --quiet \
  | jq -c '.results[] | {check_id, path, line: .start.line}'
```
