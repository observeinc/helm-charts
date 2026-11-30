## Integration Tests


The root of this module location is intended to run integration tests using the terraform test framework. The tests are located at `integration/tests`

The tests are run using the `terraform test -verbose` command from this folder `helm-charts/integration`.  Before running this command, ensure that virtual enviroment is enabled:

```
integration git:(main) ✗ virtualenv venv source
integration git:(main) ✗ source scripts/venv/bin/activate
integration git:(main):✗ terraform test -verbose
```


When the above command is run, the tests in the `integration/tests` directory are ran using the variables provided. The tests are ran in the order of the run blocks provided in `<test>.tftest.hcl`

Generally a test will do the following
- Create a local kind K8s cluster (`modules/create_kind_cluster`)
- Configure the K8s cluster (`modules/setup_addnl_kubernetes`) if needed, based on the desired values file
- Install the `agent` helm chart in the cluster (`modules/deploy_helm`) with desired values file
- Run tests using `observeinc/collection/aws//modules/testing/exec` module to accept python scripts located at `integration/tests/scripts` These scripts test the various flows of the helm chart installation based on the values file.


### Variables

The tests are run using the following variables. These can be set in the `integration/tests.auto.tfvars` file for local testing if needed.


The **required** variables which must be set manually are:
```
observe_url  = "https://<TENANT_ID>.collect.<DOMAIN>.com"
observe_token = "your-secure-observe-token"
helm_chart_agent_test_values_file ="<xyz.yaml> #Generally this is default.yaml
```

Optionally, add below namespace variable if testing alternative namespace that's not called `observe`:
```
helm_chart_agent_test_namespace = "<some_other_namespace_to_test_helm_chart_installation>"
```
These variables get passed on to `modules/deploy_helm` and `modules/setup_addnl_kubernetes` appropriately when testing.

Note that the kubernetes and helm providers are automatically specified to use your `~/.kube/config` file by default, when using the context created by the kind cluster.


### Testing another agent image

By default the suite runs the agent image that `charts/agent/values.yaml` pins. These optional variables replace it in every agent workload (`cluster-events`, `cluster-metrics`, `prometheus-scraper`, `node-logs-metrics`, `monitor`, `forwarder` and `gateway`). An empty value keeps the chart's:
```
agent_image_repository  = "observeinc/observe-agent"
agent_image_tag         = "candidate"
agent_image_pull_policy = "Never"                   # Always, IfNotPresent or Never
agent_image_archive     = "/tmp/observe-agent.tar"  # Optional docker save archive
```

`modules/setup_kind_cluster` loads `agent_image_archive` into every node with `kind load image-archive`, so it needs the `kind` CLI, and the image must match the nodes' platform. When the image is overridden, `test_basic.py` checks that every container in the namespace uses these values.

The workflow `.github/workflows/tests-integration.yaml` takes the same values as inputs. A manual run (`workflow_dispatch`) takes `agent_image_repository`, `agent_image_tag` and `agent_image_pull_policy`, to test a published image.

#### Calling the workflow

Another workflow can run the suite on an image it built, through `workflow_call`:
```yaml
jobs:
  agent-image:
    runs-on: ubuntu-latest
    steps:
      # Build observeinc/observe-agent:candidate for linux/amd64 first.
      - run: docker save observeinc/observe-agent:candidate -o observe-agent.tar
      - uses: actions/upload-artifact@v7
        with:
          name: observe-agent-image
          path: observe-agent.tar
          retention-days: 1

  helm-charts:
    needs: agent-image
    permissions:
      contents: read
    uses: observeinc/helm-charts/.github/workflows/tests-integration.yaml@main
    with:
      agent_image_artifact: observe-agent-image
      agent_image_repository: observeinc/observe-agent
      agent_image_tag: candidate
    secrets:
      OBSERVE_URL: ${{ secrets.OBSERVE_URL }}
      OBSERVE_TOKEN: ${{ secrets.OBSERVE_TOKEN }}
```

- **Inputs**, all optional strings:
  - `agent_image_repository`, `agent_image_tag` and `agent_image_pull_policy`, as above.
  - `agent_image_artifact`: the name of an artifact uploaded earlier in the same workflow run. With it, `agent_image_repository` and `agent_image_tag` are required, and the pull policy is always `Never`.
- **Artifact**: exactly one uncompressed `.tar` file written by `docker save`, holding a `linux/amd64` image. Before the tests, the job checks that the archive's `manifest.json` lists `<agent_image_repository>:<agent_image_tag>` the way `docker save` writes it, for example `observeinc/observe-agent:candidate`.
- **Secrets**, both required: `OBSERVE_URL`, the collection URL, and `OBSERVE_TOKEN`, an ingest token for it. The agent exports to them and `test_logs.py` fails on any error the agent logs, so they must accept the data.
- **Permissions**: the workflow asks only for `contents: read`, so the calling job must grant at least that.
- **Version**: the jobs test the helm-charts commit that `uses:` resolves to, including its chart. The `branch` input applies only to manual runs.
- **Results**: the same four matrix jobs as on pull requests report as `<calling job> / ns-<namespace>+values-<file>`. They upload JUnit results as `results-ns-<namespace>+values-<file>` artifacts, so a workflow run can call this workflow only once.


### Local sandboxing

To manually setup a kind cluster and install the helm chart WITHOUT running tests, refer to [local sandbox module](modules/local_sandbox/README.md)

After creation of cluster and helm-chart installation, any of the python scripts in `/scripts` directory can be tested by running them directly against the local kind cluster.

They can be called like the following example:.
```
export HELM_NAMESPACE=observe
(venv) ➜  integration git:(main) ✗ pytest ./scripts/test_logs.py -v -s --tags default.yaml
```
