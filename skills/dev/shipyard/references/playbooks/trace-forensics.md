# Playbook: trace forensics

For diagnosing from a captured artifact: a CPU profile, a heap snapshot,
a system trace, a crash dump. The artifact is the evidence; the job is
reading it without fooling yourself.

Principles usually triggered: explain the number, attack the premise,
prove it on the real surface.

## Steps

1. **Establish provenance.** What build, what workload, what duration,
   what sampling settings produced the artifact. A profile without
   provenance supports no conclusion stronger than a guess, and the
   report says so.
2. **Read top-down, then verify bottom-up.** Start from the largest
   consumers, then check that the leaves under them explain the total.
   Self time and inclusive time answer different questions; name which
   one each claim uses.
3. **Separate signal from sampling noise.** Small slices near the
   sampling floor are not findings. A claim needs a share large enough
   to survive resampling, or a second artifact that agrees.
4. **Connect to code.** Every hot path lands on a file and line in the
   candidate revision, with the mechanism that makes it hot. A hot
   frame in library code is a question about its caller.
5. **Hand off with a check.** The diagnosis ends in a ticket whose
   acceptance is a new artifact under the same workload showing the
   change, per [perf](perf.md) or [hillclimb](hillclimb.md).

## Reply

Provenance, the dominant consumers with their shares, the mechanism in
code, what was noise, and the follow-up ticket with its proof artifact.
