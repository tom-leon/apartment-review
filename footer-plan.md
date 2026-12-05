# Footer plan — apartment-review (Vue)

## Goal

- Every page ends with a small footer: Home · About · Contact · Report a review · Terms · Privacy, and the credit "Addresses from OpenStreetMap".
- Four new pages behind those links. Three are plain text; Contact is a box that emails the site's owner.
- A signed-in visitor can send a feature idea in under a minute.
- Anyone unhappy with a review has an obvious place to say so, once signed in. It commits the site to nothing.
- No change to the server or the database. No new paid service. No new package.

## Decide first

- Twelve product decisions. **Eight are answered by the owner; four wait.** Each waiting one has a recommended answer.
- Everything below this section is drawn for the recommended answers.
- 🔲 = waiting for an answer · ✅ = answered.

### ✅ 1. What the footer holds

- **Decided by the owner, 2026-12-03:** links to About, Contact, Report a review, Terms and Privacy, plus the credit line "Addresses from OpenStreetMap".

### ✅ 2. How a Contact message reaches the owner

- **Decided by the owner, 2026-12-03:** by email, through a form service. No server work.
- Which service is a build choice: Formspree (*Decisions you can still flip*, 1).

### ✅ 3. No "By posting you agree to the Terms" line in the review popup

- **Decided by the owner, 2026-12-03.**
- What it means: the Terms are the site's published rules. No reviewer is asked to agree to them.

### ✅ 4. A review may name people and agencies

- **Decided by the owner, 2026-12-04.**
- What it means: a review that names someone is the kind a legal complaint is most likely about (*What "Report a review" does, and what it does not*).

### ✅ 5. The Terms promise nothing about hiding or removing a reported review

- **Decided by the owner, 2026-12-04.**
- The Terms say only: reports are read, and the site alone decides what stays.

### ✅ 6. The pages name a business as the one that runs the site

- **Decided by the owner, 2026-12-04.** The name itself is question A.

### ✅ 7. The Terms name Victoria's law

- **Decided by the owner, 2026-12-04.**

### ✅ 8. Only a signed-in visitor can send a Contact message

- **Decided by the owner, 2026-12-04:** "only logged in user can submit contact form".
- What it means: "Report a review" needs a Google account too.
- What it does not do: the check sits in the page. The form's address is public, so someone who reads the code can still post to it directly (*Found while planning*).

### 🔲 A. What is the business name?

- Needed in two sentences: "… is run by `<business name>`" on the Terms page and on the About page.
- Worth knowing: anyone can look up a registered business name, free, on the government's [ABN Lookup](https://abr.business.gov.au/) site. For a sole trader the entry shows the owner's own name.
- Until the name is given, the drafts carry `<business name>` and do not go live.

### 🔲 B. How does a visitor get from a new page back to the home page?

