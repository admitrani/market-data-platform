# CI/CD Notes

GitHub Actions runs local Python, dbt, SQL, Terraform and Docker Compose checks without cloud credentials. The required `dbt CI` check detects changes anywhere under `dbt/`, plus configuration and dependency changes, then parses the project and lints SQL using offline Jinja rendering.

Cloud-touching workflows run only through explicit manual dispatch on `main`: the BigQuery dbt build, Terraform plan and authentication smoke test. The dbt build uses an isolated `ci` dataset and a query byte cap. Pull request jobs do not request an OIDC token.
