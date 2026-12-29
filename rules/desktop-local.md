# Desktop apps, scripts and local programs (LOCAL) [H]

Applies when: the project ships code for the user's own machine: desktop app, command-line tool, shell script, daemon, desktop shell plugin or Linux package.
Look for: `*.sh`, `#!/bin/sh`, `#!/usr/bin/env bash`, `CMakeLists.txt`, `*.cpp`, `*.qml`, `qmldir`, `PKGBUILD`, `*.install`, `*.service`, `*.socket`, `*.desktop`, `*.policy`, `/etc/sudoers.d`, `electron` in `package.json`, `tauri` in `Cargo.toml`, `src-tauri/`, `QProcess`, `QLocalServer`, `QDBus`, `sd_bus_`, `AF_UNIX`, `127.0.0.1`, `localhost`.
Skip when: the project runs only on a web server or in a browser and has no scripts, units or packages. Skip a stack block (Qt, Electron, Tauri, native code) when that stack is absent.

Trust boundary: programs of the same user are not isolated from each other by default. These rules protect against outside input, other users and web pages, not against malware that already runs as the user.

Shell scripts
- LOCAL-1 Quote every expansion: `"$var"`, `"$(cmd)"`, `"$@"`.
- LOCAL-2 No `eval`, `bash -c` or `sh -c` on text that contains input (INJ-4).
- LOCAL-3 End options before untrusted operands: `rm -- "$f"`, or prefix globs with `./`. If the program has no `--`, reject values that start with `-`.
- LOCAL-4 Start bash scripts with `set -euo pipefail`, but do not rely on it. `-e` is ignored in `if` and `while` conditions, after `!`, in all but the last part of `&&` and `||` lists, and inside functions called there. Check critical commands explicitly.
- LOCAL-5 Guard destructive paths: `rm -rf -- "${dir:?}"`, with no trailing slash (a trailing slash makes `rm` follow a symbolic link and empty its target). `:?` only stops an unset or empty value: also refuse `/`, `.`, `$HOME` and any path outside the directory the script expects.
- LOCAL-6 Temporary files: `mktemp` or `mktemp -d`, removed by a `trap ... EXIT`. Never a fixed or guessable name in `/tmp`, never `mktemp -u`.
- LOCAL-7 Never `source` a config or state file that came from outside or that another user can write. Parse it as data.
- LOCAL-8 Never pipe a download into a shell. Download, verify a pinned checksum or signature, then run.
- LOCAL-9 ShellCheck runs on every script in CI (SUP-6). Each disabled check states why.

Running other programs
- LOCAL-10 INJ-4 applies. Qt: `QProcess::start(program, arguments)`; never build a `startCommand()` string or an `sh -c` string from input.
- LOCAL-11 Code that runs with more rights than its caller uses absolute program paths, sets its own `PATH` and starts from a clean environment. Never trust the caller's `LD_*` or `BASH_ENV`.
- LOCAL-12 No empty, relative or world-writable entry in `PATH`, library, plugin or QML import paths, nor in the RPATH or RUNPATH of a binary.
- LOCAL-13 Do not hand secrets to child processes through inherited environment variables.
- LOCAL-14 Strip control and escape characters from untrusted text before printing it to a terminal (INJ-10 covers logs).

Files and permissions
- LOCAL-15 Create private files with mode 0600 and private directories with 0700, at creation time. Not `chmod` afterwards.
- LOCAL-16 Use the XDG base directories. Ignore relative paths in those variables. Sockets and other runtime files go in `$XDG_RUNTIME_DIR`, never directly in `/tmp`.
- LOCAL-17 In directories that others can write, create files with `O_CREAT|O_EXCL` and open with `O_NOFOLLOW`. Do not check a path and then use it: open once, then `fstat` the descriptor.
- LOCAL-18 Names from outside follow INJ-9. When code must open a path below a base directory, resolve it there and refuse escapes (Linux: `openat2` with `RESOLVE_BENEATH`).
- LOCAL-19 A privileged program drops to the user before it touches a path that user controls. Where it cannot, it opens the path from a trusted directory descriptor with `openat2` and `RESOLVE_BENEATH | RESOLVE_NO_SYMLINKS`, then checks owner, file type and link count with `fstat`. `O_NOFOLLOW` alone is not enough: it only guards the last path component.

