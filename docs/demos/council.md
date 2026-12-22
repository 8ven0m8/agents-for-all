# Demo: the Democratic Council

Full, unedited transcript of one run on 22 December 2026. The chair ran on Claude Sonnet 5.6 and the four members on Claude Haiku 5.5. A small script passed each turn to the next agent. The members worked without web access, so they marked the figures they couldn't check as unverified.

QUESTION FROM THE DEVELOPER: Should a solo developer launch an open-source project on Hacker News first, or build an audience first?

## ROUND 0: FRAMING (Chair)
ROUND 0: FRAMING

MOTION
A solo developer with a usable open-source project and no significant existing audience should launch it on Hacker News now, rather than delay the launch to build an audience first.

  For: launch on Hacker News first, and build an audience from what follows.
  Against: build an audience first, and launch on Hacker News later.

CONTEXT

Assumptions (the question did not specify these):
  1. The project works, and a stranger can install and try it from the README.
  2. The developer has little or no following, mailing list or community.
  3. The developer works alone, so promotion, support and coding compete for the same limited time.
  4. The goal is real users, useful feedback and possibly contributors, not revenue or fundraising.
  5. There is no fixed deadline, competitor or launch event forcing the timing.
  6. The project is of plausible interest to Hacker News readers, such as a developer tool or technical library.
  7. "Build an audience first" means a bounded period of about 1 to 3 months of public writing, demos and direct outreach, not an open-ended wait.

Background claims (unverified):
  - Hacker News has a "Show HN" format intended for projects people can try. (unverified)
  - Front-page exposure can bring a short burst of traffic, but most submissions get little attention. (unverified)
  - A later repost or second launch may be acceptable in some circumstances, especially if the first got little attention. (unverified)

Constraints
  - No paid promotion is assumed.
  - No vote solicitation or coordinated upvoting. An "audience" here means interested readers and users, not people mobilized to push a post.

DECISION CRITERIA
A good choice does the following:
  1. Learning: gets feedback from people outside the developer's circle soon enough to shape the project.
  2. Reach: gives the project a fair chance of being found by likely users.
  3. Retention: turns attention into continued use, issues or contributions, not only stars or visits.
  4. Cost: is manageable for one person, including the support load after a launch.
  5. Reversibility: leaves room to try again or change course if the first attempt fails.
  6. Integrity: relies on honest claims about the project and no vote manipulation.

Success is judged over an assumed 90 days from the decision. The developer should set target numbers for users, returning users and outside issues or pull requests before acting.

The motion is framed. Round 1 would open with the Optimist, followed by the Skeptic, Realist and Ethicist. As requested, I am stopping after Round 0.

## ROUND 1: OPENINGS
### Optimist
POSITION: Launch on Hacker News now as a Show HN, and treat the launch as the first step of building an audience, not a reward for having one.

WHY IT CAN WORK:
1. Feedback arrives in hours, not months. Outside users and critics will show what the README hides, which beats a 1 to 3 month private build that may polish the wrong things.
2. Show HN fits this project. Its premise is "here is something you can try," and assumption 1 says a stranger can already install it from the README.
3. A flop is cheap and reversible. The project stays online, and a later repost may be allowed if the first got little attention (unverified; check current HN rules).
4. Audience building goes better with something to point to. Writing and outreach have more to work with once there is a working tool and early feedback.

RISKS I ACKNOWLEDGE:
- Most launches get little attention. Mitigation: set 90-day targets for users, returning users and outside issues now, and treat a quiet launch as data.
- Support load after a traffic spike. Mitigation: publish known limitations in the README and cap daily support time.
- Overclaiming draws hostile replies. Mitigation: describe what the project does and does not do, and make no requests for votes.

SMALLEST NEXT STEP: Before posting, have one person outside the developer's circle install from the README and report where they got stuck. Fix those points, then post a Show HN with a two-sentence description and a demo link.

