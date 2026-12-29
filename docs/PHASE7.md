# Phase 7 verification

A fresh temporary source copy on Windows was used to verify the README. It excluded the existing environment files, virtual environment, dependencies and build output. The example environment files were copied into the clean setup.

| Check | Result |
| --- | --- |
| Create Python environment and install dependencies | Passed |
| Install frontend dependencies with `npm ci` | Passed |
| Backend pytest | Passed |
| Frontend Vitest | Passed |
| Next.js static build | Passed |
| Chrome Playwright suite with fixture provider | Passed |
| Serve frontend and health endpoint from FastAPI | Passed |
| Parse Render YAML and Vercel JSON | Passed |
| Build Docker image | Not checked successfully |

The Docker build was attempted locally. The Docker Linux daemon was unavailable, so no image was built or run. The equivalent frontend build and backend startup passed in the clean copy. The macOS and Linux commands were not run.

No hosted deployment or rollback was performed. The standalone Vercel configuration was not deployed or validated by Vercel. The combined Render configuration was not submitted to Render.