Privilege
- LOCAL-20 Run as the normal user. Never start a whole GUI app as root: put the privileged action in a small separate helper.
- LOCAL-21 No new setuid programs, and never a setuid script. Grant single capabilities instead.
- LOCAL-22 A polkit helper checks authorization for each action, on the privileged side. Actions that affect the system or other users default to `auth_admin` or stricter; `auth_self` is too weak for most uses on multi-user systems.
- LOCAL-23 Identify the caller for polkit by its system bus name or a pidfd, never by a bare PID (PIDs are reused).
- LOCAL-24 `pkexec` does not validate arguments. The helper must.
- LOCAL-25 sudo rules name an absolute command that the user cannot write or replace. Avoid wildcards in arguments: they match any character, including spaces. Keep `env_reset` on.
- LOCAL-26 Drop privileges permanently in this order: supplementary groups, group, user. Check every return value and stop on failure.

Local inter-process communication
- LOCAL-27 D-Bus system services ship a policy that opens only the needed interfaces, and check the caller in every privileged method. Never use `allow_anonymous`.
- LOCAL-28 The standard session bus lets every connected program call every service. Expose no method there that runs commands or returns secrets without user consent.
- LOCAL-29 Unix sockets: put them in a 0700 directory and set the mode explicitly. Check the peer user with `SO_PEERCRED`. Qt: set `QLocalServer::UserAccessOption`. Abstract sockets ignore file permissions, so they need the peer check.
- LOCAL-30 Prefer a Unix socket to a local TCP port. If a port is needed, bind to loopback only, never `0.0.0.0` or `::`.
- LOCAL-31 Loopback is not authentication: other local users and web pages in the user's browser can reach the port. Require a random token per install or per run (CRYPTO-5) on every request, WebSocket handshakes included.
- LOCAL-32 Local HTTP servers reject any `Host` header that is not their own loopback name and port (blocks DNS rebinding), and any `Origin` not on an allowlist. CORS follows API-4, state changes follow SESS-4.
- LOCAL-33 Debug and inspector ports are off in release builds.
- LOCAL-34 Custom URL schemes and file associations are untrusted input. A link never runs a command, changes settings or sends data without confirmation.
- LOCAL-35 Another app can register the same URL scheme. Put no secrets in such links; OAuth redirects use PKCE (AUTH-16).
- LOCAL-36 `.desktop` files: use the field codes (`%f`, `%u`) as separate, unquoted arguments. Never place them inside an `sh -c` string.

Secrets on the desktop
- LOCAL-37 Store tokens and passwords in the platform keyring (Secret Service API, for example through libsecret), not in config files or `QSettings`. Lookup attributes may be stored unencrypted: no secrets there.
- LOCAL-38 If no keyring is available, tell the user and ask. Never fall back silently to plain text. Electron: refuse when `safeStorage.getSelectedStorageBackend()` returns `basic_text`.
- LOCAL-39 No secrets in command-line arguments: other users can read them in the process list and they land in shell history. Use stdin, a file descriptor or a 0600 file.
- LOCAL-40 Programs that hold keys or passwords disable their own core dumps (DATA-8) with `prctl(PR_SET_DUMPABLE, 0)`. `ulimit -c 0` alone is not enforced when dumps are piped to a handler.

