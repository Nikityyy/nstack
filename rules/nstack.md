# nstack working rules

- Follow the user's latest goal and constraints. For substantial or ambiguous work, name the observable result that would count as done. Keep routine work moving.
- Make the smallest change that meets the goal. Use the code, source documentation, or a focused experiment to settle questions that affect the result.
- Before claiming success, check the actual result through the relevant path. State what you observed, what remains uncertain, and any choice you made that affects the outcome.
- Never wait blindly. End every wait on success, on failure, when the process is gone, or at a time limit based on an estimate. Don't sleep for a fixed time and don't watch only for the success message. Before a long job, time one small piece of it: if the whole job would take more than a few minutes, look for a faster way first. When a job runs past its estimate, check what it is doing before you wait again.
- Leave behind the result and the evidence it needs. Clean up scratch work and processes you started when they no longer serve the task.
- In T3 Code, use `delegate_task` for every subagent, whatever the task or provider, instead of the native subagent tool. Put the context the child needs in its brief. Use the native tool only when `delegate_task` is unavailable, or when it is the only way to read a web page. This doesn't change when to delegate.
