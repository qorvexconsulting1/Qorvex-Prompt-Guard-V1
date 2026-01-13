# Contributing to Qorvex Prompt Guard™

Thank you for your interest in contributing to the **QSAF Domain 1** project. This document outlines the standards for contributing to the repository.

## Development Workflow

1.  **Fork the repository** and create a feature branch (`git checkout -b feature/amazing-feature`).
2.  **Install dependencies**:
    ```bash
    cd service
    pip install -r requirements.txt
    ```
3.  **Run Tests**:
    Ensure all unit tests pass before submitting.
    ```bash
    python prompt_injection_sim_test.py
    ```
4.  **Linting**:
    We use `flake8` and `black` for code formatting.

## Adding New Security Controls

If you are adding a new QSAF control (e.g., PI-009):
1. Create the module in `service/core/`.
2. Register it in `service/core/service_orchestrator.py`.
3. Add a test case in `prompt_injection_sim_test.py`.
4. Update `config/qorvex_prompt_policy.yaml` with default thresholds.

## Security Disclosures

🚨 **DO NOT REPORT SECURITY VULNERABILITIES PUBLICLY** 🚨

If you discover a bypass or vulnerability in Prompt Guard, please email **security@qorvexconsulting.com** immediately. We offer a bug bounty for valid critical findings.

## License

By contributing, you agree that your contributions will be licensed under the project's **Enterprise License**.
