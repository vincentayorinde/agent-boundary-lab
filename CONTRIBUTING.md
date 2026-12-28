# Contributing

We welcome test cases, replications, baseline implementations and research critique. Start with the [protocol](docs/protocol.md) and [threat model](docs/threat-model.md).

1. Fork and clone the repository; create a topic branch.
2. Run `python -m unittest discover -s tests -v`.
3. For new fixture cases, include a unique ID, threat/failure family, trusted inputs, ordered events, independently justified expected decisions and at least one matched legitimate trajectory where practical.
4. For implementation changes, add targeted tests and document relevant limitations. Do not silently alter the expected labels to make a method pass.
5. Reproduce the results; if changing the public suite, version it and preserve previous artifacts.
6. Open a pull request explaining motivation, methodology, evidence, limitations and affected comparisons.

No private data, live credentials, real targets or instructions requiring live system access. Keep experiments confined to mock environments.

By submitting a contribution, you agree that it is licensed under the repository's Apache-2.0 licence and that you have the right to contribute it. Disclose significant automated assistance where relevant to research provenance. Respect other contributors and critique results rather than people.
