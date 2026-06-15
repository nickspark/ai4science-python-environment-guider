# Legacy Code Fixes

Common environment-looking failures are actually legacy API failures.

| Symptom | Cause | Typical fix |
|---|---|---|
| `AttributeError: module 'numpy' has no attribute 'int'` | NumPy 2.x / deprecated aliases | Replace `np.int` with `int` or pin `numpy<2` |
| `AttributeError: module 'numpy' has no attribute 'float'` | NumPy alias removal | Replace `np.float` with `float` |
| `ImportError: cannot import name 'Iterable' from 'collections'` | Python 3.10+ change | Use `from collections.abc import Iterable` |
| `Trainer(gpus=1)` fails | Lightning v2 API change | Use `accelerator='gpu', devices=1` or pin Lightning 1.x |
| `torch_geometric.data.DataLoader` warning/failure | PyG API shift | Use `torch_geometric.loader.DataLoader` |
| Old RDKit import failure | conda/pip channel mismatch | Prefer conda-forge RDKit for legacy repos |

## Rule

If installation succeeds but imports fail, inspect legacy API drift before changing CUDA/Torch again.
