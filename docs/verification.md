# Release verification

Run unit and API tests, then start Docker Compose and exercise each simulated fault. Run the trusted target probe against the unchanged target and verify measured observations appear separately. Record the target revision, environment and actual results. Do not publish synthetic performance as measured benchmarks.

Production deployment requires TLS, secret rotation, backup and restore testing, database migrations and load testing. Local development is not production certification.
