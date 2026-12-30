# Production deployment plan

No production deployment or paid signup has been authorized or performed. This plan uses native Python hosting and a static frontend, without Docker. The existing `render.yaml` describes an older Docker deployment and is not used for this plan.

## Proposed hosting

Render can host the FastAPI service on its native Python runtime and the Next.js export as a static site. Render advertises paid always-on FastAPI hosting from $7/month. Free web services spin down after 15 minutes of inactivity and share 750 free instance hours per workspace each month. Cold starts can take about a minute. Static sites have no compute charge, but bandwidth and build minutes use workspace allowances. Check current pricing and usage before selecting a plan.

An alternative is Vercel for the static frontend and Render for the API. Vercel Hobby is free for personal or non-commercial use. Pro starts at $20/month, with usage limits and potential additional charges. Render charges remain separate.

Sources: [Render FastAPI hosting](https://render.com/hosting/fastapi), [Render free limits](https://render.com/docs/free), [Render static sites](https://render.com/docs/static-sites), [Vercel pricing](https://vercel.com/pricing), [Vercel terms](https://vercel.com/legal/terms).

## Build settings

For a native Render Python web service, use `Backend` as the root directory, `pip install -r requirements.txt` as the build command, and `uvicorn app.main:app --host 0.0.0.0 --port $PORT` as the start command. Use Python 3.12 and `/api/v1/health` as the health check path.

For the static site, use `frontend` as the root directory, `npm ci && npm run build` as the build command, and `out` as the publish directory. `NEXT_PUBLIC_API_BASE_URL` is public and is included at build time. Its value would be the deployed API base URL ending in `/api/v1`. Rebuild when that value changes.

The backend uses `VERIFICATION_PROVIDER` and optionally `FILESURE_API_KEY` for sandbox lookup. No values have been configured here. The current application lacks production cross-origin support and rate limiting, and CSV downloading is unavailable. These requirements remain open before the requested production checks can pass.

## Rollback and redeployment

Record the known-good commit and deployment for each service. On Render, open the service's Deploys page and choose Rollback on an eligible successful deployment. Render disables automatic deploys on rollback. For a static site, redeploy the known-good commit if a rollback option is unavailable. If the API URL changes, rebuild the frontend with the matching public API base URL. After restoring both services, repeat the application smoke tests. Resolve the issue before reenabling automatic deploys.

For a forward deployment, build the approved commit on the backend first, then build the frontend against its public URL. Record both deployment IDs and run the agreed checks. These procedures have not been exercised on hosted services.

See [Render rollbacks](https://render.com/docs/rollbacks) and [Render deploys](https://render.com/docs/deploys).

## Existing Render and Vercel services

The local `frontend/vercel.json` routes `/api/v1/*` to `https://cin-checker-nsq7.onrender.com/api/v1/*`. The frontend should use `NEXT_PUBLIC_API_BASE_URL=/api/v1` in the Vercel build environment, or leave it unset to use the same default. Rebuild after changing this setting or the rewrite. The Vercel project root must be `frontend` for this configuration to apply.

After an authorized deployment, check `https://filesurecinchecker-one.vercel.app/api/v1/health` and compare it with the Render health endpoint. Then validate a sample in the UI. The local configuration has not been deployed or verified through Vercel.