- **Today:** nothing on any page links home. The site name left the top bar on 2026-12-03 (commit `dc24e11`).
- **Recommended:** "Home" as the first footer link. One more link, no new screen part.
- **Other choice:** nothing; the browser's Back button.
- **Planned elsewhere, not built:** a site name in the top bar that links home ([search-plan.md:815](search-plan.md#L815)).

### 🔲 C. The rest of the review rules on the Terms page

- Each line is a proposal. Strike any.
  - Review only a home you have lived in.
  - Tell your own experience, honestly.
  - No phone numbers, email addresses or other private details of anyone.
  - No threats, abuse or hate.
  - No ads. No fake or paid reviews. No review of a place you own or manage.
  - You must be 18 or over to post.
- **Recommended:** all six, listed inside the Terms page.
- **Other choice:** the rules on a page of their own, with a sixth footer link.

### 🔲 D. The footer and the Contact page as sketched?

- Both sketches are under *Design*. Every word in them is a proposal.
- **The footer:** order Home, About, Contact, Report a review, Terms, Privacy; the credit at the end; no site name, no © line.
- **The Contact page:**
  - Four choices: "A suggestion", "Something is broken", "Report a review", "Something else". The first is picked when the page opens.
  - A message box (at most 2,000 characters), an optional email box, a Send button.
  - Not signed in: pressing Send shows "Sign in to send." and Google's sign-in button, the way the review popup does. What was typed stays.
  - Signed in: the email box starts filled with the account's email. It can be changed or emptied.
- **Recommended:** as sketched.

## Progress

![](https://img.shields.io/badge/PROGRESS-0%2F4_TASKS_DONE-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/STEPS-15%2F25-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/DECISIONS-8%2F12_ANSWERED-f0ad4e?style=for-the-badge) ![](https://img.shields.io/badge/LIVE-NOT_YET-d73a49?style=for-the-badge)

```
DECISIONS   🟩🟩🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜   8 / 12
TASKS       ⬜⬜⬜⬜   0 / 4
STEPS       🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩⬜⬜⬜⬜⬜⬜⬜⬜   15 / 25
```

| # | Task | Status | Steps |
|---|---|---|---|
| 1 | About, Terms and Privacy pages | ![](https://img.shields.io/badge/IN_PROGRESS-f0ad4e?style=flat-square) | 🟩🟩🟩🟩⬜⬜ 4/6 |
| 2 | Contact page | ![](https://img.shields.io/badge/IN_PROGRESS-f0ad4e?style=flat-square) | 🟩🟩🟩🟩🟩🟩⬜⬜ 6/8 |
| 3 | Footer on every page | ![](https://img.shields.io/badge/IN_PROGRESS-f0ad4e?style=flat-square) | 🟩🟩🟩🟩🟩⬜ 5/6 |
| 4 | Live checks, and two settings only the owner can change | ![](https://img.shields.io/badge/NOT_STARTED-d73a49?style=flat-square) | ⬜⬜⬜⬜⬜ 0/5 |

**Milestones**

- ✅ Plan written 2026-12-04, checked against the code (commit `f1bffc0`), the live site, and the published rules of Formspree, Google and OpenStreetMap.
- ✅ Eight decisions answered by the owner, 2026-12-03 and 2026-12-04.
- ✅ 2026-12-04: the About, Terms and Privacy pages open on the local site, with draft texts (Task 1 steps 1 to 4). Not committed.

- ✅ 2026-12-04: the footer is on every page of the local site, built ahead of Task 2 at the owner's ask: About, Terms, Privacy and the OpenStreetMap credit (Task 3 steps 1 to 5). Not committed.
  - "Contact" and "Report a review" join it when the Contact page exists (Task 2).
- ✅ 2026-12-05: the Contact page opens on the local site, and the footer has "Contact" and "Report a review" (Task 2 steps 3 to 6). Not committed.
  - 2026-12-05: the owner's Formspree form exists; the page posts to it (Task 2 steps 1 and 2).

**🟡 Next: the owner reads the three pages on the local site (Task 1 step 5).**

- `http://localhost:5273/about`, `/terms` and `/privacy`.
- Still needed from the owner:
  - The business name (question A). The drafts show `[business name]` where it goes.
  - Answers to B, C and D. "Yes to all three" is enough.
  - One real message from the local Contact page, signed in (Task 2 step 7).

---

## Architecture

- One footer part, added once to the app shell (the one file that draws what every page shares), so every page gets it.
- Four new addresses: `/about`, `/contact`, `/terms`, `/privacy`.
- About, Terms and Privacy are plain text, written straight into their page files.
- The Contact page sends the message from the visitor's browser straight to Formspree, a company that turns it into an email to the owner. The site's own server never sees it.
- Only a signed-in visitor can send (decision 8). The page itself checks who is signed in.
- "Report a review" is the Contact page, opened with "Report a review" already picked.
- A page opened from the footer starts at its top.

**Tech stack:** Vue 3 · vue-router 4 · PrimeVue 4.5.4 (RadioButton, Textarea, InputText, Button, Message) · Vitest · Formspree free plan.

**Spec:** the *Decide first*, *Why*, *What's true today* and *Design* sections of this file.

**Size (an estimate):** 7 new files, 5 edited, about 550 added lines.

- About 230 of them are tests, about 120 are the pages' words.
- The rest is the footer, the form and the styles.

**Reused, not rebuilt:**

- The thanks message above a form, as on the home page ([HomeView.vue:13-15](apartment-review-vue/src/views/HomeView.vue#L13-L15)).
- The tests' stand-in for the server ([HomeView.spec.ts:31](apartment-review-vue/src/views/__tests__/HomeView.spec.ts#L31)).
- A page that is only a template ([MyReviewsView.vue:1-5](apartment-review-vue/src/views/MyReviewsView.vue#L1-L5)).
- PrimeVue's own form parts, already shipped with the app.

---

## Why

Before this plan:

- No page says what may be posted, what the site stores, or who runs it.
- A visitor with an idea for the site has nowhere to send it.
- Someone unhappy with a review has no way to reach the owner.
- Google's rules for its sign-in button ask for a published privacy page, linked from the home page. There is none.
- OpenStreetMap's licence asks for a visible credit. There is none.

After this plan:

- One row at the bottom of every page leads to all of it.
- Feature ideas and bug reports land in the owner's inbox.
- A complaint about a review lands in the same inbox. What happens next is the owner's call.
- Google's and OpenStreetMap's asks are met.

## What's true today (checked 2026-12-04)

| Area | Fact | Evidence |
|---|---|---|
| Footer | None. The app shell ends after the page | [App.vue:66](apartment-review-vue/src/App.vue#L66) |
| Pages | Two addresses: `/` and `/my-reviews` | [router/index.ts:11-20](apartment-review-vue/src/router/index.ts#L11-L20) |
| Way home | No page links to the home page | [App.vue:49-65](apartment-review-vue/src/App.vue#L49-L65) |
| Typed-in addresses | The live site answers any address with the app, so `/terms` opens when typed | `curl -s -o /dev/null -w "%{http_code}" https://apartment-review.pages.dev/terms` → `200` |
| Contact | No address, form or email on the site. No code sends email | search of both apps for `smtp`, `mailto`, `webhook` → nothing |
| Kept at sign-in | Name, email, Google's number for the account. Nothing else from Google | [controllers/auth.py:62-64](apartment-review-fastapi/controllers/auth.py#L62-L64) |
| Kept with a review | Address, four ratings, the words (public). Unit number (never shown). The choice to show the date | [models/review.py:32](apartment-review-fastapi/models/review.py#L32), [models/review.py:61](apartment-review-fastapi/models/review.py#L61) |
| Cookie | One, named `session`, only to stay signed in, 14 days | [main.py:17](apartment-review-fastapi/main.py#L17), [test_auth.py:88](apartment-review-fastapi/tests/test_auth.py#L88) |
| Tracking | None: no visitor counting, no ads | [index.html:7-12](apartment-review-vue/index.html#L7-L12) |
| Other companies a visitor's browser reaches | Google (fonts and the sign-in button, on every page). OpenStreetMap (address search in the review popup) | [index.html:9](apartment-review-vue/index.html#L9), [index.html:12](apartment-review-vue/index.html#L12), [CreateReviewModal.vue:255](apartment-review-vue/src/components/CreateReviewModal.vue#L255) |
| Hosting | Cloudflare (pages), DigitalOcean in Sydney (server), Neon in Sydney (database, 6 hours of history) | [infra/index.ts:21](infra/index.ts#L21), [infra/index.ts:54](infra/index.ts#L54), [infra/index.ts:56](infra/index.ts#L56) |
| Deleting | "Delete my account" removes the account and every review it wrote | [controllers/auth.py:73-77](apartment-review-fastapi/controllers/auth.py#L73-L77) |
| Checking reviews | None. A review is public the moment it is posted | [routers/reviews.py:50](apartment-review-fastapi/routers/reviews.py#L50) |
| Hiding a review | A review whose `status` is not `published` shows nowhere. No screen changes it yet | [controllers/reviews.py:55](apartment-review-fastapi/controllers/reviews.py#L55) |
| Admin page | Being built in another chat, not committed: `/admin` can change a review's status or delete it | [admin.py:36-46](apartment-review-fastapi/admin.py#L36-L46) |
| OpenStreetMap credit | Shown nowhere | [search-plan.md:183](search-plan.md#L183) |
| Live site | 2 reviewed places, 2 reviews | `curl -s "https://apartment-review.pages.dev/api/apartments/recent?limit=20"` |
| The example site, ratemymanager.fyi | Footer: Contact Us, Blog, Terms & Conditions, Privacy Policy, Legal Guidelines. Contact is one message box (1,000 characters) and a Submit button | read 2026-12-03 |
| The example site's Terms | About 10,000 words from a United States template (it has sections on podcasts and sweepstakes), under New Jersey law | read 2026-12-03 |
| Three similar sites | Terms and Privacy on all three. Contact, About, FAQ or review rules on some | ratethelandlord.org, openigloo.com, ratemyagent.com.au, read 2026-12-03 |

**Changed since:**

- 2026-12-04: three more addresses on the local copy, not committed: `/about`, `/terms`, `/privacy` ([router/index.ts:21-35](apartment-review-vue/src/router/index.ts#L21-L35)).
- 2026-12-04: Google's sign-in button can add a second cookie, `g_state`, on the site's own address ([Google's guide](https://developers.google.com/identity/gsi/web/guides/automatic-sign-in-sign-out)). The Privacy draft names it.

## Design

### The footer

```
On a computer:

Home   About   Contact   Report a review   Terms   Privacy        Addresses from OpenStreetMap


On a phone:

Home   About   Contact   Report a review
Terms   Privacy
Addresses from OpenStreetMap
```

- Small text, one shade dimmer than the page's text. No box, no line above it, no site name, no © line.
- On a page shorter than the window it rests on the bottom edge.
- "OpenStreetMap" is a link to its copyright page.

### The Contact page

```
Contact

What is this about?
(•) A suggestion
( ) Something is broken
( ) Report a review
( ) Something else

Your message
┌──────────────────────────────────────────────┐
│                                              │
│                                              │
└──────────────────────────────────────────────┘

Your email (optional)
┌──────────────────────────────────────────────┐
└──────────────────────────────────────────────┘

[ Send ]
```

- With "Report a review" picked, the label over the box reads "Which review, and what is wrong with it?".
- Sent: "Thanks. Your message has been sent." shows above the form, and the box is emptied.
- Not sent: "Your message could not be sent. Please try again." What was typed stays.
- Empty box: "Write a message first." Nothing is sent.
- Not signed in: pressing Send shows "Sign in to send." and Google's sign-in button. Nothing is sent, and what was typed stays.
- Signed in: the email box starts filled with the account's email.
- No hint lines anywhere on the page.

### What each text page says

**Terms** (about 400 words, "Last updated" date under the heading)

1. What this is: a site where renters review homes they have rented in Australia. Run by `<business name>`.
2. Posting: sign in with Google. 18 or over. One review per home. A review appears at once; nobody checks it first.
3. The review rules: the list in question C, and "You may name people and agencies" (decision 4).
4. Your review: you are responsible for what you write. You let the site show it.
   - "Delete my account" removes it, with everything else you wrote.
   - To remove one review, ask through the Contact page.
5. The site may remove a review that breaks the rules.
   - It may also remove part of a review, such as a sentence, that is abusive, hateful, obscene or threatening, or that gives away private details. It never adds or changes words. The owner's idea, 2026-12-04; the wording is a draft.
   - Strong words about a home stay: a reviewer may say exactly how bad it was.
6. Reports: anyone signed in can report a review through "Report a review". Reports are read. The site alone decides whether a review stays (decision 5).
7. Reviews are their writers' opinions, not the site's. Do not choose a home on a review alone.
8. No guarantees: the site is free and may change, break or close.
   - It is not liable for loss from using it, as far as the law allows.
   - Rights under the Australian Consumer Law are untouched.
9. Changes: the date at the top shows the latest version.
10. The laws of Victoria, Australia apply (decision 7).
11. Questions: the Contact page.

**Privacy** (about 350 words, "Last updated" date under the heading)

1. Signing in keeps: your name, your email, Google's number for your account. Nothing else.
2. A review keeps: the address, the ratings and the words, all public.
   - The unit number, if given: kept, never shown to anyone.
   - The date: shown only if the box was ticked, and only the day.
3. Your name and email are never shown with a review.
4. One cookie, `session`, keeps you signed in for 14 days. Google's sign-in button can add a second, `g_state`. No ad cookies, no visitor counting.
5. Other companies involved, and what reaches each:
   - Google: fonts and the sign-in button load from Google on every page.
   - OpenStreetMap: what is typed into the address box.
   - Cloudflare: delivers the pages.
   - DigitalOcean (Sydney): runs the server.
   - Neon (Sydney): holds the database.
   - Formspree (United States): Contact messages.
6. Only signed-in people can send a Contact message. It goes to Formspree, which emails it to the site and keeps a copy. Your email goes too, unless you empty the email box.
7. "Delete my account" removes the account and all its reviews at once.
   - They are gone from the database's history within 6 hours.
   - The saved addresses stay. They say nothing about you.
8. Only the people who run the site can see the private details.
9. Changes and questions: the Contact page.

**About** (about 100 words)

- What the site is for, in two sentences.
- Who runs it: `<business name>`, Victoria. No landlord, agency or advertiser is behind it.
- How reviews work: written by signed-in renters, names never shown, not checked before they appear.
- Free, no ads.
- An idea or a problem: a link to Contact.

### What "Report a review" does, and what it does not

- A report is a message in the inbox. It changes nothing on the site.
- The owner decides every time: keep, hide or delete. The Terms promise none of them (decision 5).
- What the link is for:
  - A reader can point at a fake or abusive review.
  - It keeps one legal protection on the table, to use or not.
- Sending needs a sign-in (decision 8), so a person without a Google account cannot use the link.
  - The protection below asks for a way to complain that is "easily accessible". Whether a form behind a sign-in still counts is untested.
- That protection, in five lines:
  - In Australia a person can sue the site, as well as the reviewer, over what a review says about them.
  - The United States law the example site's Terms lean on does not apply here.
  - A 2024 change to the defamation laws protects a site when two things are true. One: an easy way to complain existed when the review was posted. Two: the review was taken down within 7 days of a written complaint that gives the person's name, says which review, and calls it defamatory.
  - The law's own example of an easy way to complain: "A webpage, or a part of a webpage, enabling details about a complaint to be uploaded or inputted" ([model law, section 31A](https://pcc.gov.au/uniform/2023/pcc-584-d40.pdf)).
  - In force in New South Wales, the ACT and Victoria since 2024, and reported in force in Queensland. Not in South Australia, Western Australia or the Northern Territory ([summary 1](https://harrisdefamation.com.au/articles/stage-two-reforms), [summary 2](https://ramsdenlaw.com.au/trapping-the-online-trolls-when-defamatory-reviews-damage-your-business/)).
- Keeping a review up after such a complaint has one effect: that protection is gone for that review. If the person then sues, the site has to defend the review itself, for example as true.
- How likely today: low. The live site has 2 reviews and few visitors. It grows with every review that names someone.
- Written from the model law text and law-firm summaries. A lawyer has not checked it.

### When a report arrives

1. Formspree's email lands in the inbox. Its subject is "Apartment reviews: Report a review".
2. Read it. Keep, hide or delete: the owner's call.
3. To hide or delete: the admin page being built in another chat (`/admin`), once it is live.
   - Before that: one command typed into the database by hand.
4. To reply: the sender's email is the reply-to, unless they emptied the email box.
   - A reply shows the sender the address it was sent from.

### Terms, once

- **Formspree**: a company that receives what a form sends and emails it to the form's owner.
- **Form address**: the web address Formspree gives each form, `https://formspree.io/f/…`. The Contact page posts to it. It is public: every visitor's browser receives it.
- **Typed-in address**: a page opened by typing its address or from a bookmark, not by pressing a link inside the site.
- **App shell**: the one file that draws what every page shares: the account button, the sky, and now the footer ([App.vue](apartment-review-vue/src/App.vue#L47)).

### Options considered

What goes in the footer:

| Item | In? | Why |
|---|---|---|
| Terms, Contact | ✅ | Asked for |
| Privacy | ✅ | Google's sign-in rules ask for a published privacy page, linked from the home page |
| Report a review | ✅ | Readers can flag a review; keeps one legal protection on the table |
| OpenStreetMap credit | ✅ | Its licence asks for it |
| About | ✅ | The owner's pick |
| Home | 🔲 | Question B |
| Review rules as a page of their own | 🔲 | Question C. Recommended: inside Terms, one page fewer |
| A © line | ❌ | Copyright exists without it; it would only add words |
| FAQ | ❌ | Nothing to ask yet |
| Link to the code | ❌ | Not asked for; can be added any time |
| Help-for-renters links | ❌ | Useful, but a list per state to keep current. Later |
| Social links, donation link, cookie banner | ❌ | No social accounts, no payments; one sign-in cookie and no tracking leave nothing to ask consent for |

Which form service:

| | Formspree | Web3Forms |
|---|---|---|
| Free messages a month | 50 ([plans](https://formspree.io/plans)) | 250 by search results; its pricing page would not load to confirm |
| Past the limit | Kept in a folder, no email sent; the visitor still sees success ([Formspree](https://help.formspree.io/articles/form-and-project-settings/over-limit-submissions)) | Stops accepting, by search results |
| A copy to read on its own site | The last 30 days | None: "We do not store any form submissions" |
| Accept only from this site's address | Free | Paid |
| Where | United States | Servers in the United States, company in India |

- What the 50 counts: messages sent through the Contact page, nothing else.
  - One visitor sending one message uses 1. Reading, searching, signing in and posting reviews use none.
  - 50 a month is about 12 messages a week.

### Recommendation

- Formspree: a second place to find a message if an email goes missing, and the lock to this site's address, both free.
- The form's address comes first in Task 2. Nothing about Contact can be proven without it.
- One quiet row for the footer. No site name in it.
- Texts short and plain. Nothing promised that the site cannot do today.

### Decisions you can still flip

These are build choices a visitor does not notice. What a visitor sees is in *Decide first*.

1. **Formspree.** Another form service is one line in the Contact page.
2. **The form address is written in the code.** It is public either way.
   - Flip: keep it in the Cloudflare Pages settings, like the Google client ID. Costs one `pulumi up`.
3. **Formspree sends to a mailbox made for the site**, not a personal or work one.
   - A reply to a visitor shows them the address it came from.

## Global constraints

- Frontend only. Nothing under `apartment-review-fastapi/` or `infra/` changes.
- No new npm package.
- [CreateReviewModal.vue](apartment-review-vue/src/components/CreateReviewModal.vue#L1) is not touched (decision 3).
- Test names say what a person sees, in everyday words.
- No hint line or helper text on the new screens: a control and its label, nothing more.
- The texts promise only what the site does today. No "edit your review": the My reviews screen is not built.
- No special look for the link of the page that is open. On the Contact page both "Contact" and "Report a review" would light up.
- Other chats change [App.vue](apartment-review-vue/src/App.vue#L82) and [main.css](apartment-review-vue/src/assets/main.css#L3) often. Re-read right before editing; small edits, never a rewrite.
- A commit only on the owner's yes. One commit per task, a one-line message.
- Every check is shown with its command and its folder.

## Review focus

| # | If this happens… | …then it must | Pinned by | Task |
|---|---|---|---|---|
| 1 | Formspree answers "no", or the internet is down | say the message was not sent, and keep what was typed | two tests in `ContactView.spec.ts` | 2 |
| 2 | "Report a review" is pressed while the Contact page is open | switch the pick, and keep what was typed | `ContactView.spec.ts` | 2 |
| 3 | Send is pressed with an empty box | send nothing; say "Write a message first." | `ContactView.spec.ts` | 2 |
| 4 | Send is pressed by a visitor who is not signed in | send nothing, ask for a sign-in, keep what was typed | two tests in `ContactView.spec.ts` | 2 |
| 5 | A footer link is pressed at the bottom of a long page | open the new page at its top | `SiteFooter.spec.ts` | 3 |
| 6 | The page is shorter than the window (`/my-reviews`) | rest the footer on the bottom edge | looked at on screen, Task 3 step 5 | 3 |
| 7 | The window is a phone's (360 px wide) | wrap the links, cut nothing off, keep them clear of Google's small sign-in card | looked at on screen, Task 3 step 5 | 3 |
| 8 | A new address is typed into the browser on the live site | open that page | Task 4 step 1 | 4 |
| 9 | More than 50 messages arrive in one month | nothing in the code can help: see *Found while planning* | — | — |

## How to run this plan

- Order as built: 1 → 3 → 2 → 4. The footer went in before the Contact page, with the links whose pages exist.
  - Task 2 adds "Contact" and "Report a review" to the footer, and their tests.
- 🔴 not started · 🟡 in progress · ✅ done · 🔒 blocked.
- Before any edit: `git status --short` in the repo's top folder, to see whose uncommitted lines sit in the file.
- The three checks after every task:

```bash
cd apartment-review-vue && nvm use && npm test
cd apartment-review-vue && npm run type-check
cd apartment-review-vue && npm run build
```

- `nvm use` switches to Node 22; the tests do not start on Node 20.
- The owner sees each task's result before its commit.
- This file is kept live: boxes, bars and badges flip the moment a step lands.

---

## 🟡 Task 1: About, Terms and Privacy pages

![](https://img.shields.io/badge/TASK_1-IN_PROGRESS-f0ad4e?style=flat-square) 🟩🟩🟩🟩⬜⬜ **4/6** · not committed · 2026-12-04 · waits for the owner's reading and the business name (question A)

> [!WARNING]
> The texts need the business name (question A) before they can go live.
> Their links to the Contact page lead to an empty page until Task 2 is built.

**Files**

- Created: [AboutView.vue](apartment-review-vue/src/views/AboutView.vue#L3), [TermsView.vue](apartment-review-vue/src/views/TermsView.vue#L3), [PrivacyView.vue](apartment-review-vue/src/views/PrivacyView.vue#L3). Template only, like [MyReviewsView.vue:1-5](apartment-review-vue/src/views/MyReviewsView.vue#L1-L5).
- Edited: [router/index.ts:2-6](apartment-review-vue/src/router/index.ts#L2-L6) (imports) and [router/index.ts:21-35](apartment-review-vue/src/router/index.ts#L21-L35) (routes).
- Edited: [main.css:11-30](apartment-review-vue/src/assets/main.css#L11-L30): the reading styles, after the `#app` block.
- Edited: [base.css:13-16](apartment-review-vue/src/assets/base.css#L13-L16): one rule before `body`, so a link takes the page's text colour.

**Interfaces**

- Routes: `/about` named `about`, `/terms` named `terms`, `/privacy` named `privacy`. Imported the way the file imports today, not on demand.
- Each page: `<main class="text-page">` with one `<h1>` reading exactly `About`, `Terms`, `Privacy`. Task 3's tests read these.
- `.text-page`, for every page of plain text: a column 40rem wide; `h1` 2rem with a bottom gap only; `h2` 1.25rem; paragraphs and lists 1rem apart. Task 2 reuses it.
- `a { color: inherit; }`.

- [x] ✅ **Step 1: The three pages open by address** — 2026-12-04
  - Added the three page files with their headings, the three routes, the reading styles and the link rule.
  - Opened on the local site already running from `cd apartment-review-vue && docker compose up`: `http://localhost:5273/about`, `/terms` and `/privacy`.
  - Result: each shows its heading under the account button.
- [x] ✅ **Step 2: Write the texts** — 2026-12-04
  - From *What each text page says*. Terms and Privacy carry "Last updated 4 December 2026".
  - `[business name]` stands where the name goes: twice, on About and on Terms.
  - Added while writing: the Privacy page names Google's second cookie, `g_state` (*What's true today*, Changed since).
- [x] ✅ **Step 3: The three checks** — 2026-12-04
  - `cd apartment-review-vue && nvm use && npm test` → 77 passed, as before.
  - `cd apartment-review-vue && npm run type-check` → no errors.
  - `cd apartment-review-vue && npm run build` → built.
- [x] ✅ **Step 4: Look at them** — 2026-12-04
  - Screenshots at 360 px and at 1280 px wide, looked at.
  - Result: one readable column, no line running off the side, links underlined and readable on navy.
- [ ] 🔲 **Step 5: The owner reads the three pages on the local site**
  - `http://localhost:5273/about`, `/terms` and `/privacy`.
  - Wording changes come back as edits. Nothing goes live before this.
- [ ] 🔲 **Step 6: Commit, on the owner's yes**
  - Message: `add the about, terms and privacy pages`

---

## 🟡 Task 2: Contact page

![](https://img.shields.io/badge/TASK_2-IN_PROGRESS-f0ad4e?style=flat-square) 🟩🟩🟩🟩🟩🟩⬜⬜ **6/8** · step 1 by hand, in a Formspree account · page built 2026-12-05 ahead of steps 1-2, at the owner's ask

> [!CAUTION]
> Step 1 is done by hand in an outside account: it creates a Formspree account and one form.

> [!WARNING]
> **Unproven until Step 7:** that a message sent from the Contact page in a browser arrives in the inbox.
> Step 2 is the smallest test of it. Nothing else is built before Step 2 passes.

**Files**

- Create: `apartment-review-vue/src/views/ContactView.vue`
- Create: `apartment-review-vue/src/views/__tests__/ContactView.spec.ts`
- Edit: [router/index.ts:2-6](apartment-review-vue/src/router/index.ts#L2-L6) (one import) and [router/index.ts:31-35](apartment-review-vue/src/router/index.ts#L31-L35) (one route, after the last).

**Interfaces**

- Route `/contact` named `contact`.
- `/contact?about=review` opens with "Report a review" picked.
  - The pick follows the address every time it changes, not only on first open: the footer's link can be pressed while the page is open.
- `<main class="text-page">`, `<h1>Contact</h1>`, one `<form>`.
- `FORM_URL`: a constant at the top of the page's script, holding the form address from Step 1.
- Only a signed-in visitor can send (decision 8). Who is signed in comes from the auth store ([auth.ts:14](apartment-review-vue/src/stores/auth.ts#L14)).
  - Send pressed while signed out: nothing is posted. "Sign in to send." and Google's sign-in button show, as in the review popup ([CreateReviewModal.vue:77-81](apartment-review-vue/src/components/CreateReviewModal.vue#L77-L81)).
  - After signing in, the visitor presses Send again.
- The email box starts with the signed-in visitor's email.
- The four choices, in order: `A suggestion`, `Something is broken`, `Report a review`, `Something else`.
  - PrimeVue `RadioButton`, all four visible, `name="about"`.
- Posted as `FormData`, with the one header `Accept: application/json`:
  - `subject`: `Apartment reviews: <the choice>`
  - `message`: the text, at most 2,000 characters
  - `email`: whatever is in the email box; left out when the box is empty. Formspree makes it the reply-to.
- Sent means the answer's `ok` is true. A refusal and "no connection" both count as not sent.
- No `Content-Type` set by hand, and no cookies sent along.
- Words on screen: as in *The Contact page*.
- The thanks message sits above the form and the form stays, as on the home page ([HomeView.vue:13-15](apartment-review-vue/src/views/HomeView.vue#L13-L15)).

- [x] ✅ **Step 1: The owner creates the form (by hand)** — done 2026-12-05, `https://formspree.io/f/mqpbzwyl`
  - A mailbox made for the site is recommended (*Decisions you can still flip*, 3).
  - Create a Formspree account with it, and one form. Formspree's own guides: [help.formspree.io](https://help.formspree.io/).
  - reCAPTCHA has to be off for this form: a page that sends in the background cannot show it.
    - Formspree's words: "go to the Settings of your form and toggle under the 'Spam protection' section" ([guide](https://help.formspree.io/articles/form-and-project-settings/recaptcha-settings)).
  - Leave "Restrict to Domain" empty for now. Task 4 sets it.
    - Set earlier, a message from the local site is filed as spam.
  - Expected: a form address shaped like `https://formspree.io/f/…`, pasted into the chat.
  - Stuck on a screen: send a screenshot.
- [x] ✅ **Step 2: The smallest test, from a terminal** — 2026-12-05: `200`, `{"ok":true}`; email not yet confirmed by the owner
  - Run, from any folder:

```bash
curl -i -X POST "<form address>" -H "Accept: application/json" -F "subject=Apartment reviews: test" -F "message=Test from the terminal"
```

  - Expected: a `200` answer, and the email in the inbox within a few minutes.
  - Anything else: stop. The answer's text says why.
- [x] ✅ **Step 3: Tests first**
  - In `ContactView.spec.ts`. Opening the page:

```ts
async function openContact(address = "/contact", signedIn: User | null = tom) {
  const pinia = createPinia();
  useAuthStore(pinia).user = signedIn;
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: "/contact", component: ContactView }],
  });
  router.push(address);
  await router.isReady();
  return { contact: mount(ContactView, { global: { plugins: [pinia, PrimeVue, router] } }), router };
}
```

  - `fetch` is replaced in `beforeEach`, the way [HomeView.spec.ts:31](apartment-review-vue/src/views/__tests__/HomeView.spec.ts#L31) does it. No test can then email the owner.
  - The signed-out tests need the stand-in for Google's button, as in [App.spec.ts:59](apartment-review-vue/src/__tests__/App.spec.ts#L59).
  - Send with `contact.find("form").trigger("submit")`. The test browser ignores a press on Send.
  - Read what was posted with `Object.fromEntries(body as FormData)`.
  - The tests:
    - "starts with A suggestion picked"
    - "starts with Report a review picked when opened from the Report a review link"
    - "switches to Report a review when that link is pressed while the page is open, and keeps what was typed"
    - "starts the email box with the signed-in visitor's email"
    - "sends what the message is about, the message and the email address"
    - "leaves the email address out when the box was emptied"
    - "says thanks and empties the box once the message is sent"
    - "asks for a message when the box is empty, and sends nothing"
    - "asks a visitor who is not signed in to sign in, and sends nothing"
    - "keeps what was typed while the visitor signs in"
    - "keeps what was typed and says so when the message could not be sent"
    - "keeps what was typed and says so when the internet is down"
- [x] ✅ **Step 4: See them fail**
  - Run: `cd apartment-review-vue && nvm use && npx vitest run src/views/__tests__/ContactView.spec.ts`
  - Expected: fails, because `ContactView.vue` does not exist yet.
- [x] ✅ **Step 5: Build the page and add its route**
- [x] ✅ **Step 6: The three checks**
  - Run: the three commands under *How to run this plan*.
  - Expected: all pass, 12 tests more than before.
  - Result 2026-12-05: 95 tests pass (12 Contact, 1 footer added); type-check and build pass.
- [ ] 🔲 **Step 7: Proof in a browser**
  - Signing in needs the local server too. Run: `cd apartment-review-vue && docker compose up`, then open `http://localhost:5273/contact`.
  - Signed out, press Send. Expected: "Sign in to send." and Google's button; nothing arrives in the inbox.
  - Signed in, send one real message. Expected: "Thanks. Your message has been sent." The email arrives. Pressing Reply on it addresses the account's email.
  - This closes the *Unproven* box.
- [ ] 🔲 **Step 8: Commit, on the owner's yes**
  - Message: `add the contact page that emails messages through Formspree`

---

## 🟡 Task 3: Footer on every page

![](https://img.shields.io/badge/TASK_3-IN_PROGRESS-f0ad4e?style=flat-square) 🟩🟩🟩🟩🟩⬜ **5/6** · not committed · 2026-12-04

- Steps 1 to 5 are done for three links (About, Terms, Privacy) and the credit.
  - Checks: `cd apartment-review-vue && nvm use && npm test` → 82 passed (5 new); `npm run type-check` → no errors; `npm run build` → built.
  - Looked at on the local site at 360 px and 1280 px: home page, `/my-reviews` (footer on the bottom edge), `/terms`.
- Not in it yet: "Contact" and "Report a review" (they come with Task 2), and "Home" (question B).
- Built: [SiteFooter.vue](apartment-review-vue/src/components/SiteFooter.vue#L2), [App.vue:68](apartment-review-vue/src/App.vue#L68), [main.css:7-11](apartment-review-vue/src/assets/main.css#L7-L11), [router/index.ts:11](apartment-review-vue/src/router/index.ts#L11), [SiteFooter.spec.ts](apartment-review-vue/src/components/__tests__/SiteFooter.spec.ts#L46), [App.spec.ts:177](apartment-review-vue/src/__tests__/App.spec.ts#L177).
- Still open: Step 6, the commit, on the owner's yes.
- The text below is the task as planned.

**Files**

- Create: `apartment-review-vue/src/components/SiteFooter.vue`
- Create: `apartment-review-vue/src/components/__tests__/SiteFooter.spec.ts`
- Edit: [App.vue:10](apartment-review-vue/src/App.vue#L10) (import) and [App.vue:66](apartment-review-vue/src/App.vue#L66) (the footer goes after the page).
- Edit: [main.css:3-9](apartment-review-vue/src/assets/main.css#L3-L9): `#app` becomes a column at least as tall as the window.
- Edit: [base.css:19](apartment-review-vue/src/assets/base.css#L19): remove the body's own minimum height. With it, a short page on a phone scrolls by the height of the browser's toolbar.
- Edit: [router/index.ts:9](apartment-review-vue/src/router/index.ts#L9): pages open at their top.
- Edit: [App.spec.ts:31-33](apartment-review-vue/src/__tests__/App.spec.ts#L31-L33): leave the footer out of these tests, as the sky is; one new test.

**Interfaces**

- `<SiteFooter />`, no settings. A `<footer>` holding a `<nav>` of links, then the credit line.
- The links, in order:
  - Home → `/` (only if question B is a yes)
  - About → `/about`
  - Contact → `/contact`
  - Report a review → `/contact?about=review`
  - Terms → `/terms`
  - Privacy → `/privacy`
- Credit: `Addresses from OpenStreetMap`. "OpenStreetMap" links to `https://www.openstreetmap.org/copyright`.
- Look: text 0.875rem, colour `--p-surface-300`. Links wrap on a narrow window. 4rem of space above the footer.
  - The dimmer `--p-text-muted-color` is too faint over the light bottom of the sky. Worked out from the colours, to be confirmed on screen in Step 5.
- `#app`: `display: flex; flex-direction: column; min-height: 100vh; min-height: 100svh;`, and its bottom gap goes from 4rem to 1.5rem.
  - The account button and the sky place themselves, so the column does not move them.
- The footer's own `margin-top: auto` pushes it to the bottom of a short page.
- Router: `scrollBehavior: (_to, _from, savedPosition) => savedPosition ?? { top: 0 }`.

- [ ] 🔲 **Step 1: Tests first**
  - In `SiteFooter.spec.ts`, with the site's real routes, so the links and the pages are checked against each other:

```ts
async function openSite(address: string) {
  await router.push(address); // never "/": the home page needs the review data
  return mount(
    { components: { SiteFooter }, template: "<RouterView /><SiteFooter />" },
    { global: { plugins: [PrimeVue, router] } },
  );
}
```

  - `scrollTo` is replaced with a recorder in `beforeEach`: the test browser cannot scroll.
  - The tests:
    - "has links to Home, About, Contact, Report a review, Terms and Privacy, in that order"
    - "each link opens its own page" (press each one but Home, read the heading)
    - "Report a review opens the Contact page with Report a review already picked"
    - "a page opened from the footer starts at its top"
    - "says the addresses come from OpenStreetMap, with a link to its copyright page"
  - In [App.spec.ts:33](apartment-review-vue/src/__tests__/App.spec.ts#L33): add `SiteFooter: true` to the left-out parts, and one test:
    - "shows the footer under the page"
- [ ] 🔲 **Step 2: See them fail**
  - Run: `cd apartment-review-vue && nvm use && npx vitest run src/components/__tests__/SiteFooter.spec.ts src/__tests__/App.spec.ts`
  - Expected: fails, because `SiteFooter.vue` does not exist yet.
- [ ] 🔲 **Step 3: Build the footer, add it to the app shell, the column, and the scroll rule**
- [ ] 🔲 **Step 4: The three checks**
  - Run: the three commands under *How to run this plan*.
  - Expected: all pass, 6 tests more than after Task 2.
- [ ] 🔲 **Step 5: Look at it**
  - Screenshots at 360 px and at 1280 px wide of: the home page, `/my-reviews` (a short page), `/terms` (a long page).
  - Expected:
    - The footer rests on the bottom edge of the short page.
    - At 360 px the links wrap and nothing is cut off.
    - The text is readable over the sky.
    - Google's small sign-in card does not cover the links.
    - Back returns to where the visitor was on the page before.
- [ ] 🔲 **Step 6: Commit, on the owner's yes**
  - Message: `add a footer with page links and the OpenStreetMap credit to every page`

---

## 🔴 Task 4: Live checks, and two settings only the owner can change

![](https://img.shields.io/badge/TASK_4-NOT_STARTED-d73a49?style=flat-square) ⬜⬜⬜⬜⬜ **0/5** · steps 3 and 4 by hand, in outside accounts

> [!CAUTION]
> Steps 3 and 4 are done by hand in outside accounts: Formspree and Google Cloud.

- [ ] 🔲 **Step 1: The pages answer on the live site**
  - Run, from the repo's top folder, once the pushes have built:

```bash
gh run list --workflow frontend --limit 1
for p in /about /contact /terms /privacy; do curl -s -o /dev/null -w "$p %{http_code}\n" "https://apartment-review.pages.dev$p"; done
```

  - Expected: the run is green, and four lines ending in `200`.
  - Then each page opened in a browser, once by typed address and once from the footer.
- [ ] 🔲 **Step 2: One message from the live Contact page, signed in**
  - Expected: it arrives in the inbox.
- [ ] 🔲 **Step 3: The owner locks the form to the site (by hand)**
  - Formspree's words: "go to Settings tab of your Project and find 'Restrict to Domain'. Enter your domain without a protocol" ([guide](https://help.formspree.io/articles/form-and-project-settings/restrict-to-domain)).
  - The value: `apartment-review.pages.dev`
  - What it does: a message posted from any other site goes to Formspree's spam folder.
  - Then one more message from the live page.
  - Expected: in the inbox, not in spam.
- [ ] 🔲 **Step 4: The owner gives Google the privacy page's address (by hand)**
  - Google's rule: "You must list the privacy policy URL in your OAuth client configuration when your application is made available to the public" ([policy](https://developers.google.com/terms/api-services-user-data-policy)).
  - The values: `https://apartment-review.pages.dev/privacy`, and `https://apartment-review.pages.dev/terms` in the terms field.
  - Google's guide to that screen: [brand verification](https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification).
  - While there: read the "publishing status" (*Found while planning*).
  - Stuck on a screen: send a screenshot.
- [ ] 🔲 **Step 5: The Privacy page against what the live site really does**
  - Open the live home page and the live Contact page with the browser's list of network requests open.
  - Expected: every outside company that shows up there is named on the Privacy page, and none is named that does not show up.

---

## Found while planning, not in this plan

🔲 Still open:

- **The hidden date of a place's first review can be worked out.**
  - Who can do what: anyone, without signing in, can send an address to the server and get back the exact time that address was first saved ([schemas.py:72-73](apartment-review-fastapi/schemas.py#L72-L73), [routers/apartments.py:40](apartment-review-fastapi/routers/apartments.py#L40)).
    - The site saves a new address seconds before its first review ([review.ts:45](apartment-review-vue/src/stores/review.ts#L45)).
  - Who is hurt: the first reviewer of a place who chose to hide the date. A landlord could match the time to a move-out.
  - How likely today: low. It takes someone who reads the public code. The live site has 2 reviewed places.
  - How small the fix: drop the two times from that answer. Two lines and one test.
  - Why it matters here: the Privacy page says the date is shown only when the box was ticked.
- **Formspree calls its free plan "For testing and development".**
  - Its [plans page](https://formspree.io/plans) does not say a live site is excluded.
  - What could happen: Formspree asks for its paid plan, or switches the form off. The Contact page then says "could not be sent".
  - How likely: unknown.
  - How small the fix: the next plan up (200 messages a month), or another service's address in one line.
- **Past 50 messages in a month, messages wait unseen.**
  - What happens: Formspree keeps the later ones in an "Over Limit" folder and sends no email. The visitor still sees "Thanks".
  - Who is hurt: whoever wrote after the 50th, and the owner who never hears of it.
  - How likely today: low; the site has few visitors. A junk-sending robot could use up the 50.
  - What helps: Formspree emails a warning at 50%, 75% and 90%. Task 4 step 3 keeps other sites' junk out.
- **The sign-in check for Contact sits in the page, not on a server.**
  - Who can do what: someone who reads the public code can post to the form's address directly, without signing in.
  - What then: junk in the inbox, and it counts toward the 50 a month.
  - How likely today: low; the site has few visitors.
  - How small the fix: send messages through the site's own server, which knows who is signed in. One new route with its tests; not in this plan.
- **Google's sign-in may still be set to "Testing".**
  - What that does: Google lets only the accounts on a hand-kept test list sign in ([Google](https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification)). A stranger could not post a review.
  - How likely: unknown. It cannot be seen from the code; sign-in working for the owner's own account does not show it.
  - How small the check: one look, in Task 4 step 4.
- **Two files say reviews should not name people.**
  - [VISION.md:13](VISION.md#L13) and [roadmap.md:153](roadmap.md#L153). Decision 4 says they may.
  - Nothing breaks. The two lines are out of date.
- **One review cannot be removed on screen.**
  - The My reviews screen shows only a heading ([MyReviewsView.vue:3](apartment-review-vue/src/views/MyReviewsView.vue#L3)).
  - Until it is built, the Terms send that request to the Contact page, and the owner removes the review by hand.
- **Hiding or deleting a review has no screen yet.**
  - The admin page in another chat would be it ([admin.py:36-46](apartment-review-fastapi/admin.py#L36-L46)).
  - Before it is live: one command typed into the database.
- **An address that does not exist shows an empty page.**
  - Who sees it: a visitor who mistypes an address. The account button and the footer show, with nothing between.
  - How small the fix: one "Page not found" page, about 10 lines.

---

✅ done · 🟡 in progress · 🔴 not started · 🔒 blocked · 🔵 ready · steps: ✅ done · 🔲 to do · bars: 🟩 done · ⬜ open
