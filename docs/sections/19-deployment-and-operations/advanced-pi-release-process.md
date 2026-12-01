# 19. (Optional) How Pi Prepares and Verifies a Release

*Uncle Jack's Agent Notes · Pi `v1.7.0` · Source checked 2026-12-02 · About 6 minutes*

**Pi's release procedure is useful for learning how software is checked before distribution. It does not show how an Agent service is monitored after users start relying on it.** The distinction matters: a downloadable coding agent and an online service need related, but different, operating plans.

<!-- lesson-layer: plain -->

## A release is more than “the code works on my machine”

In Chapter 19, I looked at what happens when an Agent service starts serving real users: who watches it, what evidence allows a wider rollout, and how the team can pause or restore service.

Pi gives me a different but useful example. Here, the thing being released is Pi itself: the coding-agent software people install. The release instructions describe a candidate version that is built and checked before it is made public. In everyday terms, the team checks the packaged product in a clean place, not just the workshop where it was assembled.

After those checks, a version tag starts automated publishing work. Pi's instructions describe separate paths for npm packages and Nix builds. They also say the latest-version notice should wait until the public packages are confirmed available. If one automated publishing step fails, the recovery is to investigate and rerun the failed job—not to repeat the whole release process for a version that has already been tagged. ([Pi release instructions at commit `fb0fe823539f6d04850f6e34748c01f01f212e1f`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md).)

That gives me a reusable idea: **check the deliverable before sharing it, verify each distribution path, and decide how to recover from a partial failure.** But Pi's release instructions are not evidence that a particular release passed every check. They also do not tell me how a live Agent responds to slow requests, poor answers, or incidents. Those remain Chapter 19's service-operations questions.

<!-- lesson-layer: advanced -->

## Follow the candidate to the release channels

The source for this case is Pi's official release skill at commit [`fb0fe823539f6d04850f6e34748c01f01f212e1f`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md), the commit for tag `v1.7.0`. I checked it on 2026-12-02. It documents a procedure; I did not execute a release.

First, the instructions call for a local, unpublished release build. They specifically say to test it from outside the repository so that it cannot accidentally use files from the developer's working copy. That detail catches a subtle mistake: a program may appear to work because it is quietly borrowing a dependency or generated file that will not be inside the published package.

The resulting Node and Bun distributions get quick checks such as startup, version display, model/account listing, and a real prompt using the intended provider. The release script also runs the project's checks, test suite, and a packed-install check before it tags the release. This makes the candidate resemble what users install, while still checking the source project itself. The procedure says that skipping tests is only for a known machine-load issue and requires approval; it is not the default shortcut. ([Pi release instructions at the pinned commit](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md).)

The release script then prepares the version commit and pushes a tag. In the documented workflow, that tag starts automation. The npm path publishes packages, checks that each public package is available at the tagged version, and only then updates Pi's latest-release marker. In parallel, a Nix build checks the tagged source; the `stable` channel advances only when that build succeeds. The instructions say a failed Nix build leaves `stable` on its previous release. Because a tag cannot be fixed in place, the documented recovery is to fix the main branch and include the fix in a later release. ([Pi release instructions at the pinned commit](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md); [Pi `v1.7.0` release](https://github.com/earendil-works/pi/releases/tag/v1.7.0), checked 2026-12-02.)

```mermaid
sequenceDiagram
    %% visual-id: pi-release-gates
    accTitle: Pi's documented release checks and distribution paths
    accDescr: The maintainer builds an unpublished candidate and checks the Node and Bun outputs. If those checks pass, the maintainer runs Pi's release script, which runs project checks, the test suite, and a packed-install check before preparing and pushing a version tag. The tag starts CI release jobs. In parallel, one path publishes npm packages; CI then checks that the exact versions and package archives are available before updating Pi's latest-release marker. Only an npm publish or announcement failure enters the documented repair-and-rerun path. The other path builds the tagged source for Nix, advancing the stable branch only on success; on failure it keeps the previous stable version and ships a fix in a later release. This is a source reconstruction, not a record of a completed v1.7.0 run.
    actor Maintainer
    participant Local as Local release build
    participant Release as Release script
    participant CI as Release automation
    participant NPM as npm registry
    participant Marker as Latest release marker
    participant Nix as Nix stable channel
    Maintainer->>Local: Build unpublished candidate
    Local-->>Maintainer: Node and Bun artifacts
    alt Smoke checks pass
        Maintainer->>Release: Run checks, tests, packed-install check, then prepare release
        Release->>CI: Push version tag
        Note over CI: Tag starts distribution jobs
        par npm distribution
            CI->>NPM: Publish tagged package versions
            CI->>NPM: Check tagged versions and package archives
            NPM-->>CI: Report package availability
            alt Packages verified
                CI->>Marker: Update latest-release marker
            else Packages not verified
                Note over Marker: Keep previous release marker
            end
        and Nix distribution
            CI->>Nix: Build tagged source
            alt Nix build succeeds
                CI->>Nix: Advance stable channel
            else Nix build fails
                Note over Nix: Keep previous stable and ship a fix in a later release
            end
        end
        opt npm publish or announcement fails
            Maintainer->>CI: Fix issue and rerun the failed npm job
            Note over CI: Do not repeat the release script for the pushed tag
        end
    else Smoke checks fail
        Maintainer->>Local: Correct candidate and check again before tagging
    end
```

This procedure has more than one success condition. A tag can exist even when a publishing job still needs repair. The npm release marker waits for availability checks, while the Nix stable branch waits for a successful build. Those separate gates make the release state easier to understand than a single “done” checkbox. They also narrow the recovery action: retry a failed distribution job where possible, but use a future version when the tagged source itself needs a fix.

## A publishing failure is not a service rollback

Pi's instructions distinguish between a release that was not announced because a publication job failed, and a service version that has already been deployed to users. The first is a problem in distribution automation. The documented response is to inspect the failed job and rerun it after fixing the problem; the release script should not create a second release for the same pushed tag.

The second situation belongs to Chapter 19: if a live Agent causes harm or stops serving users, its operator may need to pause it or restore the previous application version. A release pipeline can produce an artifact; it does not, by itself, decide whether an online Agent is useful, safe, or available.

There is another evidence boundary here. The release skill tells me what maintainers are instructed to do. It does not show a run log proving that each step happened for Pi `v1.7.0`, nor that the release had no user-facing problems. I can analyze the gates and recovery policy from the source, but I should not convert instructions into a success report.

The useful takeaway is small: **make the release gates visible, check the actual artifact, verify each channel, and plan for partial failure. Then add the separate monitoring and recovery plan needed once people are using the Agent.**

## References

- Pi, [release instructions at commit `fb0fe823539f6d04850f6e34748c01f01f212e1f`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/.pi/skills/release.md), checked 2026-12-02.
- Pi, [`v1.7.0` release](https://github.com/earendil-works/pi/releases/tag/v1.7.0), released 2026-11-27; checked 2026-12-02.
- Google SRE, [Deployment Strategies for Product Launches](https://sre.google/sre-book/reliable-product-launches/), checked 2026-12-02; referenced by Chapter 19 for staged user-facing rollout, not as evidence about Pi's process.
