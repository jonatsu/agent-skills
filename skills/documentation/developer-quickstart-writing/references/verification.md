# Verify a Quickstart

## Run from the Reader's Starting Point

1. Use a fresh environment that represents the supported path. Choose a container or VM only when it can exercise
   the relevant behavior. Use a fresh or reset test account when the product requires one. Obtain authorization
   before provisioning accounts, making paid requests, or running steps that affect a shared service.
2. Start at the documented entry point. Follow the prerequisite links and each instruction as written. Record
   undocumented fixes as defects, even when they let the run proceed. If a prerequisite blocks the run, record the
   blocker and identify any later steps checked in isolation.
3. Compare actual results with the documented checks and stop timing at the promised result. Record the start
   condition, setup and access delays, and the final elapsed time. Keep automated and human run times distinct.
4. Record each issue with the step, what the page says, what happened, and the consequence. Record hesitation or
   confusing navigation when observed. A reader unfamiliar with the product can reveal assumptions an author misses.
   Distinguish an author's clean run from evidence gathered with an intended reader.

## Keep the Path Working

Assign a maintainer and recheck when releases, dependencies, or access flows change. If the project automates the
check, run the documented commands in a clean environment against the artifact the guide targets. For a released
quickstart, use the published package, image, or endpoint. Assert stable parts of the result, handle variable values,
and isolate test credentials and resources. Keep separate paths or tabs independently verifiable.

If the team already measures onboarding, use authorized data to compare starts, observed success, and elapsed time.
Treat a copy-button click as evidence of a click. Learn where readers get stuck from a walkthrough or support
reports when completion data is unavailable. Analytics are optional for authoring and auditing.
