<p align="center">
  <img src="assets/scout.png" alt="S.C.O.U.T. Logo" width="160">
</p>

<h1 align="center">S.C.O.U.T.</h1>

<p align="center">
  <strong>Systematic Cyber Operations &amp; User Tracking</strong><br>
  An autonomous safety system that helps Roblox communities find inappropriate accounts before they cause harm.
</p>

<p align="center">
  <a href="https://scout-system.onrender.com/">Website</a> ·
  <a href="https://github.com/The-Sapphire-Order/SCOUT-Extension-Chrome">Browser Extension</a>
</p>

---

## Impact So Far

<!-- SCOUT-STATS-START -->
| Metric | Count | Meaning |
|---|---|---|
| **Total Detections** | **29,976** | Accounts identified by S.C.O.U.T. |
| **Active Threats** | **24,368** | Flagged accounts that moderation has not removed |
| **Flagged Groups** | **672** | ERP and fetish groups in the flagged list |
| **Accounts Terminated** | **5,608** | Detected by S.C.O.U.T., later banned by Roblox |
<!-- SCOUT-STATS-END -->

*Statistics automatically synchronized with the S.C.O.U.T. Public API.*

---

## Table of Contents

- [Why Use S.C.O.U.T.?](#why-use-scout)
- [Background](#background)
- [Core Principles](#core-principles)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Risk Scoring](#risk-scoring)
- [Detection Vectors](#detection-vectors)
- [The Database](#the-database)
- [What Gets Logged](#what-gets-logged)
- [Removals and Appeals](#removals-and-appeals)
- [How Groups Get Flagged](#how-groups-get-flagged)
- [The Browser Extension](#the-browser-extension)
- [Community Panels](#community-panels)
- [Reliability and Backups](#reliability-and-backups)
- [Transparency](#transparency)
- [Usage Policy](#usage-policy)
- [FAQ](#faq)
- [The Team](#the-team)

---

## Why Use S.C.O.U.T.?

Roblox moderation cannot catch everything. Inappropriate accounts often leave flagged groups to look innocent, hide behind encoded bios, and surround themselves with other accounts like them. Checking all of that by hand means clicking through thousands of pages. S.C.O.U.T. does that work automatically.

- **It sees the whole network.** Group memberships, friend networks, and profile text are checked across Roblox, not just inside one community.
- **It warns you early.** Moderators and players see a warning before they interact with a flagged account or group.
- **It keeps growing on its own.** Automated crawlers find new accounts continuously, with no human operator.
- **It avoids false alarms.** Accounts are logged only when the evidence is strong. Uncertain accounts get a warning, not a log entry.
- **It is free.** No part of S.C.O.U.T. requires payment, now or later.
- **It leaves the decision to you.** S.C.O.U.T. gives moderators information. It never bans, kicks, or acts on an account itself.

---

## Background

S.C.O.U.T. started as a set of scripts run in a fixed order to cut the manual work of reviewing profiles, assets, and groups. Over time it became:

1. A website that wrapped those scripts in a usable interface.
2. Copies of that website, tuned for individual communities.
3. Integrations that let Roblox games use S.C.O.U.T. checks against bad actors.
4. A browser extension that shows safety information directly on Roblox pages.
5. An **autonomous system** that detects, logs, and expands its own database without a human in the loop.

Other systems exist in this space, such as TASE, Rotector, and EASI. Each works differently. S.C.O.U.T. differs in that it relies only on Roblox activity and only logs when its math says it is sure.

---

## Core Principles

> **"We don't log a user unless we're absolutely sure."**

- **Accuracy over volume.** Obvious accounts are logged. Uncertain or suspicious ones are not.
- **Roblox activity only.** S.C.O.U.T. does not scrape Discord servers or use Discord-to-Roblox linking services such as BloxLink. Other systems log users who were merely seen in Condo Discord servers or who joined a single flagged group. S.C.O.U.T. does not, because people join groups by accident.
- **Formulas over black boxes.** Decisions come from a published, deterministic formula. AI-based methods are limited to avoid false flags.
- **Accountable moderation.** S.C.O.U.T. supports human judgment. It does not issue blanket blacklists.
- **A small, trusted admin team.** Only a handful of administrators have full database access. They come from several safety groups covering Condo games, ERP account tracking, and online dating safety, and some have helped remove entire communities and assets.

---

## How It Works

Here is the life of a detection from start to finish.

1. **A sensor sees a user.** A person with the browser extension views a profile or a friends list, or a player joins a game that integrates S.C.O.U.T.
2. **A shadow scan runs.** The sensor checks how many flagged ERP groups the user is in. Only users in **5 or more** flagged groups are sent onward. Everyone else is ignored.
3. **The gateway scores the user.** The request reaches the Cloudflare edge engine. It calculates a risk factor from group memberships, flagged friends, and flagged phrases.
4. **A decision is made.** High scores are logged. Borderline scores are not, and the user only sees a warning.
5. **Crawlers expand the network.** Each logged account becomes a starting point. Hourly and 6-hourly crawlers look at their friends to find more accounts.
6. **Admins are notified.** Every addition is sent to administrators as a detailed report. Suspicious groups discovered along the way are queued for manual review.
7. **Maintenance keeps data clean.** A separate cleaner service removes terminated accounts weekly and refreshes group data every 12 hours.

---

## Architecture

S.C.O.U.T. is a distributed system. Work is split across several services so that one failure does not take everything down.

![S.C.O.U.T. Architecture](assets/architecture.png)

| Tier | Platform | Role |
|---|---|---|
| **Website** | Render | Moderation web tooling and group-ID cache distribution |
| **Client** | Extension, game integrations | Passive sensors that submit scan requests |
| **Edge Gateway & Ingestion** | Cloudflare Workers | Request validation, risk scoring, hourly pulse crawl |
| **Compute** | Render | Deep crawling, network analysis, fallback processing |
| **Maintenance** | Render | Weekly cleanup and 12-hour group cache compute |
| **Persistence** | Supabase (PostgreSQL) | Threat database and backups |
| **Output** | Discord webhooks | Admin alerts and human-review reports |

### Client Tier: Sensors

The extension, in-game integrations, and utility sites are collectively called **Global Sensors**. Each carries a built-in **shadow scanner** that screens activity quietly before any explicit scan. The sensors do not make decisions themselves. They only submit user IDs.

Scoring is kept off the client on purpose. The extension is open source, so any local scoring could be edited by a malicious user to log innocent accounts.

### Edge Gateway: Cloudflare Workers

Cloudflare is the "brain" of the system. It was chosen for speed and reliability.

- **Gateway API.** Receives requests from sensors, validates them, and passes them to scoring.
- **Risk Evaluation Worker.** Applies the risk formula and commits confirmed threats to the database.
- **Fast Scheduled Crawler (pulse scan).** Runs **every hour**. It picks a random logged user and examines the first **10 friends**. New ERP accounts are added and reported.

### Compute Tier: Render

- **Deep Network Crawler.** Runs **every 6 hours**. It pulls **10 random users** from the database and scans **100 of each user's friends**, scoring every friend in 5 or more flagged groups. Confirmed threats go back to the Cloudflare brain, which logs them. This is the main source of autonomous growth.
- **Group Association Auditor.** While crawling, tracks which groups the suspicious accounts share. A group with **5 or more** suspicious or confirmed accounts is sent to administrators for review.
- **Network Association Engine.** Analyzes how densely connected the accounts are.
- **Fallback Processing Node.** Takes over during heavy traffic or API exhaustion, so the system keeps returning flags.

### Maintenance Tier: Cleaner Node

A separate Render service with two responsibilities:

- **Weekly cleanup.** Goes through the whole database and removes accounts that Roblox has terminated. This was added after terminated accounts started cluttering moderation results.
- **12-hour group cache.** Computes a cache of flagged users' group memberships, rebuilt every 12 hours. Websites use it to show group memberships quickly.

### Website Tier

The main S.C.O.U.T. website and community panels read the group cache so results load quickly. Between rebuilds, newly flagged users are scanned individually and merged into the cache.

### Persistence: Supabase

A PostgreSQL database holds all flagged accounts and the data behind each decision. It is kept hidden and only the backend services can reach it.

---

## Risk Scoring

S.C.O.U.T. scores each account using probability-based math. The inputs are:

- Number of flagged ERP groups the account is in
- Number of friends who are likely ERP accounts (5 or more flagged groups each)
- Flagged phrases in the bio
- Flagged phrases in the display name or username

| Condition | Outcome |
|---|---|
| In **10 or more** flagged groups | Logged instantly and confirmed as an ERP account |
| Risk factor **1.00 or higher** | Logged as a confirmed threat |
| Risk factor **0.70 to 0.99** | May be logged as a threat |
| **40 or more** flagged accounts among the first 200 friends | Assigned a risk of **0.80** by the deep crawler |
| In fewer than 5 flagged groups | Not sent for scoring |

The 40-friend rule exists because some accounts avoid joining flagged groups to evade detection. Forty flagged accounts out of 200 friends is a very large number, and no false positives have been found from this rule so far.

The scoring formula is explained on the [official website](https://scout-system.onrender.com/).

---

## Detection Vectors

Every logged account records how it was caught.

| Vector | Meaning |
|---|---|
| `SHADOW_SCAN` | Caught by a sensor scan on any S.C.O.U.T. user's screen |
| `PULSE_CRAWL` | Caught by the hourly pulse scan |
| `DEEP_CRAWL` | Caught by the 6-hourly deep crawl |
| `MANUAL` | Verified by a human administrator |

Manual detections also carry a reason:

- **ACTIVITY.** Seen participating fully in inappropriate networks or conduct.
- **BIO.** Bio is extremely inappropriate and links the account to such networks.
- **ASSETS.** Owns or created inappropriate assets, such as audio, meshes, or images.
- **CLOTHING.** Created inappropriate fetish or kink clothing.

---

## The Database

- **Engine:** Supabase (PostgreSQL)
- **Capacity:** Roughly 3.15 million accounts, estimated from average row size
- **Stored per account:** date added, date of last visit, number of flagged groups, risk factor, number of flagged friends, bio and name flags, and detection vector

Those fields let administrators see exactly why an account was logged, which matters when reviewing an appeal.

**Autonomous additions are permanent.** Once the system logs an account, only an administrator can remove it. The reason is that many ERP accounts leave flagged groups to look clean, and S.C.O.U.T. keeps the record of their state at the moment of detection.

> *"Once logged, you'll always stay there."*

If a later re-scan shows an account is worse than before, its risk value is raised.

---

## What Gets Logged

An account can be added in any of these cases:

- Flagged by the autonomous system (shadow scan, pulse scan, or deep crawl)
- Verified as an ERP account by an administrator
- Widely known as a threat to child or women's safety around Roblox
- Creator of fetish clothing
- Creator of Condo game assets (audio, meshes, videos, textures, and so on)
- Staff of a Condo Discord server, with their Roblox account clearly linked
- Member of a verified, purely fetish or kink group (bulk-logged by an administrator)
- Actively taking part in Condo game communities, having clearly stated ownership of the account

**A note on groups.** One accidental group join is never enough for autonomous logging. Large ERP groups are not used to log members, because they hold many old, inactive, and innocent accounts. Only small, direct fetish or kink groups are used, and only after administrators confirm that most of the members seen there are ERP accounts.

---

## Removals and Appeals

An account is removed if:

- It was logged by mistake
- Its owner appealed successfully to an administrator
- It turns out to be an undercover account of another safety group

Undercover accounts go on an **ignore list**. They are never logged, but the deep crawler may still use them as reference points.

Removal is **never automatic**. The appeals process is thorough and expects accountability from the account owner.

---

## How Groups Get Flagged

The ERP group list is maintained **by hand**. Only administrators can add or remove groups.

A group may be flagged if it:

- Was openly promoted in a Condo server
- Was overrun by a large number of ERP accounts
- Creates fetish clothing assets
- Owns inappropriate assets such as Condo meshes or models
- Openly promotes fetishes or kinks
- Exists purely for ERP purposes
- Lists a Condo server in its socials
- Still holds many ERP accounts in a "Banned" role

A group can be removed if its owner was unaware of the unnatural growth, or if they respond to a notification and clean it up.

Groups surfaced by the deep crawler are never flagged automatically. They are sent to administrators for review.

---

## The Browser Extension

The extension is the most widely used part of S.C.O.U.T. and is free for anyone. It is open source and is also one of the system's sensors.

**Source and install details:** [SCOUT-Extension-Chrome](https://github.com/The-Sapphire-Order/SCOUT-Extension-Chrome)

### Availability

- **Chrome-based browsers** (Chrome, Edge, Brave, Opera GX, DuckDuckGo): manual install from GitHub.
- **Firefox:** install from the official Mozilla add-ons store. It runs on the same code with a different manifest version.

The Chrome Web Store is not used because S.C.O.U.T. is a zero-funded project and the store charges a developer fee. The full source is public so anyone can inspect it.

### Features

| Feature | What it does |
|---|---|
| **Profile Badge** | Shows a risk badge under the user's name on their profile |
| **User List Badges** | Badges users in Friends, Followers, Following, and Requests lists |
| **Group Page Badges** | Marks flagged groups with a "Dangerous Group" badge |
| **Auto-Show Warnings** | Opens a threat report when you visit a flagged profile |
| **Group Warnings** | Opens a warning when you visit a flagged group |
| **Terminated Friends** | Shows how many of a user's friends have been terminated |

If pop-up warnings are turned off, an exclamation icon still appears on logged profiles and groups.

### Safety badges

| Badge | Flagged groups |
|---|---|
| **SAFE** | 0 |
| **SUSPICIOUS** | 1 to 4 |
| **MODERATE RISK** | 5 to 9 |
| **HIGH RISK** | 10 or more |

A badge shows how many flagged groups someone is in. It is a signal, not a verdict. Being on the flagged-user list is a separate, stronger result.

### Known issue

Extensions that heavily change the Roblox layout, such as RoPro and RoGold, can clash with S.C.O.U.T.'s list and group badges. If pages behave oddly, turn off **User List Badges** and **Group Page Badges** in the S.C.O.U.T. settings, or pause the other extension while reviewing accounts.

---

## Community Panels

S.C.O.U.T. also provides fine-tuned web panels for participating communities, giving moderators a dedicated toolset with isolated traffic. Contact the team through the official website to learn more.

---

## Reliability and Backups

- **Distributed design.** Cloudflare, Render, and Supabase are separate platforms, so a single failure or attack does not bring the whole system down.
- **Daily backups.** The entire database and schema are backed up automatically every day.
- **Fallback node.** A secondary Render node keeps returning flags during high traffic or API exhaustion.
- **Rate-limit awareness.** Crawlers are throttled to stay inside Roblox API limits.

---

## Transparency

Administrators receive Discord reports for:

- Database additions, with method, risk factor, and contributing signals
- Database removals, and who made them
- Manual additions, and who made them
- Suspicious group networks found by deep crawls
- System health notices

S.C.O.U.T. keeps **no logs** of extension downloads, extension usage, or similar client activity.

---

## Usage Policy

- **Free for everyone.** No part of S.C.O.U.T. requires payment. Beware of anyone claiming otherwise.
- **Never for targeting individuals.** Use for harassment or targeting is prohibited, and access can be revoked.
- **Fair use.** Abuse of request limits may disable service for the responsible community.
- **Official sources only.** Contact from S.C.O.U.T. always links the official website. Any other site claiming to be S.C.O.U.T. is impersonation.
- **Discretion.** Communities that use S.C.O.U.T. are not named publicly by default, so bad actors cannot learn which communities use safety tools and try to bypass them.
- **Open source.** Extension code may be modified for personal use, but it may not be re-uploaded and presented as someone else's work.

---

## FAQ

**Does S.C.O.U.T. ban people?**
No. It informs moderators. Every action is a human decision.

**Can I be logged for joining one bad group by accident?**
No. Autonomous logging requires multiple signals, and a single group is never enough.

**Does it use Discord data?**
No. Only Roblox activity is used.

**What if I was logged by mistake?**
Appeal to a S.C.O.U.T. administrator. Wrongly logged accounts are removed.

**Why can't the system remove accounts by itself?**
Autonomous removal would let accounts clear their record by quietly leaving groups. Only administrators can remove accounts, after review.

**What does it cost?**
Nothing.

---

## The Team

S.C.O.U.T. is developed and maintained by **The Sapphire Order**, a community of safety-focused groups. For security reasons, individual contributors are not named.

<p align="center">
  <img src="assets/sapphireorder.png" alt="The Sapphire Order" width="55">
</p>
<p align="center">
  <img src="assets/signature.png" alt="The Sapphire Order" width="200">
</p>
