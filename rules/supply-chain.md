# Supply chain and CI/CD (SUP) [H]

Applies when: the project has dependencies, a build or CI.
Look for: lockfiles, `package.json` scripts, `.github/workflows/`, other CI files, `FROM` lines in Dockerfiles, Dependabot or Renovate config.
Skip when: never for a project with any dependency.

- SUP-1 Lockfile committed. Pin versions. Review every lockfile change.
- SUP-2 Scan dependencies on every build. Block known vulnerabilities with CVSS 7.0 or higher. Fix-time defaults: critical 24 to 48 h, high 1 week, medium 1 month.
- SUP-3 Before adding a package: it exists on the official registry (OP-7), is maintained, widely used and not abandoned. Prefer the standard library.
- SUP-4 Keep a software bill of materials (SBOM).
- SUP-5 CI: pin third-party actions and plugins to commit hashes. Minimal token permissions. No secrets in builds from forks, logs or artifacts.
- SUP-6 Security checks block the merge and the deploy. They are never advisory and never set to continue on error.
- SUP-7 Protected main branch: required review and passing checks. SHOULD sign artifacts and record build provenance.

## Read more

- [V15 Secure Coding and Architecture](../reference/asvs-5.0/en/0x24-V15-Secure-Coding-and-Architecture.md)
- [Software Supply Chain Security](../reference/cheatsheets/cheatsheets/Software_Supply_Chain_Security_Cheat_Sheet.md)
- [CI CD Security](../reference/cheatsheets/cheatsheets/CI_CD_Security_Cheat_Sheet.md)
- [Vulnerable Dependency Management](../reference/cheatsheets/cheatsheets/Vulnerable_Dependency_Management_Cheat_Sheet.md)
- [NPM Security](../reference/cheatsheets/cheatsheets/NPM_Security_Cheat_Sheet.md)
- [Dependency Graph SBOM](../reference/cheatsheets/cheatsheets/Dependency_Graph_SBOM_Cheat_Sheet.md)
