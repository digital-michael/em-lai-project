<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Same request but for kubernetes v1.35

Kubernetes v1.35 best practices for an LLM agent should prioritize safe cluster changes first, then scheduling and performance features, and only then newer alpha/beta capabilities. The main idea is: keep production behavior stable, treat security defaults as non-negotiable, and gate newer features behind explicit tests and rollout checks.[^1][^4][^10]

## Priority order

| Priority | Practice | Why it matters for an LLM agent |
| :-- | :-- | :-- |
| P0 | Preserve backwards-compatible manifests and avoid assuming new feature gates are enabled. | v1.35 includes many beta and alpha features, so agent-generated YAML should default to stable APIs unless the user explicitly asks for newer behavior [^4][^5]. |
| P0 | Enforce security-first pod settings: least privilege, explicit service accounts, and Pod Security-aligned defaults. | v1.35 expands isolation features such as user namespaces and hardened image-pull verification, which are best used as deliberate security controls [^1][^8][^10]. |
| P0 | Treat image authorization and cache reuse carefully. | v1.35 adds kubelet credential verification for cached images, which reduces a common trust gap in shared clusters [^1]. |
| P0 | Validate cluster upgrade impact before applying manifests. | v1.35 contains meaningful platform changes, including cgroup v1 removal pressure and stronger security defaults, so upgrade-aware checks are important [^7][^10]. |
| P1 | Prefer standard scheduling primitives before using newer placement features. | v1.35 introduces extended toleration operators and topology-aware routing improvements, but they should be applied only when they clearly improve workload placement [^1][^4]. |
| P1 | Use in-place Pod resource resizing when the workload and cluster support it. | This reduces restart tax and improves operational efficiency for stateful or latency-sensitive workloads [^4][^7]. |
| P1 | Make observability and rollback explicit in generated workflows. | v1.35 adds more operational maturity, but safe automation still depends on rollout checks, readiness gating, and clear rollback paths [^1][^6]. |
| P2 | Use newer scheduling optimizations for large homogeneous batches. | Opportunistic batching and comparable resource-version semantics can improve controller and scheduler efficiency, but only matter at scale [^4]. |
| P2 | Adopt user namespaces and stricter isolation in staged phases. | These features improve tenant isolation, but they can affect storage, permissions, and compatibility, so they are better rolled out incrementally [^2][^8][^10]. |

## Agent coding rules

- Generate Kubernetes manifests that are conservative by default, with opt-in annotations or feature-gated settings for advanced behavior.
- Prefer stable workload APIs, stable security contexts, and stable scheduling rules over experimental features.
- When producing changes, include preflight checks for namespace, RBAC, image policy, node compatibility, and feature-gate assumptions.
- For cluster automation, always separate validation, apply, and observe phases so the agent can stop safely on failure.
- Use explicit resource requests and limits, since v1.35’s resource-management features are strongest when workloads are already well-specified.[^4][^7]


## Recommended defaults

1. Default to secure pod isolation: run as non-root, drop unnecessary capabilities, and avoid privileged workloads unless required.
2. Treat cached-image access as a security decision, not just a performance shortcut.
3. Assume a mixed fleet during upgrades and guard any v1.35-specific behavior behind version checks.
4. Use in-place resize for workloads that benefit from live tuning, but keep restart-based fallback logic.
5. Reserve advanced scheduling features for workloads that are truly constrained by locality, SLA, or batch scale.[^1][^4]

## LLM agent prompt policy

A strong agent policy for Kubernetes v1.35 is:

- Prefer safe, stable, and reversible changes.
- Use beta and alpha features only when the user explicitly wants them or when cluster policy supports them.
- Assume production clusters are heterogeneous and partially upgraded.
- Enforce security controls before optimization.
- Generate manifests that are easy to review, diff, and roll back.


## Practical example

A good agent pattern is to keep a workload stable while opting into a v1.35 feature only where it adds clear value:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: app
spec:
  securityContext:
    runAsNonRoot: true
  containers:
  - name: app
    image: example/app:1.0
    resources:
      requests:
        cpu: "500m"
        memory: "512Mi"
      limits:
        cpu: "1"
        memory: "1Gi"
```

That baseline keeps the workload secure and predictable, while leaving room to add v1.35-specific scheduling or resizing behavior later.[^10][^4]

Would you like this converted into a stricter system prompt for a Kubernetes agent or a shorter runbook checklist?
<span style="display:none">[^3][^9]</span>

<div align="center">⁂</div>

[^1]: https://kubernetes.io/blog/2025/12/17/kubernetes-v1-35-release/

[^2]: https://dev.to/inboryn_99399f96579fcd705/kubernetes-135-security-7-game-changing-features-released-today-devsecops-must-know-29a2

[^3]: https://www.trainwithshubham.com/blog/kubernetes-upgrade-impact

[^4]: https://www.perfectscale.io/blog/kubernetes-v1-35-release

[^5]: https://kubernetes.io/blog/2025/11/26/kubernetes-v1-35-sneak-peek/

[^6]: https://aws.plainenglish.io/kubernetes-v1-35-a-quiet-release-that-fundamentally-improves-production-clusters-7a7dc4042ccd

[^7]: https://scaleops.com/blog/kubernetes-1-35-release-overview/

[^8]: https://blog.kubesimplify.com/kubernetes-v135-whats-new-whats-changing-and-what-you-should-know

[^9]: https://www.linkedin.com/posts/deekshan-ps_kubernetes-k8s-devops-activity-7413173184620994560-WRhJ

[^10]: https://www.sysdig.com/blog/kubernetes-1-35-whats-new