Native code (C and C++)
- LOCAL-41 Release builds use at least: `-O2 -Wall -Wformat=2 -Werror=format-security -D_FORTIFY_SOURCE=3 -D_GLIBCXX_ASSERTIONS -fstack-protector-strong -fstack-clash-protection -fPIE -pie -Wl,-z,relro -Wl,-z,now -Wl,-z,noexecstack`, plus `-fcf-protection=full` on x86_64. Check the built binary.
- LOCAL-42 Tests run with AddressSanitizer and UndefinedBehaviorSanitizer, and ThreadSanitizer in a separate build when there are threads. Build these without `_FORTIFY_SOURCE`. Never ship these builds.
- LOCAL-43 Fuzz every parser that takes outside data, with sanitizers on.
- LOCAL-44 Check sizes, offsets and counts from input before arithmetic, allocation and indexing. Watch for overflow and signedness.
- LOCAL-45 Format strings are constants: `printf("%s", s)`, never `printf(s)`.

Qt and QML
- LOCAL-46 QML and its JavaScript run with the app's full rights, no sandbox. Load them only from `qrc:` or an install path that others cannot write. Never pass remote or user-supplied content to `import`, `Loader`, `Qt.createComponent` or `Qt.createQmlObject`.
- LOCAL-47 A QML plugin for a desktop shell can reach everything the shell can. Install only reviewed source pinned to a commit.
- LOCAL-48 Before `Qt.openUrlExternally` or `QDesktopServices::openUrl`, parse the URL and allow only expected schemes (normally `https`). `file:` URLs can start local programs.
- LOCAL-49 Show untrusted text with `textFormat: Text.PlainText`. The default detects markup and can load remote images.
- LOCAL-50 Do not read untrusted data with `QDataStream`. Do not ship with `QML_XHR_ALLOW_FILE_READ` or `QML_XHR_ALLOW_FILE_WRITE` set.
- LOCAL-51 Qt WebEngine: never disable the sandbox (`--no-sandbox`, `QTWEBENGINE_DISABLE_SANDBOX`). Turn off `LocalContentCanAccessFileUrls` (on by default) and JavaScript when not needed. Limit navigation and new windows to an allowlist, never accept certificate errors, and register on a `QWebChannel` only objects whose every public method is safe for that page to call.

Updates and packaging
- LOCAL-52 Self-updates come over HTTPS and are verified against a public key built into the app before anything is unpacked or run.
- LOCAL-53 PKGBUILD: `https` sources, a real checksum per file (sha256 or stronger) that was compared with upstream, and `validpgpkeys` when upstream signs. `SKIP` only for signature files and for VCS sources pinned to a full commit hash.
- LOCAL-54 `build()`, `package()` and `.install` scripts download no unpinned code (SUP-1). `.install` scripts never fetch and run anything.
- LOCAL-55 Packages keep the distribution's hardening flags. `!buildflags` needs a written reason. Never run `makepkg` as root.

Services (systemd)
- LOCAL-56 Use a user service when the job needs only the user's data. A system service sets `User=` or `DynamicUser=yes`, not root.
- LOCAL-57 Start from: `NoNewPrivileges=yes`, `ProtectSystem=strict` with narrow `ReadWritePaths=` or `StateDirectory=`, `ProtectHome=yes`, `PrivateTmp=yes`, `PrivateDevices=yes`, `ProtectKernelTunables=yes`, `ProtectControlGroups=yes`, an empty `CapabilityBoundingSet=`, `RestrictAddressFamilies=` with only the needed families, `SystemCallFilter=@system-service`, `UMask=0077`. Loosen one at a time.
- LOCAL-58 In user services the file system options work only through a user namespace (`PrivateUsers=`, which current systemd turns on implicitly for them) and need unprivileged user namespaces in the kernel. systemd drops options silently when the kernel lacks support: test the effect.
- LOCAL-59 No secrets in `Environment=` or `SetCredential=`: unprivileged users can read them over D-Bus. Use `LoadCredential=` or `LoadCredentialEncrypted=`.

