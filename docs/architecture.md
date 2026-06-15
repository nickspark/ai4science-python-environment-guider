# APEG v1.0 Architecture

APEG is organized around a conservative environment-reproduction pipeline.

```mermaid
flowchart TD
    A[Machine probe] --> B[Repository audit]
    B --> C[Era inference]
    C --> D[Compatibility solver]
    D --> E[Installation plan]
    E --> F[Non-destructive install]
    F --> G[Runtime verification]
    G --> H[Community feedback]
    H --> I[Known-good matrix update]
```

## Design principles

1. Diagnose before installing.
2. Prefer known-good compatibility sets.
3. Treat old research repositories as ecosystem snapshots.
4. Avoid destructive modifications to existing environments.
5. Verify imports and minimal runtime after installation.
6. Feed installation outcomes back into the matrix.
