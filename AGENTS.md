# Repository guidance

Use the exact Python and Node commands in `.github/workflows/checks.yml`. Keep live signed-in verification separate from fixtures. Preserve the existing read-only and security boundaries; do not commit cookies, credentials or private student data.
Define an observable completion criterion before a behavior change. Use a small regression test or a real interaction when it provides meaningful evidence. Report checks actually run and any blockers; do not weaken checks to obtain a pass.

Keep persistent instructions limited to project facts, constraints and commands that are not reliably discoverable. Put enforceable requirements in tests or CI, and read detailed documentation only when relevant.
