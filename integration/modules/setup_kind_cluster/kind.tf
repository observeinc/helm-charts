
resource "kind_cluster" "cluster" {
  name            = var.kind_cluster_name
  kubeconfig_path = pathexpand(var.kind_cluster_config_path)
  node_image      = "kindest/node:v1.31.0"
  wait_for_ready  = true
  kind_config {
    kind        = "Cluster"
    api_version = "kind.x-k8s.io/v1alpha4"

    node {
      role = "control-plane"
    }

    node {
      role = "worker"
    }

    node {
      role = "worker"
    }

    node {
      role = "worker"
    }
  }
}

# The kind provider can't load images, so this needs the kind CLI.
resource "terraform_data" "agent_image" {
  count            = var.agent_image_archive == "" ? 0 : 1
  triggers_replace = [kind_cluster.cluster.id, var.agent_image_archive]

  provisioner "local-exec" {
    command = "kind load image-archive \"$ARCHIVE\" --name \"$CLUSTER\""
    environment = {
      ARCHIVE = var.agent_image_archive
      CLUSTER = kind_cluster.cluster.name
    }
  }
}
