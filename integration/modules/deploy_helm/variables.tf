variable "helm_chart_agent_test_namespace" {
  type        = string
  default     = "observe"
  description = "namespace to use for agent helm chart"
}

variable "helm_chart_agent_test_release_name" {
  type        = string
  default     = "helm-chart-agent-test"
  description = "release name to use for agent helm chart"
}

variable "helm_chart_agent_test_values_file" {
  type        = string
  description = "Values file to use to install helm chart"
}

variable "use_local_chart" {
  description = "Toggle to use the local chart or the repository chart."
  type        = bool
  default     = true
}

variable "observe_url" {
  type        = string
  sensitive   = true
  description = "Observe URL for agent helm-chart to send data to. Eg: https://<tenant_id>.collect.observe-staging.com/"
}

variable "observe_token" {
  type        = string
  sensitive   = true
  description = "Observe Token for Datastream for agent helm-chart to send data to. Eg: ds1....23AB"
}

variable "agent_image_repository" {
  type        = string
  default     = ""
  nullable    = false
  description = "Agent image repository for every agent workload. Empty keeps the chart's"
}

variable "agent_image_tag" {
  type        = string
  default     = ""
  nullable    = false
  description = "Agent image tag for every agent workload. Empty keeps the chart's"
}

variable "agent_image_pull_policy" {
  type        = string
  default     = ""
  nullable    = false
  description = "Agent image pull policy for every agent workload: Always, IfNotPresent or Never. Empty keeps the chart's"

  validation {
    condition     = contains(["", "Always", "IfNotPresent", "Never"], var.agent_image_pull_policy)
    error_message = "agent_image_pull_policy must be empty, Always, IfNotPresent or Never."
  }
}
