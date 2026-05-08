# Contributing to Engram

Thank you for your interest in contributing to Engram! We welcome pull requests from the community.

## How to Contribute

1. **Fork** the repository.
2. **Create a branch** for your feature or fix: `git checkout -b feature/my-improvement`
3. **Make your changes** and commit with clear messages.
4. **Test locally** — ensure `docker-compose up -d` still works and the filter loads in Open WebUI without errors.
5. **Open a Pull Request** with a description of what you changed and why.

## Guidelines

- **Security first.** Never hardcode credentials. Use environment variables.
- **Keep it agent-agnostic.** Engram must work for any agent, not just one specific persona.
- **Maintain backward compatibility.** Don't break existing database schemas without a migration path.
- **Document your changes.** Update the README or WHITEPAPER if your change affects the architecture.

## Reporting Issues

If you find a bug or have a feature request, please [open an issue](https://github.com/DeepfishAI/Engram/issues) with:
- A clear description of the problem or idea
- Steps to reproduce (if it's a bug)
- Your environment (OS, Open WebUI version, PostgreSQL version)

## Code of Conduct

Be respectful. Be constructive. We're all here to build something great.

---

*Maintained by Jeffrey Woodson — [DeepfishAI LLC](https://deepfishai.com)*