Electron
- LOCAL-60 Every renderer: `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, `webSecurity` on, a restrictive CSP. Never expose raw `ipcRenderer` or other Electron APIs through the preload script, only one narrow function per action.
- LOCAL-61 The main process validates sender and arguments of every IPC message. Limit navigation (`will-navigate`), windows (`setWindowOpenHandler`) and `<webview>` options to an allowlist, and set a permission request handler: the default approves everything.
- LOCAL-62 `shell.openExternal` follows LOCAL-48. Stay on a supported Electron version. Turn off the fuses `runAsNode`, `nodeOptions` and `nodeCliInspect` when unused.

Tauri
- LOCAL-63 Each window gets a capability with only the permissions and scopes it needs. App commands from `invoke_handler` are open to all windows by default: restrict them, and validate their arguments in Rust.
- LOCAL-64 Set a CSP in the Tauri config (there is none unless you set it). No remote scripts, no `data:` or `blob:` in `script-src`. No remote URLs in capabilities unless required.
- LOCAL-65 Shell permissions name fixed programs with validated arguments, never a shell with free text. Never set `dangerousInsecureTransportProtocol` for the updater.

Untrusted files and input
- LOCAL-66 Files the user opens are untrusted. Limits: FILE-2, DOS-2. Archives: FILE-5. XML: INJ-8. Object formats: INJ-14.

## Tests

- ShellCheck passes. Scripts handle names with spaces, newlines, globs and a leading `-`, and stop on an empty variable.
- Private files, directories and sockets have the expected mode under `umask 000`. A planted symlink in a shared directory is not followed.
- The local server refuses requests with no token, a foreign `Host` and a foreign `Origin`. `ss -ltn` shows no listener outside loopback.
- D-Bus and polkit: an unauthorized user's call to each privileged method is denied.
- URL, file and argument input with bad schemes, `../` and shell characters changes nothing.
- No secret in config files, logs, `ps` output or unit properties (`systemctl show`). Nothing in plain text when no keyring runs.
- `checksec` on the release binary shows PIE, full RELRO, stack canary, NX and FORTIFY. Tests and a fuzz run pass under sanitizers.
- `systemd-analyze security` (`--user` for user units) stays under the exposure level the project set.
- A changed update file or package source is not installed.
- Electron and Tauri: page script cannot reach Node.js or a command that its window was not granted.

## Read more

- Shell: [Bash manual](https://man.archlinux.org/man/bash.1), [ShellCheck wiki](https://www.shellcheck.net/wiki/Home), [OS Command Injection Defense](../reference/cheatsheets/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.md)
- Files: [XDG base directories](https://specifications.freedesktop.org/basedir/latest/), [CWE-377](https://cwe.mitre.org/data/definitions/377.html)
- Privilege and IPC: [polkit](https://polkit.pages.freedesktop.org/polkit/polkit.8.html), [dbus-daemon](https://dbus.freedesktop.org/doc/dbus-daemon.1.html), [unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html)
- Secrets: [Secret Service](https://specifications.freedesktop.org/secret-service/latest/)
- Native code: [OpenSSF compiler hardening](https://best.openssf.org/Compiler-Hardening-Guides/Compiler-Options-Hardening-Guide-for-C-and-C++.html), [C-Based Toolchain Hardening](../reference/cheatsheets/cheatsheets/C-Based_Toolchain_Hardening_Cheat_Sheet.md) (older flags)
- Qt: [untrusted data](https://doc.qt.io/qt-6/untrusteddata.html)
- Services and packages: [systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html), [Arch security guidelines](https://manual.archlinux.page/package-guidelines/security/), [PKGBUILD(5)](https://man.archlinux.org/man/PKGBUILD.5)
- [Electron security](https://www.electronjs.org/docs/latest/tutorial/security), [Tauri security](https://v2.tauri.app/security/), [OWASP Desktop App Security Top 10 (2021)](https://owasp.org/www-project-desktop-app-security-top-10/)
