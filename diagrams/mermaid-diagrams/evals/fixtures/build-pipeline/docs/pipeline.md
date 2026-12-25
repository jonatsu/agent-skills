# Pipeline Stages

A push to the repository starts the pipeline. It ends in one of three ways: released, kept, or rejected.

1. Lint the sources. If lint finds problems, the pipeline ends rejected.
2. Run the unit tests. If any test fails, the pipeline ends rejected.
3. Build the container image.
4. Run the release checks. They are three steps that belong together: the integration tests, the security scan, and
   the manual approval by the release manager. The approval is the only manual step in the pipeline. If the release
   manager does not approve, the pipeline ends rejected.
5. If the push is on the main branch, deploy the image to production, and the pipeline ends released. Otherwise nothing
   is deployed: the image stays in the registry, and the pipeline ends kept.

## Diagram Conventions

Diagrams of the pipeline follow these conventions:

- The start and the end of the pipeline are pill-shaped terminals.
- A manual step is a box with rounded corners.
- A decision is a diamond, and each arrow leaving it says which answer it stands for.
- Every other step is a plain rectangle.
- The release checks are drawn inside one labelled box that groups them.
