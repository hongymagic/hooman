---
name: hooman-comments
description: Write or review comments and docstrings inside source code. Preserve contracts, rationale and tool directives during comment-only edits.
license: MIT
---

# Code comments

Read the declaration, its callers and the comment together. Identify the
fact a maintainer or caller would lose if the comment disappeared. Useful
facts include the reason for an ordering constraint, the unit of an
argument, the exception a caller must handle, and the condition for removing
a workaround. Use a named issue or source if the project already has one.

Cut a paraphrase of a nearby statement. A heading that simply counts steps
can go when the control flow gives the same sequence. Preserve a heading
that groups public options in generated documentation. Keep a concrete
maintenance task, including its issue number and completion condition.
Where the rationale is missing, flag the gap. Guessing a plausible reason
can make a later change harder to review.

For example, above a snapshot in a retry loop, a comment saying
`Take a snapshot` repeats the call. If the source explains that retries can
append rows during iteration, keep that fact. It tells the next maintainer
why iterating over the live collection changes the result.

## Protected lines

Keep licence notices, generated-file markers, lint and formatter
directives, type suppressions, build constraints, compiler directives and
code examples that tests execute. Check the local language and tooling.
In Python a docstring can be read through `__doc__` or run by doctest.
In Go a comment can determine whether a file builds at all.

## Delivery

For an edit, read the diff outside the comment text and run the relevant
existing check when documentation generation, doctests or directives are
involved. Leave executable code alone in a comment-only brief. For a review,
quote the relevant line and explain the cost of keeping it or the contract
that an edit would lose. A standalone commit message, PR description or
review reply belongs to the writing skill.
