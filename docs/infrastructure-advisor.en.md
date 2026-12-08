# Infrastructure advisor

Comparison reuses the existing cost engine for managed and self-hosted runners. An estimate requires complete inputs; otherwise cost is unknown. Currency is not converted and private included balance is not assumed. Self-hosted operating cost includes hardware, electricity, and maintenance only when declared; availability, security, replacement, and incident exposure may remain excluded.

Hybrid remains unknown without a declared workload split and runner pools. Do not use critical production servers as CI runners. Untrusted pull requests require ephemeral runners or equivalent isolation before self-hosting is considered. ARM64/x86-64 are shown as architectures to verify, not confirmed capacity.
