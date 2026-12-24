---
description: "A supplier app is deployed on Friday with every check green. On Monday finance has received nothing. Follow the release and see which controls helped."
---

# The release that went wrong

It's ten past nine on Monday. Finance rings to ask why no new suppliers have arrived since Friday.

Friday's deployment was green. Every step passed, the approver had read the evidence and the team went home on time. The flow that sends suppliers to finance is switched on and has the right owner. Nothing in the pipeline says anything is wrong.

This chapter follows that release from the original request. It's invented, but every problem in it is one I'd expect you to meet.

## It sounded like an afternoon's work

Contoso has an app for taking on new suppliers. Payment terms are a free-text column, so people type "30 days", "Net 30" and "30 EOM", and somebody in finance corrects them by hand. Finance wants a fixed list.

Here's what that turns into:

- a new table of payment terms, with the rows finance has agreed;
- a lookup column on the supplier, alongside the old text column;
- a script that fills in the lookup for 412 existing suppliers;
- a plug-in that stops anyone approving a supplier without a term;
- a change to the flow that sends approved suppliers to the finance system.

A solution can carry the table, the columns, the plug-in and the flow. It can't carry the rows, the script or the connection to finance. Those have to travel with it, in the right order, or the release is only half there.

Production is running build 171. Every commit makes a new build, so by the time the change is ready the numbers have moved on.

## Two problems that were caught

**The data wasn't what the developer thought.** The team rehearsed build 179 on a restricted copy of production. It left 23 suppliers without a term. They all said "30 EOM", which nobody had mapped because it doesn't appear in the development data. The obvious guess was Net 30. Finance explained that it means 30 days from the *end of the month*, so guessing would have paid 23 suppliers on the wrong date.

The mapping ships inside the package, so fixing it needed a new build: 184. The team reset the copy, rehearsed again and all 412 suppliers reconciled. The [migration chapter](data-migration-and-reconciliation.md#why-build-179-was-rejected) shows the numbers.

**Somebody had changed production.** The approval limit had been raised from £10,000 to £25,000 directly in the live environment. The stored setting still said £10,000, so the deployment would have quietly put it back. Comparing the target with the build found it. The team corrected the stored value before asking for approval.

## What the approver was told

The [approval request](approvals-and-promotion.md#what-id-put-in-the-approval-request) named build 184 and production. It listed the evidence. It also said that the finance connection had only been tested in test, and that the service owner would follow the first production supplier all the way into finance.

That was honest, and it was the right check. But build 184 went live on Friday evening and nobody approved a supplier that night. The check had no time and no trigger, so it never happened.

## Monday morning

| Time | What the service owner does |
| --- | --- |
| 09:10 | Hears from finance. Doesn't redeploy 184: it would install the same thing and leave the same fault. |
| 09:20 | Opens the flow's run history. The last seven runs failed because the finance system refused the request. The account behind the production connection can sign in, but nobody gave it permission to create suppliers. |
| 09:40 | Asks the finance system's owner to grant the permission. Leaves the failed runs alone for now. |
| 09:50 | Compares the seven approved suppliers with finance. Two are already there, because somebody got tired of waiting and typed them in. Records those references and sends only the other five. |
| 10:30 | Follows one new supplier into finance and checks its payment term. Agrees who'll watch the next few. |

Restoring Friday's backup would have lost Monday's work and fixed nothing. Resubmitting all seven runs would have created two duplicate suppliers. The repair took an hour and twenty minutes because somebody stopped to find out what had already happened.

## What I'd change

The test connection and the production connection used different accounts. No amount of testing in test could have found this. So:

- **Test the production account before go-live.** Ask the finance system whether it can create a supplier. That's a five-minute question on Thursday. [Settings and connections](settings-and-secrets.md) covers what to check.
- **Alert on the outcome, not the flow.** An approved supplier with no finance reference after an hour should tell somebody. [Governance and operations](governance-and-operations.md#when-nothing-fails-but-nothing-arrives) has the design.
- **Give the first-use check a time and a name.** "We'll watch the first one" isn't a plan if the first one arrives while you're asleep.

The old text column is still there, by the way. A later release removes it, once nothing reads it. That's two releases for one request, and it's still quicker than [recovering deleted data](data-migration-and-reconciliation.md#changing-schema-during-an-upgrade).

Keep this release in mind as you read. When a chapter recommends a control, ask whether it would have helped on Monday morning.

## Related reading

- [Principles and ownership](principles.md): the controls behind this story and who should own them.
- [Recovery](recovery.md): what to do when an import fails rather than succeeds.
- [Overview](overview.md): the rest of the guide.
