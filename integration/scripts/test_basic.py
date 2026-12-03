#!/usr/bin/env python3

import pytest
import base64
import json, yaml
import os
import re

@pytest.mark.tags(
        "default.yaml",
        "node_affinity.yaml",
        "node_taint.yaml")
def test_helm_correctness(apps_client, helm_config):
    """
    Test to verify there are 3 deployments and 2 daemonsets in the cluster.
    """
    # Retrieve the deployments in the specified namespace
    print(f"Checking Deployments in namespace: {helm_config['namespace']}")
    deployments = apps_client.list_namespaced_deployment(namespace=helm_config['namespace']).items
    assert len(deployments) == 3, f"Expected 3 deployments in namespace '{helm_config['namespace']}', but found {len(deployments)}"

    # Retrieve the daemonsets in the specified namespace
    print(f"Checking Daemonsets  in namespace: {helm_config['namespace']}")
    daemonsets = apps_client.list_namespaced_daemon_set(namespace=helm_config['namespace']).items
    assert len(daemonsets) == 2, f"Expected 2 daemonsets in namespace '{helm_config['namespace']}', but found {len(daemonsets)}"

    print("All expected deployments and daemonsets found.")

@pytest.mark.tags(
        "default.yaml",
        "node_affinity.yaml",
        "node_taint.yaml")
def test_pods_state(kube_client, helm_config):
    """
    This test does the following:
    - Check that all pods in the cluster's namespace are in the 'Running' phase

    """
     # List all pods in the specified namespace
    pods = kube_client.list_namespaced_pod(namespace=helm_config['namespace'])

    all_running = True
    not_running_pods = []
    # Iterate over each pod and check its status
    for pod in pods.items:
        pod_name = pod.metadata.name
        pod_phase = pod.status.phase

        print(f"Checking Pod: {pod_name}, Phase: {pod_phase}")
        # Check if the pod is not in the 'Running' phase
        if pod_phase != 'Running':
            all_running = False
            not_running_pods.append((pod_name, pod_phase))

    # Assert that all pods are running
    assert all_running, f"Some pods are not running: {', '.join([f'{name} ({phase})' for name, phase in not_running_pods])}"
    print("All pods are running in the namespace:", helm_config['namespace'])


@pytest.mark.tags(
        "default.yaml",
        "node_affinity.yaml",
        "node_taint.yaml")
def test_agent_image(kube_client, helm_config):
    """
    When the suite overrides the agent image, check that every container in the
    namespace uses the overridden values. AGENT_IMAGE_OVERRIDES is a JSON object
    with any of the keys repository, tag and pullPolicy.
    """
    overrides = json.loads(os.getenv("AGENT_IMAGE_OVERRIDES") or "{}")
    if not overrides:
        pytest.skip("The suite runs the chart's agent image")

    pods = kube_client.list_namespaced_pod(namespace=helm_config['namespace']).items
    assert pods, f"No pods found in namespace '{helm_config['namespace']}'"
    for pod in pods:
        for container in pod.spec.containers:
            repository, tag = container.image.rsplit(":", 1)
            actual = {"repository": repository, "tag": tag, "pullPolicy": container.image_pull_policy}
            for key, expected in overrides.items():
                assert actual[key] == expected, \
                    f"Container {container.name} of pod {pod.metadata.name} has {key} '{actual[key]}', expected '{expected}'"
    print(f"All containers use the overridden agent image values {overrides}")


@pytest.mark.tags(
        "default.yaml",
        "node_affinity.yaml",
        "node_taint.yaml")
def test_config_map(kube_client, helm_config):
    """
    This test does the following:
    - Check that expected config maps exist in the cluster
    - Check that the 'observe-agent' config map does not leak the token
      (all integration test scenarios use observe.token.create=true, so the
      token is supplied to pods via the 'agent-credentials' Secret instead -
      see test_secrets)
    """

    #config_map = kube_client.read_namespaced_config_map(name="observe-agent",namespace=helm_config['namespace'])
    #print(config_map)

    expected_config_maps = {
        "node-logs-metrics",
        "monitor",
        "cluster-events",
        "cluster-metrics",
        "observe-agent",
        "cluster-name"
    }

    config_maps=kube_client.list_namespaced_config_map(namespace=helm_config['namespace'])
    found_config_maps = set(config_map.metadata.name for config_map in config_maps.items)
    # Log and assert each expected ConfigMap is found
    for config_map_name in expected_config_maps:
        print(f"Checking ConfigMap: {config_map_name}")
        assert config_map_name in found_config_maps, f"ConfigMap {config_map_name} not found!"

    print("All expected ConfigMaps found.")


    # Check the 'observe-agent' ConfigMap does not contain the observe token in plain text.
    # The token resolves at runtime from the 'TOKEN' env var (see test_secrets), so the chart
    # only emits this key when it isn't managing the Secret - not the case in these scenarios.
    print(f"Checking ConfigMap 'observe-agent' does not leak the token value")
    observe_agent_cm = next((cm for cm in config_maps.items if cm.metadata.name == "observe-agent"), None)
    relay_data = observe_agent_cm.data.get('relay', None)
    assert relay_data, "ConfigMap 'observe-agent' does not contain relay data!"
    relay_data_dict = yaml.safe_load(relay_data) #Convert relay yaml to dict

    token_key = "token"
    assert token_key not in relay_data_dict, f"ConfigMap 'observe-agent' contains token key '{token_key}' in plain text!"

    print("ConfigMap 'observe-agent' does not contain the token key, as expected.")

@pytest.mark.tags(
        "default.yaml",
        "node_affinity.yaml",
        "node_taint.yaml")
def test_secrets(kube_client, helm_config):
    """
    This test does the following:
    - Check that expected secret `agent-credentials` exist in the cluster
    - Check that for the 'agent-credentials' secret
       * Token value exists
       * Contains the correct token with correct structure
    """

    # Checking the Secret "agent-credentials" for observe token
    print(f"Checking Secret 'agent-credentials' for OBSERVE_TOKEN value")
    secret_name = "agent-credentials"
    secret = kube_client.read_namespaced_secret(name=secret_name, namespace=helm_config['namespace'])

    # Decode the secret's value (secrets are Base64 encoded)
    secret_data = secret.data
    token_key = "OBSERVE_TOKEN"

    if token_key in secret_data: #Check for existence of token + validate token key resolves to correct form
        token_value = base64.b64decode(secret_data[token_key]).decode('utf-8')

        assert token_value, f"Secret '{secret_name}' has no value for OBSERVE_TOKEN!"
        masked_token = token_value[:4] + "******" + token_value[-4:]  # Mask all but first 4 and last 4 chars

        pattern = r"^[a-zA-Z0-9_\*\&\^\$]+:[a-zA-Z0-9_\*\&\^\$]+$"
        assert re.match(pattern, token_value), f"Secret '{secret_name}' has invalid value for OBSERVE_TOKEN!"

        print(f"Secret '{secret_name}' contains OBSERVE_TOKEN (masked): {masked_token}")
    else:
        assert False, f"Secret '{secret_name}' does not contain OBSERVE_TOKEN!"

    print("Secret 'agent-credentials' with OBSERVE_TOKEN value verified.")
