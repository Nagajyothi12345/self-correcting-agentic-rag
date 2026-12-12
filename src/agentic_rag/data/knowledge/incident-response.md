# Service incident response

## First response

When an API becomes unavailable, the on-call engineer should acknowledge the alert, identify the affected service and start time, and check the service dashboard, recent deployment history, and dependency health. Record observations in the incident channel. Do not restart every service before finding which component is failing.

## Safe mitigation

If a release correlates with the incident and rollback is safe, follow the approved rollback procedure and verify the health check after the change. If the failing dependency is external, use the documented fallback or circuit breaker. Preserve logs and request identifiers for investigation. Do not copy customer secrets into incident notes.

## Recovery and closure

Confirm recovery using user-visible checks and service-level indicators, not just a successful process restart. Tell the incident lead what changed, what remains uncertain, and whether customer impact occurred. After service is stable, capture a timeline, root cause, and follow-up actions.

## Escalation

Escalate to the service owner if the error rate remains above the service objective after mitigation, if data integrity may be affected, or if the on-call engineer cannot verify recovery. Keep actions reversible until the incident lead approves a risky change.
