<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# What best practices for Python v3.14.4? Priority them into a markdown for LLM Agent as the audience.

Python 3.14.4 best practices for an LLM agent should prioritize safe, portable defaults first, then use 3.14-specific features where they clearly improve correctness, observability, or performance. The most useful framing is: stay compatible by default, adopt new syntax and APIs deliberately, and treat new concurrency/runtime features as opt-in until validated in your stack.[^1]

## Priority order

| Priority | Practice | Why it matters for an LLM agent |
| :-- | :-- | :-- |
| P0 | Keep code compatible with 3.14 maintenance releases and avoid version-specific assumptions unless guarded. | 3.14.4 is a maintenance release with bugfixes and documentation updates, so agents should prefer stable patterns over relying on edge behavior [^1]. |
| P0 | Use explicit error handling and structured failures. | Python 3.14 improves exception messages and syntax diagnostics, which helps an agent surface actionable errors instead of generic failures [^1]. |
| P0 | Default to standard-library primitives before adding dependencies. | 3.14 expands the stdlib with `compression.zstd`, `interpreters`, and `template string` support, reducing the need for custom wrappers [^1][^1]. |
| P1 | Use deferred annotations intentionally and inspect them with `annotationlib` or `inspect` when needed. | 3.14 defers annotation evaluation, which can improve import-time behavior and reduce forward-reference friction [^1]. |
| P1 | Treat new concurrency features as opt-in experiments, not defaults. | Free-threaded Python and multiple interpreters can help throughput, but they also bring compatibility and operational considerations [^1][^1]. |
| P1 | Prefer new debugging and introspection tools in agent workflows. | The new asyncio inspection CLI and remote attach debugger support make runtime diagnosis much easier for long-running agents [^1][^1]. |
| P2 | Use `except A, B` only where the style is accepted by your codebase and tooling. | PEP 758 allows brackets to be omitted, but consistency may matter more than brevity in agent-generated code [^1]. |
| P2 | Adopt new CLI usability features like color and suggestion support when building agent-facing tools. | Python 3.14 adds improved `argparse`, `json`, `calendar`, and REPL ergonomics that make interactive tooling friendlier [^1]. |

## Agent coding rules

- Prefer small, testable functions with narrow responsibilities. This makes generated code easier to validate and patch.
- Use type hints, but do not depend on eager annotation evaluation. Python 3.14’s deferred annotations make forward references easier, but code should still avoid fragile runtime annotation assumptions.[^1]
- Keep side effects out of module import time. This is especially important when annotations, debugging hooks, or subinterpreters are involved.[^1]
- Use `pathlib`, `asyncio`, `uuid`, `datetime`, and `json` idiomatically before reaching for custom helpers. Python 3.14 adds or improves behavior in several of these areas.[^1]
- Build observability in from the start: clear exceptions, useful logging, and process/task inspection hooks. Python 3.14’s new tools help here directly.[^1]


## Recommended defaults

1. Write Python 3.14 code as if it will run in mixed environments, with feature checks when using newer APIs.
2. Prefer the stable GIL-enabled runtime unless you have measured a real benefit from free-threaded Python.
3. Use multiple interpreters only for workloads that are naturally isolated and well-sharded.
4. Keep annotation-dependent metaprogramming simple unless you truly need runtime annotation inspection.
5. Let the stdlib do more of the work, especially for compression, task introspection, and improved CLI behavior.[^1]

## LLM agent prompt policy

A strong agent policy for Python 3.14.4 is:

- Generate code that is conservative by default.
- Use new 3.14 features only when they clearly improve readability, correctness, or performance.
- Prefer stdlib-first solutions.
- Preserve compatibility with existing tooling and packaging.
- Add verification steps for concurrency, annotations, and runtime introspection.
- Produce code that is easy to lint, test, and review.


## Practical example

A good agent choice is to use deferred annotations and explicit runtime inspection only when necessary:

```python
from __future__ import annotations

def build_job(name: str, next_job: Job | None = None) -> Job:
    ...
```

This keeps code readable, avoids forward-reference strings, and aligns with 3.14’s annotation model.[^1]

Would you like this turned into a stricter agent system prompt or a one-page checklist?
<span style="display:none">[^10][^2][^3][^4][^5][^6][^7][^8][^9]</span>

<div align="center">⁂</div>

[^1]: https://www.python.org/downloads/release/python-3144/

[^2]: https://docs.python.org

[^3]: https://www.infoworld.com/article/3975624/the-best-new-features-and-fixes-in-python-3-14.html

[^4]: https://docs.python.org/3/whatsnew/3.14.html

[^5]: https://www.youtube.com/watch?v=bcMXCxefUPk

[^6]: https://www.python.org/downloads/release/python-3140/

[^7]: https://realpython.com/python-news-november-2025/

[^8]: https://atalupadhyay.wordpress.com/2025/11/20/python-3-14-simple-guide-with-clear-examples/

[^9]: https://realpython.com/python314-new-features/

[^10]: https://www.reddit.com/r/Python/comments/1noegsu/python_314_what_you_need_to_know/