VOTE: For, 60% confidence (my estimate, not a measured figure). I would move to Against if the outsider install test fails, because a broken first impression is the one thing a single launch cannot recover from.

### Skeptic
POSITION: Against launching on Hacker News now as the first move, because the first launch is the one hardest to repeat, and the project's install path is not yet shown to work for a stranger.

KEY CONCERNS:
1. FATAL: Assumption 1 is unverified. If a stranger cannot install and run the project from the README within a few minutes, a Show HN post converts attention into abandonment, and early comments will record that failure. Nothing in the framing shows this has been tested.
2. SERIOUS: Launch is a short, concentrated burst. Front-page traffic is brief, and most submissions get little attention (unverified). The developer alone must answer questions, fix bugs and triage issues during the same days, which the 90-day plan does not budget for.
3. SERIOUS: The motion's "build an audience first" is bounded to 1 to 3 months, so the cost of waiting is small. The benefit of launching now is not shown to outweigh the cost of a weak first impression.

HIDDEN ASSUMPTIONS: The README is sufficient for a cold reader; the project's niche matches Hacker News readers; the developer can respond to comments for about 24 hours; a later repost would be accepted (unverified).

WHAT WOULD CHANGE MY MIND: Five people outside the developer's circle install and reach a working first result from the README, unaided, within about 15 minutes each. Or the developer shows comparable Show HN posts in this niche that drew real usage, not only visits.

SAFEGUARD OR TEST: Spend 2 weeks on a fresh-machine test with 5 outside users and fix every stall they hit. Set targets now, as my proposal, not established figures: for example, 20 unique installs, 5 returning users and 2 outside issues or pull requests by day 90. Then post on a weekday morning with 24 hours of availability reserved.

VOTE: Against, 65% confidence. I would move to For if the install test passes and the developer reserves launch-day availability. I am not opposed to Hacker News as a channel, only to launching before the first-run experience is proven.

### Realist
ROUND 1: REALIST (opening position)

POSITION: The developer should launch on Hacker News now, after a short readiness gate of about 2 weeks, because a launch is cheap and reversible, while building an audience first tends to stall on the same packaging problems.

FEASIBILITY: The developer works alone with limited time. A Show HN launch costs one post, a few hours of replies, and perhaps a day of fixes. Audience-building first costs one to three months of hours with uncertain payoff. The working code already exists, so the gap is packaging: install, README, demo.

LIKELY OUTCOME (estimates, unverified): Most Show HN posts get little attention. My estimate is under a 15% chance of front-page exposure. A typical result is tens to low hundreds of visits and a handful of trials. Suggested 90-day targets: 20 outside installs, 5 returning users, 2 outside issues or pull requests. Retention, not traffic, decides whether the launch was worth it.

CONSTRAINTS & DEPENDENCIES: Support load competes with coding time. A rough first impression is hard to undo. Check Hacker News's current rules on reposts and self-promotion before posting (unverified: I have not checked them).

WHERE OPTIMIST/SKEPTIC ARE RIGHT: Not yet spoken.

PRACTICAL PLAN:
1. Days 1–14: test a clean install from the README on a fresh machine, add a 60-second demo, list known limitations, and write the targets above down.
2. Launch: post Show HN on a weekday morning with no vote requests, then answer comments for 4–6 hours.
3. Checkpoint at day 30: compare outside installs and returning users with the targets. If close, keep going. If far below, fix the most-reported friction, and consider a second post only after a substantial change.
Stop criterion: if there are no outside users by day 90, pause promotion and reassess whether the project fits its audience.

VOTE: For, 60% confidence, conditional on the readiness gate being met first.

### Ethicist
POSITION: Launching on Hacker News now is ethically sound if the post is honest and no one is recruited to vote, so the ethical risk lies in how the launch is carried out rather than in the timing.

WHO'S AFFECTED: The developer (time, reputation, burnout). HN readers (attention, and a fair chance to evaluate the tool). Future users who install based on the README. Other submitters whose posts are displaced. Future contributors who inherit whatever the launch promised.

