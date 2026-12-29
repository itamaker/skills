# Playbook: runtime forensics

For a live symptom with no reproduction yet: a leak, an idle CPU spin, a
glitch that appears in production or on a device. The work is
instrumentation and observation until the symptom becomes a
[bug fix](bug-fix.md) with a reproduction.

Principles usually triggered: prove it on the real surface, fix the
cause, explain the number.

## Steps

1. **Characterize the symptom.** When it starts, what it correlates
   with, how it grows or repeats, and what resets it. Numbers over
   adjectives: megabytes per hour, wakeups per second, frames dropped
   per minute.
2. **Instrument the suspected path.** Counters, timestamps, allocation
   or retain traces, sampled stacks: the cheapest signal that separates
   the candidate causes. Instrumentation ships behind the project's
   existing debug or metrics surface, never as stray logging.
3. **Observe one full cycle.** Capture from clean start through symptom
   onset. A snapshot mid-symptom rarely separates cause from effect;
   the onset does.
4. **Narrow to a mechanism.** Rule candidates out with the captured
   signal until one mechanism survives, then reproduce it on demand.
   At that point this playbook ends and the bug-fix playbook takes
   over, carrying the evidence.
5. **Remove or keep the instrumentation deliberately.** Signals that
   would catch a recurrence stay, named and bounded; one-off probes
   come out in the fix ticket.

## Reply

The symptom quantified, the instrumentation added, the mechanism found
with its evidence, and the reproduction handed to the fix.
