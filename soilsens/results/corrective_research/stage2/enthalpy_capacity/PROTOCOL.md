# C029 enthalpy implementation protocol

Hypothesis CAP001: the existing temperature-dependent measured solid heat capacity can be integrated into conservative 2D storage without changing mass/enthalpy reference or heat sources. Use Hs=rho_dry*integral(cs(T)dT)+rho_w*cw*theta*T. Retain measured linear20-70C interpolation and endpoint holding as explicit assumptions. Do not substitute C(T)*T for Hs.

CAP002: constant-cs limit reproduces the fixed-capacity solver; default fixed-reference results remain unchanged. CAP003: isolated heating/cooling, closed coupled phase change, boundaries, rollback and restart retain original local/global guards. CAP004: compare complete electrical runs and recorded material distinctions; retain negative/no-improvement results. Do not fit capacity to temperatures.

First gate: unit/analytical tests plus full suite. Then a short pilot to estimate runtime/storage before matched96+72h sand runs. Full-duration and reference-grid comparisons require new directories and source-bound journals. Existing profiles stay unchanged until applicability and controlled revalidation justify an explicit adoption decision. No GRU retraining.