ETHICAL ASSESSMENT:
1. CONCERN: Early users trust the README and the launch description. If the project is rough, the post should say so (known limits, unfinished parts, supported platforms), or strangers bear the cost of discovering problems the developer already knew about.
2. CONCERN: Support load is an ethical matter as well as a practical one. A launch creates implied commitments. If the developer cannot respond to issues within the 90-day window, that should be stated openly, not left to users to discover.
3. PREFERENCE: Launching first versus building an audience first is a strategic choice. Reasonable people differ, and neither path is more moral by default.
4. LINE (not triggered by the motion as framed): Asking friends or contacts to upvote, or any coordinated push, would deceive the community about the post's real support. The motion excludes this. If it enters the plan, I will flag it.

HOW TO MAKE IT MORE RIGHT: Post as Show HN with a plain, accurate description and an explicit list of limitations. Publish a support expectation (for example, "I respond to issues within a few days; I am one person"). Set the 90-day targets in advance, and state publicly that no votes will be solicited.

VOTE: For, 65% confidence. The vote is conditional on the honesty and support-expectation measures above being part of the launch.

## ROUND 2: CROSS-EXAMINATION (Chair)
ROUND 2: CROSS-EXAMINATION

1. What must be proven before launch?

Skeptic: Why are five outside testers and 15 minutes (your proposed thresholds) necessary? Would four successes out of five still block the launch?

Optimist: Can one successful outsider install answer the Skeptic's FATAL concern? If not, what stronger gate would you accept?

Realist: Does your fresh-machine test require people outside the developer's circle? State the pass or fail condition.

2. How recoverable is a weak launch?

Optimist and Realist: If reposting is restricted (unverified) and early comments record a broken install, what makes this launch reversible?

Skeptic: Apart from installation failure, what lasting harm would a quiet or poorly received launch cause?

3. What does waiting buy?

Skeptic: What could one to three months of audience building deliver that a two-week readiness test could not?

Realist: What supports your claim that audience building tends to stall on packaging problems (unverified)?

Ethics check

Ethicist: No ⚑ ETHICAL FLAG has been raised. Are honest limitations and a stated support expectation binding conditions of your For vote? Would a gate of up to two weeks, followed by launch, satisfy them, or must anything else change?

All: If the motion read "launch after passing a defined install test, within about two weeks," what objection would remain?

### Answers
### Optimist
Optimist, Round 2

One outsider install does not answer the Skeptic's FATAL concern, and I concede that. The gate I would accept is at least 4 of 5 outside testers reaching a working first result from the README within 15 minutes, with any stall they hit fixed and retested by a tester who got stuck. Four of five with no fix is not a pass.

On reversibility, if reposts are restricted (unverified), the launch is less reversible than I claimed. The code and README can be fixed within days, but the first impression cannot be undone. That is the strongest point against me, and it is why the gate matters.

Ethics: yes, honest limitations and a stated support expectation are binding conditions of my For vote. A gate of up to two weeks satisfies them.

Concessions: my 60% is a judgment, not a measured figure, and the Realist's under-15% front-page estimate is also unverified.

Remaining objection: the developer's 90-day support capacity is unproven. Testers may be recruited, but they must not be asked to post, upvote or comment.

### Skeptic
SKEPTIC, ROUND 2

Q1 (five testers, 15 minutes): These are my proposed thresholds, not established figures. Four of five would not automatically block. I would accept a pass if every failure is fixed and a new outside tester then gets through unaided. The gate is a stranger reaching a working first result. A documentation stall is fixable. A broken dependency or platform failure is blocking.

Q2 (lasting harm): Beyond install failure, a weak thread stays searchable and can colour first impressions. A repost may be restricted (unverified). A flat launch can also drain the developer's motivation. These harms are real but modest, and reversibility is strong if the install works.

Q3 (what waiting buys): Waiting could build a tester network, a demo, and write-ups. A two-week test cannot produce audience or retention evidence. My objection is about sequencing, not about audience.

