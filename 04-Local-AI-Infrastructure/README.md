# 04 — Evaluate local AI infrastructure

Local AI production is a candidate, not proof that a specific workstation can render a particular model. Model, checkpoint, memory offloading, resolution, frame count, host RAM and competing workloads all matter.

## Read-only preflight (Linux)
Run only on a machine you own or are authorized to inspect. These commands read basic environment and device information; they do not install packages or start a model. Do not post private machine names, file paths or network addresses in your results.

```bash
python3 --version
ffmpeg -version | head -n 1
ffprobe -version | head -n 1
nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version --format=csv
free -h
df -h .
```

If a command is missing, record that fact. Do not install drivers or model packages on an active production system just to satisfy the checklist. Review official requirements and isolate the experimental environment.

## Candidate: ComfyUI + Wan2.2 TI2V 5B
The [official ComfyUI guide](https://docs.comfy.org/tutorials/video/wan/wan2_2) describes native offloading and a memory estimate around 8 GB for the 5B route. The [standalone Wan2.2 model documentation](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) describes a higher 24 GB requirement for its standalone 720p example. These are different workflows. Neither establishes performance on your workstation.

The public [NVIDIA specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4070-family/) list 16 GB of VRAM for the RTX 4070 Ti SUPER. That is useful for planning; actual free VRAM must still be measured. Confirm model version, file source, checkpoint license, usage permissions, storage, system RAM and template settings. Do not use paid or remote API nodes accidentally.

1. Open the official ComfyUI tutorial and follow its current installation and model instructions in an isolated test environment.
2. Choose the documented native 5B image-to-video workflow; use your original reference frame.
3. Pick a small supported vertical resolution and short duration; record seed, settings and expected output.
4. Observe elapsed rendering time, maximum GPU/RAM usage and impact on other services.
5. Compare the resulting video with your shot brief. Stop if workload threatens existing services.

Only after a measured test passes should you scale to multiple clips. Host access, driver updates, storage setup and persistent queues require separate security and operational review.

**Current project evidence:** this route is proposed, not benchmarked or deployed. No measured local throughput figures are claimed.

---

**Attribution:** Operation AUTOPILOT — Bobby Falero, FALE Network Solutions ([falenetwork.com](https://falenetwork.com)). [Source repository](https://github.com/CyberSecFale/FNS-Operation-AUTOPILOT) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). AI-JAKK assisted with research and documentation. © 2026 FALE Network Solutions, to the extent it holds applicable rights.
