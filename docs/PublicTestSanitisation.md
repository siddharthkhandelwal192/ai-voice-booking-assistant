# Public Test Sanitisation

No private transcript text appears in this report. The public suite uses fictional branches, experiences, customers, references, URLs, and sessions while preserving behavioural assertions.

| Behavioural group | Sensitive material removed | Synthetic replacement | Equivalent assertion retained | Failure remains reproducible |
| --- | --- | --- | --- | --- |
| Manager and sales conversation recovery | Private conversations and staff context | Short fictional multi-turn scenarios | First incorrect route/state is testable | Yes |
| Uploaded and generated calls | Customer wording and call IDs | Parametrised synthetic conversations | Intent, memory, and outcome checks | Yes |
| Transcript aliases | Company room and branch names | Mystery Manor, Host Age Room, East Brunch | High-confidence canonicalisation | Yes |
| Low-confidence speech | Private vocabulary | Fictional near-matches | No unsafe autocorrection | Yes |
| Negation and correction | Private transcript lines | “I don’t want Mistery Manor” | Rejection, not selection | Yes |
| Recommendation acceptance | Company catalogue | Fictional catalogue | Accepted option persists once | Yes |
| Recommendation rejection | Company catalogue | Fictional alternatives | Rejected option is excluded | Yes |
| Exact date and time memory | Real call dates | `tomorrow` and ISO demo dates | State survives interruptions | Yes |
| Participant arithmetic | Customer group descriptions | Fictional adults/kids examples | Totals, deltas, overrides | Yes |
| Information-only calls | Private information calls | Generic option-checking flow | Qualification remains suspended | Yes |
| FAQ interruption and resume | Company policies | Fictional parking, food, age, late policy | Booking state persists | Yes |
| Availability and slot selection | Private inventory | Deterministic mock slots | No invented or cross-branch slots | Yes |
| Booking creation | Real provider payloads | Mock provider protocol | One booking per idempotency key | Yes |
| Payment state | Real checkout references | `example.com` demo URL | RESERVED to CONFIRMED only on provider truth | Yes |
| CRM persistence | Private schema and records | Masked mock record | One record per booking | Yes |
| Human escalation | Internal teams and rules | Generic teammate handoff | Qualification becomes terminal | Yes |
| Conversation ending | Real call lifecycle | Synthetic goodbye sequence | No post-call output | Yes |
| Session isolation | Real session/call IDs | `DEMO-SESSION-*` | No cross-session state | Yes |
| Diagnostic suppression | Internal planner text | Generic forbidden phrases | Internal wording never reaches customer | Yes |
| API and payload contracts | Private voice-provider contract | Generic slim voice transport | Same response-only boundary | Yes |

## Excluded from the Public Edition

- private provider authentication and proprietary response contracts;
- live tenant configuration and notification-delivery tests;
- production deployment topology, service-manager, and rollback tests;
- private CRM schema and production database checks;
- live Redis, PostgreSQL, voice, booking, CRM, payment, and monitoring integration tests.

Each exclusion requires confidential infrastructure rather than a unique conversation behaviour. Its engineering lesson is represented by a provider protocol, local mock, contract test, or documented limitation.

No assertion was weakened to hide a failure. Public assertions verify the synthetic equivalent outcome.