Concessions: I accept the Ethicist's honesty and support conditions as binding. The strongest point against me is the Optimist's: a delay with no fixed end can become no launch at all. The gate answers this only if it has a date.

Remaining objection to the revised motion: the install test must have written pass and fail criteria, and outside testers must run it, not the developer. If that holds, I would vote For.

### Realist
ROUND 2, REALIST

Q1 (outside testers): Yes. My "fresh machine" test can be run by the developer alone, so it misses the stalls a stranger hits. Pass: at least 4 of 5 outside testers reach a working first result from the README, unaided, within about 15 minutes. Fail: 2 or more fail, or any failure shows a systematic gap. Fix and retest with new testers. One failure from an unusual setup is not a block if it is documented.

Q2 (packaging stalls, unverified): I have no base rate for this. It is judgment, not evidence. I concede it.

Q3 (reversibility): "Cheap and reversible" depends on a repost being allowed, which I have not checked (unverified). If reposts are restricted, the Skeptic is right that this is a one-shot launch.

Strongest point against me: the Skeptic's claim that a first Show HN is hard to repeat. My under-15% front-page estimate and "tens to low hundreds of visits" are my own guesses, unverified, and my For vote rests on them. My vote is conditional on the gate.

All (remaining objection): The two-week gate is still a guess. The motion also does not say who tests, and passing an install test does not help if the project does not fit Hacker News readers. I would accept the reworded motion with a fit check added. Honest limitations and a stated support expectation are binding conditions of my vote, and the gate satisfies them only if both appear in the README and the post.

### Ethicist
ETHICIST, Round 2

Chair's question on binding conditions: Yes. Honest limitations and a stated support expectation are binding. They are what make my For vote defensible. A gate of up to two weeks, followed by launch, satisfies them if the gate is defined and passed in advance. Two additions: "outside" testers must truly be outside the developer's circle, since counting friends misrepresents the evidence; and if the gate fails, the developer should fix the stalls rather than post a known-broken install.

Strongest point against me: disclosure does not cure a broken install. A README that admits a failing step is honest, but strangers still pay the cost of trying it, and early comments are hard to reverse. I leaned too hard on honesty as the fix. I concede that honesty is necessary but not sufficient, so the install gate is an ethical requirement, not just strategy.

Remaining objection to the reframed motion: none I would hold as an ethical line. One thing to watch: the 90-day targets are proposals, not measured figures. Missing them must not tempt anyone to inflate the counts. On the reframed motion I would vote For, at about 70% confidence.

## ROUND 3: MOTION PUT TO THE VOTE (Chair)
ROUND 3: AMENDED MOTION

A solo developer with a usable open-source project and no significant audience should set a launch date about two weeks out and post a Show HN only after passing this gate:

1. At least 4 of 5 testers outside the developer's circle reach a working result from the README, unaided, within about 15 minutes.
2. Every observed stall is fixed or, if peculiar to one setup, documented. Fixes are retested by new testers.
3. Fit with Hacker News readers is checked against a written criterion.
4. README and post state limitations and support expectations.

If the gate fails, fix and reschedule.

CHANGES
- "Launch now" became a dated, conditional launch.
- Added testing, fit and honesty requirements.
- No reliance on reposting (rules unverified).

Testers must not be asked to post, upvote or comment. Thresholds are judgments, unverified.

## ROUND 4: VOTES
### Optimist
VOTE: For, 70% confidence.

Reason: The gate keeps the benefit of early outside feedback and removes the broken-install risk that worried me most.

Changed: Yes, on sequencing. I moved from "launch now" to "launch after the gate," because the Skeptic's install test showed that a stranger's first result matters more than launch speed. The thresholds (4 of 5 testers, 15 minutes) are unverified judgments.

### Skeptic
VOTE: For, 70% confidence. Reason: the gate now requires outside testers, written pass/fail criteria, and a fit check, which answers my FATAL install concern. Changed mind: the Optimist's 4-of-5 gate, and the rule that outsiders, not the developer, run the test. Thresholds are unverified judgments. The two-week date must hold, or the launch drifts into never.

