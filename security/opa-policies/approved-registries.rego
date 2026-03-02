# ============================================================
# OPA/Rego Policy — Require Approved Container Registries
# ============================================================
package kubernetes.admission

allowed_registries := {
  "ghcr.io",
  "docker.io/library",
  "quay.io/strimzi",
  "registry.k8s.io",
  "docker.elastic.co",
  "grafana",
  "prom",
}

deny[msg] {
  input.request.kind.kind == "Pod"
  container := input.request.object.spec.containers[_]
  image := container.image
  not registry_allowed(image)
  msg := sprintf("Image '%s' is from an unapproved registry", [image])
}

registry_allowed(image) {
  some registry in allowed_registries
  startswith(image, registry)
}
