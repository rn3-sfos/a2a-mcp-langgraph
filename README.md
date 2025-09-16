# A2A and MCP with Langgraph
Experimenting with A2A and MCP protocols using Langgraph agents

## Setup
- Setup a [SearxNG](https://docs.searxng.org/admin/installation.html) instance and update the base URL in `search_engine`
- Get `openai` API base URL and API key, update in all agents

### Manual
- Setup [uv](https://docs.astral.sh/uv/getting-started/installation/)

### Dev Container
- Install `Dev Containers` extension for VSCode
- Setup [Docker](https://docs.docker.com/get-started/get-docker/) or [Podman](https://podman.io/get-started) for your OS
- Reopen the project in Dev Container

## Running
- In 1st terminal, run `uv run -m mcp_tools` from project root
- In 2nd terminal, run `uv run -m agents` from project root

## (Optional) OpenAI API with OpenVINO model server and NPU plugin
- Requires Core Ultra 1 or Core Ultra 2 series processors with NPU

### Setup NPU
- For Windows, use [Intel DSA](https://www.intel.com/content/www/us/en/support/detect.html) to update the NPU driver
- For Ubuntu 22.04 & Ubuntu 24.04, follow this [guide](https://github.com/intel/linux-npu-driver/releases)
- For other distributions with recent Kernel and Firmware packages, use docker/podman with Ubuntu 24.04 base image and setup the NPU driver along with Level Zero
- Use community packages like AUR for Arch

### Setup model server
- Setup [OVMS](https://docs.openvino.ai/2025/model-server/ovms_docs_llm_quickstart.html)
- If using docker/podman, choose [model server image](https://hub.docker.com/r/openvino/model_server) with a tag ending with `-gpu` and pass the `/dev/accel` device to the container

### Export model for NPU
- Clone [model server repo](https://github.com/openvinotoolkit/model_server)
- Checkout the tag matching the installed model_server version
- Change to `demos/common/export_models`
- Install the required packages from `requirements.txt`
- Use the `export_models.py` script to export the model for NPU
- You could also pull models exported for NPU from `huggingface` using OVMS directly