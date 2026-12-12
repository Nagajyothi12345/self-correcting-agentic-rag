# Release checklist

Before a production rollout, confirm that the release has a rollback plan, owner, and deployment window. Check that database migrations are backward compatible, required secrets exist in the secret manager, and health checks cover the critical dependency path. Start with a canary, monitor error rate and latency, then increase traffic only if the measured service indicators remain within the agreed objective.

If the canary fails, stop rollout, restore the previous version, and preserve relevant logs. A green deployment command alone does not prove the application works for users.