### Realist
VOTE: For, 70% confidence.

Reason: The dated, conditional gate now binds the launch to outside testing, a fit check and stated limits, which my earlier For left vague. The thresholds (4 of 5, 15 minutes, 90-day targets) are unverified judgments, and the repost rule is unchecked.

### Ethicist
VOTE: For, 75% confidence.

Reason: The gate tests the first-run experience with outside people before anyone is exposed to it, and the honesty and support conditions are written in.

What changed my mind: I had treated honest disclosure as enough. Round 2 showed that a README can admit a broken step and strangers still pay the cost, so the install gate is an ethical requirement, not only strategy.

Unverified: the thresholds (4 of 5 testers, 15 minutes, 90-day targets) are judgments, not measured figures.

## VERDICT (Chair)
═══ COUNCIL VERDICT ═══

MOTION (as amended in Round 3)
A solo developer with a usable open-source project and no significant audience should set a launch date about two weeks out and post a Show HN only after passing this gate:

  1. At least 4 of 5 testers from outside the developer's circle reach a working result from the README, unaided, within about 15 minutes.
  2. Every observed stall is fixed or, if peculiar to one setup, documented. New testers retest the fixes.
  3. Fit with Hacker News readers is checked against a written criterion.
  4. The README and post state limitations and support expectations.

If the gate fails, fix and reschedule.

RESULT: Passed. For 4, Against 0, Abstain 0. No tie-break needed.
  Optimist 70%, Skeptic 70%, Realist 70%, Ethicist 75%

DECISION
Launch on Hacker News before trying to build a sizable audience, but only once outsiders have shown they can get the project working. Set a date about two weeks out and use the time to pass the gate.

KEY REASONS
  1. A stranger's first result matters more than launch speed. A broken install costs users their time, and a weak first impression may be hard to undo.
  2. A short gate keeps the benefit of early outside feedback without relying on a second launch being allowed (repost rules unverified).
  3. Honest limitations are necessary but not sufficient. Disclosing a broken step does not spare the people who run into it.

DISSENT
No member voted against the amended motion. The strongest reservations still stand:
  - The Skeptic's original case: a first Show HN may be hard to repeat, and waiting 1 to 3 months could build testers, demos and write-ups first.
  - The Realist's caution: passing an install test does not show that Hacker News readers will want the project.
  - The Optimist's concern: the developer's ability to support users over 90 days is unproven.

The vote does not show that launching first produces better retention than building an audience first. The council had no evidence either way.

CONDITIONS AND SAFEGUARDS
  - No ethical flag was raised.
  - Never ask testers or anyone else to post, upvote or comment in support of the launch.
  - Testers must be outsiders, and pass/fail criteria must be written before testing.
  - A broken dependency or platform failure blocks the launch.
  - Do not inflate counts if targets are missed.
  - Hold the date. If the gate fails, set a new date immediately (Chair's suggestion, not voted on).
  - The tester count, pass mark and time limit are judgments (unverified).

NEXT STEPS
  1. Pick the launch date. Write the pass/fail rules, the Hacker News fit criterion and the support expectation.
  2. Check Hacker News's current Show HN, repost and self-promotion rules (unverified).
  3. Add a short demo and a list of known limitations to the README.
  4. Run the outsider test, fix stalls and retest with new testers.
  5. Set 90-day targets. Proposed in debate: 20 outside installs, 5 returning users, 2 outside issues or pull requests (unverified as realistic benchmarks).
  6. Post when the gate passes, with time reserved to answer comments and fix problems that day.
  7. Review at day 30 and day 90. If there are no outside users by day 90, pause promotion and reassess fit.

CONFIDENCE: Moderate consensus. The vote was unanimous and the members' average stated confidence is about 71%, but the thresholds, traffic expectations and repost assumption remain unverified.

Final call rests with the developer.
