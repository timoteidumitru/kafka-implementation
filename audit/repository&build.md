PHASE 0 — REPOSITORY & BUILD AUDIT
================================

### KEEP
✓ Clear multi-module Maven structure 

✓ Business services separated

✓ Platform services separated

✓ shared-events is a dedicated module

✓ Four-layer local deployment structure

✓ Spring Boot parent

✓ Spring Cloud BOM

✓ Boot/Cloud versions are mutually compatible

✓ Java version centrally defined

✓ Event contracts organised by domain

### IMPROVE / INVESTIGATE
△ notification-service package naming differs

△ Multiple module-level Maven wrappers

△ No root Maven wrapper visible

△ Boot/Cloud baseline is now EOL

△ Need to verify whether serialization belongs in shared-events

△ Need to inspect child POM consistency

### FIX
None confirmed yet.

### Operational observation — AI-F11

AI-000 first encountered Git's dubious-ownership check during sandboxed
inspection of `C:\Development\kafka-implementation-master`. The
command-scoped `git -c safe.directory=C:/Development/kafka-implementation-master`
authorisation covered read-only inspection of that exact repository.

During AI-006, Git reported a separate dubious-ownership restriction in
`C:\Development\kafka-ai-005`. Its own command-scoped
`git -c safe.directory=C:/Development/kafka-ai-005` authorisation permitted
read-only inspection of that exact worktree. Each authorisation applies only
to the named repository.
The underlying Windows security identities were not independently established.
Permanent Git security weakening and wildcard trust exceptions remain
prohibited. This is an operational observation.

### LATER
→ Dependency/platform upgrade decision

### DON'T ADD
Nothing identified yet.
