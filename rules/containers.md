# Containers and Kubernetes (CTR, K8S) [H]

Applies when: the project builds or runs containers.
Look for: `Dockerfile`, `Containerfile`, `compose.yaml`, `docker-compose.yml`, Kubernetes manifests, Helm charts.
Skip when: no container or cluster files; skip the K8S rules when there is no Kubernetes.

- CTR-1 Minimal base images, pinned by digest. Scan images. Generate an SBOM.
- CTR-2 Run as non-root, read-only root filesystem, drop all capabilities then add only what is needed, no privileged mode, no host mounts.
- CTR-3 No secrets in images or build arguments. Inject at runtime.
- CTR-4 Set CPU and memory limits on every container.
- K8S-1 Pod Security Standards: `baseline` at least, `restricted` for sensitive workloads.
- K8S-2 Network policies: default deny for ingress and egress, then allow only required paths.
- K8S-3 RBAC with least privilege. Separate namespaces per app and environment. Do not auto-mount service account tokens unless needed.
- K8S-4 Encrypt secrets at rest through a KMS. Enable API audit logs. TLS between services.
- K8S-5 SHOULD monitor at runtime for unexpected processes, file changes and connections.

## Read more

- [Docker Security](../reference/cheatsheets/cheatsheets/Docker_Security_Cheat_Sheet.md)
- [Kubernetes Security](../reference/cheatsheets/cheatsheets/Kubernetes_Security_Cheat_Sheet.md)
- [Infrastructure as Code Security](../reference/cheatsheets/cheatsheets/Infrastructure_as_Code_Security_Cheat_Sheet.md)
