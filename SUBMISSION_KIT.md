# Submission kit

Use these drafts as starting points. Each article should reflect that author's actual contribution and experience. Replace the URL placeholders after the repository and article are public. Keep the article title/body and social post free of the prohibited event wording in the content guide.

## Title options

The detailed guide prompt asks for 20 options, each under ten words and mentioning Hindsight.

1. How Hindsight Caught a Risky Schema Drop
2. I Gave Schema Reviews a Memory With Hindsight
3. Hindsight Remembered Why Our Migration Failed
4. A Database Reviewer That Learns With Hindsight
5. How Hindsight Changed Our Migration Reviews
6. I Made Hindsight Remember a Failed Schema Rollout
7. What Hindsight Found in Our Old Migration
8. Why Our Migration Reviewer Needed Hindsight
9. Hindsight Turned One Rollback Into Better Reviews
10. What a Failed Migration Taught Hindsight
11. Hindsight Helped Us Catch a Dangerous Column Drop
12. How Hindsight Recalled a Past Database Failure
13. The Migration Review Hindsight Made More Specific
14. A Safer Schema Review With Hindsight
15. How Hindsight Changed One Release Decision
16. I Built a Hindsight Migration Reviewer
17. Hindsight Caught a Risk in Our Schema Change
18. Why Hindsight Matters in Database Migrations
19. Hindsight Made Our Migration Review More Specific
20. A Failed Schema Drop Made Hindsight Useful

## Article outline for each member

Target 1,200–1,500 words to fit the ranges in the guide. Write in first person from the work that member actually did.

- Hook: an old application worker still reading a field after a migration drops it.
- Explain the workflow: a migration review can use verified rollout history stored in Hindsight.
- Show the system: the Migration Analyst, History Scout, BAND room handoff, and Hindsight bank.
- Include real snippets from the repository and explain the `baseline`, `review`, and `outcome` commands.
- Compare baseline output with the memory-backed output for the same migration.
- Explain what the team learned, one failure or limitation, and what a human still decides.
- Add a BAND room screenshot, Hindsight memory screenshot, and a small architecture diagram.
- Include the required Hindsight GitHub, docs, and agent-memory links.

Do not repeat the content prompt's future-state assumption if it would make the article claim features that are not implemented. The article should describe the working code and its real limits.

## LinkedIn post template

Keep the first two lines free of links and hashtags. Keep the complete post under 800 characters and put 3–5 hashtags on the final line.

```text
A schema migration can look safe while an older worker still depends on the field being removed.
Our migration reviewer checks a proposed change against verified rollout history.

The Migration Analyst sends the change to a separate History Scout. The Scout recalls related cases from Hindsight, then the Analyst returns the evidence and a concrete pre-release check.

We compare a baseline review with the same review after memory retrieval. A release engineer still makes the final decision.

Project: [PUBLIC REPOSITORY URL]
#AIAgents #Hindsight #AgentMemory
```

After publishing the article, add its URL as the first comment on the LinkedIn post. Add the Hindsight GitHub link in a comment as the guide requests. Tag Code.in in the article and LinkedIn post.

## Three-minute team video script

**0:00–0:25 — Intro**

Show the BAND room and introduce the Migration Memory Reviewer: “We built a reviewer that can use verified outcomes from past schema rollouts.”

**0:25–0:55 — The problem**

Show the synthetic `CASE-001`: a column was removed while old workers still read it, so the rollout failed and was rolled back.

**0:55–1:25 — Baseline**

Send the sample `baseline` command. Point out that it gives general compatibility checks without retrieving team history.

**1:25–2:15 — Memory-backed review**

Send the identical migration with `review`. Keep the room timeline visible as Migration Analyst mentions History Scout, the Scout queries Hindsight, and the Analyst returns the recalled case and a specific check.

**2:15–2:40 — Verified learning**

Send an `outcome CASE-002 ...` command only after describing the verified result. Show the Scout retaining it in Hindsight.

**2:40–3:00 — Takeaway and limit**

Explain that memory helps the reviewer reuse prior outcomes; a human still decides whether a migration can proceed. Mention that the demo uses synthetic cases.

Record at 1080p, use readable terminal/room text, and publish the team video publicly on YouTube with a 16:9 thumbnail.

## Submission checklist

- [ ] Public GitHub repository with setup steps, architecture, Hindsight usage, BAND handoff, and synthetic-data limitation.
- [ ] One English public article per team member; aim for 1,200–1,500 words.
- [ ] One LinkedIn post per team member under 800 characters, each linking the public project repository.
- [ ] Article URL in the first LinkedIn comment; Hindsight GitHub link in a comment.
- [ ] Article link post on one of the subreddits listed in the content guide.
- [ ] Code.in tagged in each article and LinkedIn post as requested.
- [ ] One team video, 2–5 minutes, public on YouTube; show the BAND handoff and live memory comparison.
- [ ] Do not publish claims about production use, measured savings, or accuracy unless the team has evidence for them.
