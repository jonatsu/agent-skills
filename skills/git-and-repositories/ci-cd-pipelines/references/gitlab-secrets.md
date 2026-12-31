# GitLab Secrets

Rules for GitLab CI/CD variables and external secrets, current as of 2026-12-07 against docs.gitlab.com. Check the
instance's version and tier before using a dated or tiered feature.

## Choose Where a Secret Lives

Keep secrets out of `.gitlab-ci.yml` and the repository. In order of preference:

1. **An external secrets manager** through the `secrets:` keyword (Premium and Ultimate): HashiCorp Vault, Google
   Cloud Secret Manager, Azure Key Vault, or AWS Secrets Manager (GA 18.3, Runner 18.3 or later for IAM roles).
   The job authenticates with an ID token, and only jobs that ask get the secret.
2. **GitLab Secrets Manager** (Premium and Ultimate, GA 19.5, Runner 19.0 or later). A self-managed instance also
   needs OpenBao installed by an administrator. Check the version before suggesting it.
3. **Project or group CI/CD variables**, set Masked and hidden, Protected, and scoped to an environment.

## CI/CD Variables

- **Masked** needs a single line of at least 8 characters with no spaces. New variables default to Masked since
  18.3. Use a file variable or an external manager for a value that cannot be masked.
- **Hidden** (GA 17.6) keeps the value out of the settings page for good; set it only when creating the variable.
- **Protected** variables reach only pipelines on protected branches and tags. Merge request pipelines get them
  only when the project allows it (18.1) and both branches are protected.
- **Environment scope** applies only to jobs that declare a matching `environment:`, so give the deploy job one.
- **File type** puts the value in a temporary file and the variable holds its path. Use it for certificates,
  kubeconfigs, and other multi-line values.
- Masking hides only the exact value. A transformed copy, such as Base64 or URL-encoded, prints in clear, and
  `CI_DEBUG_TRACE` prints every variable. Never echo a secret, and keep debug tracing off in jobs that hold one.
- Pipeline variables and manual job variables override project variables. Set "Minimum role to use pipeline
  variables" (17.1) to `no_one_allowed` or `maintainer`, so a user who runs a pipeline cannot redirect a deploy.

## The `secrets:` Keyword

- A secret arrives as a file by default: the variable holds a path. Set `file: false` when the tool needs the
  value itself.

- Declare the token and its audience, and name it in each secret:

  ```yaml
  deploy:
    environment: production
    id_tokens:
      VAULT_ID_TOKEN:
        aud: https://vault.example.com
    secrets:
      DATABASE_PASSWORD:
        vault: production/db/password@ops
        token: $VAULT_ID_TOKEN
        file: false
    script:
      - ./scripts/deploy.sh
  ```

- Bind the manager's role to `project_id` or `namespace_id`, and to `ref_protected` or the environment.
  Otherwise any job on the instance can read the secret. Never trust `user_login` or `user_email` alone.

## Forks and Leaks

- A fork's merge request pipeline runs in the fork, without the parent's secrets. A parent member can run it in
  the parent, where it gets the parent's secrets and runners with the fork's CI configuration, so review the
  change first.
- After a secret reaches the repository or a job log, rotate it, because Git history, clones, and retained logs
  still hold the old value. Then ask before erasing the job logs that printed it, because erasing also deletes
  their artifacts and evidence.
