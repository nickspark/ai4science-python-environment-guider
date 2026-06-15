# China Mirrors

Configure these **before** any download. Rule of thumb: ordinary Python packages
go through a PyPI mirror; PyTorch's CUDA wheels go through a dedicated
pytorch-wheels mirror (the +cuXXX builds are NOT on ordinary PyPI mirrors).

## pip — ordinary packages

```bash
# cernet (education-network federation; broad, fairly fresh) — recommended
pip config set global.index-url https://mirrors.cernet.edu.cn/pypi/web/simple
# or Tsinghua
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
# or USTC
pip config set global.index-url https://pypi.mirrors.ustc.edu.cn/simple
```
One-off: `pip install <pkg> -i https://pypi.tuna.tsinghua.edu.cn/simple`

## PyTorch CUDA wheels (torch / torchvision / torchaudio with +cuXXX)

Ordinary PyPI mirrors don't carry `+cu118` builds. Replace the official
`https://download.pytorch.org/whl` with one of these:

| Mirror | Replacement base | Notes |
|---|---|---|
| Nanjing Univ. | `https://mirrors.nju.edu.cn/pytorch/whl/` | Synced promptly, fast — first choice in 2025+ |
| SJTU | `https://mirror.sjtu.edu.cn/pytorch-wheels/` | Stable |
| Aliyun | `https://mirrors.aliyun.com/pytorch-wheels/cuXXX` | Lags; newer versions often missing — old versions only |

Example (CUDA 11.8):
```bash
pip install torch==2.1.0 torchvision==0.16.0 torchaudio==2.1.0 \
  --index-url https://mirrors.nju.edu.cn/pytorch/whl/cu118
```
Avoid `-f .../torch_stable.html` — it's slow. Use the `--index-url` form above.

## PyG five-pack & DGL extension wheels

These have their own indices (`data.pyg.org`, `data.dgl.ai`). No reliable China
mirror exists. Strategy:
1. Try the official index directly — usually connects, sometimes slow.
2. If it stalls: open the `.html` index in a browser, copy the direct `.whl` links
   matching your `cp3x` + `cuXXX`, `wget` them, then `pip install ./<file>.whl`.
3. Old PyG 1.x used `https://pytorch-geometric.com/whl/torch-${TORCH}.html`; the
   modern index is `data.pyg.org`. Use the right domain for the code's era.

## conda

```bash
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge
conda config --set show_channel_urls yes
# rdkit, cudatoolkit, isolated gcc, etc. come from conda-forge
```

## Verify a mirror took effect
```bash
pip config list
pip install <small-pkg> -v 2>&1 | grep "Looking in"
```
