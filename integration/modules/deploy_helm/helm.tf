locals {
  local_chart = "${path.module}/../../../charts/agent"

  # Every collector subchart of the agent chart runs the agent image.
  agent_workloads = [
    for dependency in yamldecode(file("${local.local_chart}/Chart.yaml")).dependencies :
    try(dependency.alias, dependency.name) if dependency.name == "opentelemetry-collector"
  ]
  agent_image_overrides = {
    for key, value in {
      repository = var.agent_image_repository
      tag        = var.agent_image_tag
      pullPolicy = var.agent_image_pull_policy
    } : key => value if value != ""
  }
}

resource "helm_release" "observe-agent" {
  name       = var.helm_chart_agent_test_release_name
  namespace  = var.helm_chart_agent_test_namespace
  chart      = var.use_local_chart ? local.local_chart : "agent"
  repository = var.use_local_chart ? null : "https://observeinc.github.io/helm-charts"

  create_namespace  = true
  dependency_update = true
  timeout           = 120 #k8s timeout

  values = [
    templatefile("${path.module}/values/${var.helm_chart_agent_test_values_file}",
      {
        observe_url                     = var.observe_url,
        observe_token                   = var.observe_token,
        trace_token                     = var.observe_token,
        helm_chart_agent_test_namespace = var.helm_chart_agent_test_namespace
    })
  ]

  dynamic "set" {
    for_each = {
      for pair in setproduct(local.agent_workloads, keys(local.agent_image_overrides)) :
      "${pair[0]}.image.${pair[1]}" => local.agent_image_overrides[pair[1]]
    }
    content {
      name  = set.key
      value = set.value
      type  = "string"
    }
  }
}
