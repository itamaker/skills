# Playbook: feature

For new or changed behavior. The expensive mistakes in a feature are made
before the first line: the wrong data shape, a fork settled by opinion, a
scope that grows past its lane.

Principles usually triggered: data shape first, smallest change that
solves it, prototype the fork, boundary discipline, subtract before you
add.

## Steps

1. **Name the behavior.** Write the acceptance criteria as observable
   input and result, including the behavior that must not change. If the
   criteria cannot be stated, the ticket is an investigation or a
   prototype first.
2. **Settle the data shape.** Decide the core types, ownership of shared
   state, and the interfaces other code will call, before writing logic.
   Crossing a shared interface or data model moves the lane up and may
   need architecture review before the decision, per the lane rules.
3. **Prototype empirical forks.** Where a small throwaway build can settle
   a design or behavior choice by observation, build it and look, instead
   of asking the user or debating. Preference and product choices still go
   to the user, with the prototype evidence attached.
4. **Build the smallest complete slice.** One verifiable unit at a time,
   each ending in a checkable state. Remove what the feature obsoletes in
   the same ticket; a compatibility shim needs a named caller that still
   needs it.
5. **Verify as the user would.** Exercise the normal entry point against
   every acceptance criterion, plus the unchanged behavior named in step
   1. Tests assert observable behavior, not internals.

## Reply

What the user can now do, the data shape and interfaces chosen, any fork a
prototype settled, and the verification evidence per criterion.
