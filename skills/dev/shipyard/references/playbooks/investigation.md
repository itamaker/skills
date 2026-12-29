# Playbook: investigation

For a read-only question: how does this work, why was it built this way,
are we sure. The deliverable is an answer the user can act on, with its
evidence and its gaps, not a change.

Principles usually triggered: prove it on the real surface, explain the
number, attack the premise.

## Steps

1. **Restate the question.** Write what is being asked and what decision
   the answer feeds. A question with no decision behind it still gets
   answered, but briefly.
2. **Read the record, then the code.** For "why" questions, the evidence
   is the commits, tickets, and discussions that introduced the thing and
   each later change; code shows what is, not why. For "how" questions,
   trace the actual path with file and line references. Quote the
   original authors where their words carry weight, flag where you are
   inferring instead, and name the questions the surviving record leaves
   open.
3. **Verify load-bearing claims by running something.** A claim the
   decision rests on gets an observation, not a reading: execute the path,
   query the data, reproduce the number. Claims that stay unverified are
   labeled with what would settle them.
4. **Stay read-only.** No edits, no drive-by fixes. A defect found on the
   way becomes a proposed ticket with its evidence, and the coordinator
   decides its lane; it does not get fixed inside the investigation.
5. **Answer first.** Lead with the answer, then the evidence trail, then
   the open gaps. Length follows the decision's weight, not the amount
   read.

## Reply

The answer, the evidence for it with sources, what remains unverified, and
any follow-up ticket proposed.
