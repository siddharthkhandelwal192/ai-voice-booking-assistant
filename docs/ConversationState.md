# Conversation State

The in-memory state stores validated fields:

- participants, adults, and children;
- fictional location and experience;
- date, preferred time, and selected slot;
- rejected experiences;
- information-only mode;
- contact-collection stage;
- synthetic booking and payment state;
- escalation and end-state flags.

Participant updates have two semantics:

- **absolute:** “make it six” replaces the total;
- **delta:** “add two” updates the current total once.

Direct FAQs do not clear booking fields. Escalation and ending are terminal.

Raw customer messages and full previous responses are internal control data and are excluded from the public state payload. Phone values are masked.
