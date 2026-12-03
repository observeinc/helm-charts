variable "kind_cluster_name" {
  type        = string
  description = "The name of the cluster."
  default     = "helm-charts-agent-test-cluster"
}

variable "kind_cluster_config_path" {
  type        = string
  description = "The location where this cluster's kubeconfig will be saved to."
  default     = "~/.kube/config"
}

variable "agent_image_archive" {
  type        = string
  description = "Path to a docker save archive to load into every node. Empty loads nothing."
  default     = ""
  nullable    = false
}
