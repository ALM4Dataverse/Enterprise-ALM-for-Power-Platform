---
description: "Reference lookup for enterprise Power Platform ALM: consolidated anti-patterns, the Microsoft and community tools catalogue, and the glossary of terms."
---

# Reference

The guide's lookup material lives in this section. You don't need to read it in order, and it repeats as little of the lifecycle guidance as possible. Use it when you need to diagnose a struggling process, find the right building block for a job, or check what a term means in the context of Power Platform application lifecycle management (ALM).

- [Anti-patterns](anti-patterns.md) is the consolidated guide to the common shortcuts that undermine delivery: editing production directly, desktop zip releases, rebuilding for every environment, target values and secrets in Git, giant or uncontrolled solutions, unmanaged customisations downstream, broad long-lived credentials, approval after deployment, treating a successful import as a working release, and solutions-only thinking. Use it as a diagnostic when an existing process feels painful.
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md) catalogues the Microsoft and community tools that can serve as building blocks for ALM4Dataverse and the custom pipeline alternatives. Each entry gives the tool's job, ownership and the boundaries to plan for, so you can choose a small set and pin it.
- [Glossary](glossary.md) defines the terms used throughout the guide, grouped by the part of delivery they belong to, with links to the chapters that cover each subject properly. It is especially useful where a word means different things to makers, administrators and pipeline engineers.

These pages support the rest of the guide rather than replacing it. Anti-pattern fix guidance links to the lifecycle stages and ALM4Dataverse implementation chapters; the tools catalogue explains the primitives those chapters compose; and the glossary points back to the chapter where each term is used in context.

For the recommended enterprise route, start with the [Foundations](foundations.md) section and the [delivery lifecycle](delivery-pipeline.md), then use the [operations, security and governance](operations.md) section after go-live.

## References and implementation resources

- [Overview of application lifecycle management with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/overview-alm) - Microsoft's working definition of ALM and its scope across Power Platform.
- [ALM basics with Power Platform](https://learn.microsoft.com/en-us/power-platform/alm/basics-alm) - environments, solutions, source control, automation and licensing in one place.
- [Power Platform CLI introduction](https://learn.microsoft.com/en-us/power-platform/developer/cli/introduction) - installation and command groups for `pac` automation.
- [ALM4Dataverse responsibilities and limits](https://alm4dataverse.github.io/stable/concepts/responsibilities/) - what the framework automates and what your team still owns.
- [ALM4Dataverse configuration reference](https://alm4dataverse.github.io/stable/config/alm-config/) - configuration keys, defaults and output formats.
- [Frequently asked questions](https://alm4dataverse.github.io/stable/faqs/) - common questions about ALM4Dataverse, platforms and limits.

## Related reading

- [Enterprise ALM for Power Platform overview](overview.md)
- [Foundations](foundations.md)
- [Delivery pipeline](delivery-pipeline.md)
- [Components and platforms](components-and-platforms.md)
- [Adjacent technologies](adjacent-technologies.md)
- [Operations, security and governance](operations.md)
- [Anti-patterns](anti-patterns.md)
- [Tools and building blocks for Power Platform enterprise ALM](tools-and-building-blocks.md)
- [Glossary](glossary.md)
