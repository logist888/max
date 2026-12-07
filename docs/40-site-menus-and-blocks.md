# Site menus and page blocks from the global ontology V4

Specification of the top bar, the bottom bar, the footer and the elements inside page blocks at each of the nine journey stages. Each element is marked as shell (same everywhere), cross-cutting, recurring or stage-specific. Built 07.12.2026 on the global intent ontology V4 (route «intent», 14 markets, 70 leaves), the journey stages of `docs/26` and `docs/32`, and the site and account canon of `docs/34`. Language: English. Web and app share one structure (founder decision, 07.12.2026).

Labels: **Fact** — read directly from files; **Inference** — calculation or reasoning; **Hypothesis** — not tested; **Gap** — data absent.

## 1. Goal, scope, how to read

Goal. Say what must sit in the top menu, the bottom menu and each block of each stage page, and which elements stay the same and which change. Success criterion: every element has a source (data, canon or a stated design inference), a stage footprint and a variability rule.

Scope. Stream 2 (self-service funnel), global: all 14 markets with equal weight. Stream 1 (premium, personal sales) is out of scope. The test names are working names, not licensed test names.

Method in one line. Stage demand = share of search intents in the stage's leaves, averaged with equal weight over 14 markets (so that Russia, with 64 % of all observations, does not set the menu). Menu candidates come from the service weights per market in `country_weights.json`. Elements inside blocks come from the leaf → value → function chain of the deep map.

Assumptions made. (1) The nine stages are those of the journey map (`docs/cjm-ontology/journey.yaml`); the founder confirmed. (2) Web and app are the same structure; on a narrow screen the same items collapse, they are not redesigned. (3) «Bottom menu» has two layers here: the **bottom bar** (navigation, as in the canon of `docs/34`) and the **footer** (reference links under the content). Both are specified.

## 2. What the demand data says (read before the menus)

### 2.1 Stage demand

| Stage | Macro share | Lowest market | Highest market | Markets at 10 % or more | Share without study materials (W13) |
|---|---|---|---|---|---|
| 1. Goal and route | 15.8 % | 1.6 % | 40.9 % (CH) | 10 of 14 | 17.4 % |
| 2. Search and choosing an option | 59.0 % | 13.5 % | 88.9 % (CN) | 14 of 14 | 63.2 % |
| 3. Status and eligibility | 3.3 % | 0.3 % | 13.9 % (US) | 2 of 14 | 3.5 % |
| 4. Assessment and preparation | 2.6 % | 0.3 % | 6.4 % (ES) | 0 of 14 | 3.7 % |
| 5. Application and decision | 1.7 % | 0.2 % | 6.3 % (UK) | 0 of 14 | 1.9 % |
| 6. Recognition, price, funding | 5.9 % | 1.2 % | 16.0 % (CA) | 2 of 14 | 6.2 % |
| 7. Relocation and living conditions | 2.3 % | 0.1 % | 20.5 % (CA) | 1 of 14 | 2.3 % |
| 8. Studies and practice | 9.1 % | 1.3 % | 72.4 % (IT) | 1 of 14 | 1.5 % |
| 9. Transfer, change, completion | 0.2 % | 0.0 % | 0.5 % (IT) | 0 of 14 | 0.3 % |

**Fact.** Stage 2 holds 59.0 % of in-scope search intent and is the largest stage in every market except IT. One leaf, W04.03 «Find out about a specific institution», alone holds 23.5 % (range 4.9 % to 44.8 % across markets).

**Inference.** Stages 3, 4, 5, 7 and 9 together hold 10.1 % of search intent. That does not mean they matter little: people inside an application or a move rarely search the open web for it; they need reminders, checklists and status. So **search demand must size the entry points (top bar, search, sections), not the in-process blocks**. Sizing stage blocks by search share would starve exactly the stages where the platform keeps people.

**Gap.** No behavioural data from the platform yet (clicks, completion, paid conversion). The central hypothesis (screening turns parent fears into a purchase of diagnostics) is **not validated**; every element that rests on it is marked as a bet below.

**Caution.** Italy is 72.4 % stage 8 because of school-subject and language-learning queries (W13); without W13 stage 8 falls from 9.1 % to 1.5 %. Markets under 50 000 observations (AE, CA, CH, CN, ES, HK, SG) are noisy; their shares are shown but not used for thresholds alone.

### 2.2 Markets differ in stage mix, so some elements must vary by market

| Market | Observations | Largest stage | Second stage | Largest leaf | Sections passing the 5 % rule |
|---|---|---|---|---|---|
| RU | 3,362,404 | Search and choosing an option (60 %) | Goal and route (27 %) | W04.03 Find out about a specific institution (32 %) | Find and compare, Choose a path, Events, Sessions, Experts |
| US | 981,641 | Search and choosing an option (62 %) | Status and eligibility (14 %) | W04.03 Find out about a specific institution (30 %) | Find and compare, Events, Experts, Apply |
| FR | 342,694 | Search and choosing an option (53 %) | Goal and route (30 %) | W04.03 Find out about a specific institution (23 %) | Find and compare, Choose a path, Sessions, Events, Experts |
| UK | 198,423 | Search and choosing an option (62 %) | Goal and route (14 %) | W05.01 Find programs by field or subject (17 %) | Find and compare, Choose a path, Apply, Experts |
| DE | 142,973 | Search and choosing an option (65 %) | Goal and route (22 %) | W05.01 Find programs by field or subject (19 %) | Find and compare, Choose a path, Sessions, Events |
| AU | 98,453 | Search and choosing an option (76 %) | Goal and route (12 %) | W04.03 Find out about a specific institution (37 %) | Find and compare, Events |
| IT | 88,261 | Studies and practice (72 %) | Search and choosing an option (13 %) | W13.03 Find a textbook, notes, summary, sample (30 %) | Sessions, Find and compare, Experts, Apply, Events |
| ES | 40,643 | Search and choosing an option (44 %) | Goal and route (17 %) | W05.01 Find programs by field or subject (13 %) | Find and compare, Choose a path, Sessions, Apply, Experts |
| CN | 38,714 | Search and choosing an option (89 %) | Recognition, price, funding (6 %) | W04.03 Find out about a specific institution (44 %) | Find and compare, Events |
| CA | 31,470 | Search and choosing an option (42 %) | Relocation and living conditions (20 %) | W10.02 Get the right to work and stay after study (15 %) | Find and compare, Apply, Experts |
| HK | 24,227 | Search and choosing an option (67 %) | Goal and route (14 %) | W04.03 Find out about a specific institution (45 %) | Find and compare, Events, Sessions, Choose a path, Experts |
| SG | 23,368 | Search and choosing an option (66 %) | Goal and route (13 %) | W05.04 Find courses, certificates, short programs (22 %) | Find and compare, Sessions, Choose a path, Apply, Events, Experts |
| AE | 17,527 | Search and choosing an option (76 %) | Recognition, price, funding (11 %) | W04.03 Find out about a specific institution (44 %) | Find and compare, Events |
| CH | 8,321 | Search and choosing an option (49 %) | Goal and route (41 %) | W01.02 Study a profession or a list of professions (31 %) | Find and compare, Choose a path, Sessions |

## 3. Top bar

The top bar is the shell: it is present on every page, stage and role. Rule used for sections: a service gets a first-level slot when its global (equal-market) weight is at least 5 % **and** it reaches 5 % in at least 6 of 14 markets. These thresholds are an **inference** made for this specification; change them and the list changes (the full ranking is in 3.2).

### 3.1 Elements

| ID | Element | Variability class | Basis | What stays and what changes |
|---|---|---|---|---|
| TB01 | Logo and «← Home» to the root | Shell | Canon (`docs/34`: first panel item leads to root) | Same on every page. Never changes. |
| TB02 | Global search: institution, programme, profession | Shell | **Fact.** Name look-ups (W04.03, W05.07, W04.10) hold 25.3 % of in-scope intent; W04.03 is the single largest leaf. | Same box everywhere; scope hint and suggestions change by stage and market (e.g. exams on stage 4). |
| TB03 | First-level sections (see 3.2) | Cross-cutting, varies by market | **Fact + inference.** Service weights per market from `country_weights.json`; 5 % / 6-market rule. | Six sections on the global default: Find and compare, Sessions, Choose a path, Events, Experts, Apply. A market may show fewer or add one (table 2.2). |
| TB04 | Market, language and currency switch | Shell | **Fact.** Stage mix differs by market (section 2.2); prices and rules are market-bound. | Same control; its value drives every market-bound element (footer legal, sources, prices, sections). |
| TB05 | Cart (paid MainExperts items only) | Shell, role-dependent | Canon (G-1, G-5 of `docs/34`): guest may add; payment requires sign-in; institution fees stay outside. | Same icon. For a teen it reads «Wishes» and sends a request to the parent (G-2, A7). |
| TB06 | Activity (cases, bookings, sessions, history) | Shell, role-dependent | Canon (root nav of `docs/34`). | Same entry; content is the user's own and grows with the stage reached. Hidden for a guest with no activity. |
| TB07 | Avatar → profile: family, documents, tariff, points, payments | Shell, role-dependent | Canon: profile enters through the avatar in the header, not through the bottom bar. | Same position; the menu behind it differs by role (parent, teen, expert). |
| TB08 | Sign in / join (guest only) | Role-dependent | Canon (G-1): registration is forced only before payment. | Replaces the avatar for a guest; disappears after sign-in. |
| TB09 | Journey tracker: nine stages, current one highlighted, next step | Cross-cutting | **Hypothesis.** Not in the canon of `docs/34`; drawn from the journey map (`docs/26`). Tests whether people use stage navigation beyond search. | Same strip on every stage page; the highlighted stage and the next-step text change. |

**Not in the top bar on purpose.** Notifications bell (no source in the canon; **gap**, decide separately), service-level tabs (they live in the bottom bar panel, section 4), tariffs (footer and profile).

### 3.2 Section ranking (global default)

| Service | Name | Weight (equal-market mean) | Lowest market | Highest market | Markets at 5 % or more | Placement |
|---|---|---|---|---|---|---|
| SV02 | Find and compare | 46.9 % | 12.6 % | 72.2 % | 14 of 14 | First-level section |
| R0 | Root: Home, Activity, Cart, Profile | 17.8 % | 9.4 % | 27.1 % | 14 of 14 | Root (Home tiles, always present) |
| SV05 | Sessions | 7.5 % | 2.7 % | 30.3 % | 8 of 14 | First-level section |
| SV01 | Choose a path | 7.4 % | 0.4 % | 21.2 % | 8 of 14 | First-level section |
| SV07 | Events | 5.9 % | 3.1 % | 8.3 % | 10 of 14 | First-level section |
| SV06 | Experts | 5.5 % | 2.9 % | 11.4 % | 9 of 14 | First-level section |
| SV03 | Apply | 5.1 % | 2.5 % | 9.0 % | 6 of 14 | First-level section |
| SV10 | Money | 1.4 % | 0.3 % | 2.6 % | 0 of 14 | Home tile and contextual links only |
| SV08 | Services and packages | 0.7 % | 0.1 % | 2.5 % | 0 of 14 | Home tile and contextual links only |
| SV09 | Documents and recognition | 0.5 % | 0.2 % | 2.3 % | 0 of 14 | Home tile and contextual links only |

**Inference.** Services SV10, SV08, SV09 fall below the rule. Exams (SV04) carries real intent (2.6 % of stage demand) but its service weight is not computed in the source (**gap**: `ws` in `country_weights.json` covers only SV02, R0, SV05, SV01, SV07, SV06, SV03, SV10, TEEN, SV08, SV09, GST; the other services have no weight), so it is placed under Home tiles until measured. Cost of a wrong cut: a section hidden in a market where it matters (Sessions SV05 reaches 30.3 % in its top market).

**Inference.** The rank of Sessions (SV05; source name «Занятия», classes and lessons) leans on Italy: its mean is 7.5 % with Italy and 5.8 % without it (30.3 % in Italy, driven by study-material and language queries, W13). Keep it as a first-level section only if study materials stay in scope (risk 7).

**Responsive rule (inference).** On a narrow screen the first-level sections move out of the bar into the Home tiles; the bar keeps logo, search, cart, activity and avatar. Same items, same order, no new ones.

## 4. Bottom bar (navigation)

Canon of `docs/34`, kept: the bottom bar has two states. At the root: **Home, Activity, Cart**. Inside a service: the **service panel**, which does not change while the user moves between its tabs. Rules (**Fact**, canon): a panel item never leads to another service; links between services live in screen content; Cart appears only in services with purchases; the heart (save) button exists only in «Find and compare»; the first item «← Home» returns to the root; profile is reached from the avatar, not from the bar.

| Service | Panel items (static inside the service) | Class |
|---|---|---|
| Root | Home · Activity · Cart | Shell |
| SV01 Choose a path | ← Home · Test · Route · Professions · Cart | Static within service; differs between services |
| SV02 Find and compare | ← Home · Universities · Schools · Favorites | Static within service; differs between services |
| SV03 Apply | ← Home · Deadlines · Applications · Cart | Static within service; differs between services |
| SV04 Exams | ← Home · Exams · Preparation | Static within service; differs between services |
| SV05 Sessions | ← Home · Catalog · My sessions · My time · Cart | Static within service; differs between services |
| SV06 Experts | ← Home · Matching · My meetings · Cart | Static within service; differs between services |
| SV07 Events | ← Home · Events · My bookings | Static within service; differs between services |
| SV13 Meetings | ← Home · Meeting · Recordings | Static within service; differs between services |
| SV08 Services and packages | ← Home · Catalog · My packages · Cart | Static within service; differs between services |
| SV09 Documents and recognition | ← Home · Recognition · Documents | Static within service; differs between services |
| SV10 Money | ← Home · Budget · Funding | Static within service; differs between services |
| SV11 Visa and life | ← Home · Entry · Housing and daily life | Static within service; differs between services |
| SV12 Club | ← Home · Plan · Points | Static within service; differs between services |
| SV14 Internships | ← Home · Trial · Vacancies | Static within service; differs between services |

**Inference.** The panel is the strongest cross-stage element: it is identical on every screen of a service, so it carries orientation while the block content changes. Cost of breaking it (items added or reordered per screen): users lose the sense of where they are, and the app and web diverge.

## 5. Footer (reference links)

The footer is below the content, same on every page and stage. Columns, basis and what varies by market:

| Column | Links | Basis | Variability |
|---|---|---|---|
| Method and sources | How matching works; data sources with dates; how rankings are built; reviews policy | **Inference + canon rule 5.** Every premium fact carries source, date and link; W04.07 (ranking) is 5.4 % of intent and W04.05 (reviews) 1.7 %. | List of sources is market-bound |
| Trust and independence | Independence statement: no ties to listed institutions; working test names; limits of AI advice | **Inference.** Licence for the named personality tests is absent, so only working names appear; the AI-report trust is an open constraint. | Same text; wording legal-reviewed per market |
| Legal and data | Privacy and minors' data, parental consent, terms, cookies, refund | **Fact (canon `docs/05`):** minors' data and psychodiagnostic rules are a regulator risk path. **Gap:** per-market legal texts not yet drafted. | Changes by market (law differs) |
| Help and contact | Help centre, contact, find an expert (W14.01 is only 0.1 % of intent: a support entry, not a section) | **Fact.** Consultant intent is small globally; **inference:** keep as footer link plus contextual help block. | Hours and channels by market |
| Plans and Club | Plans (Start, Club, Family, Private), Club card, points | Canon (`docs/34` tariffs). | Price and currency by market (**gap:** non-UK prices not set) |
| For partners | List an institution, become an expert, partner programme | Canon (partner network `docs/14`). | Eligibility by market |
| Market and language | Market, language, currency; app download | Duplicates TB04 by design (reachable from the bottom of any page). | — |

## 6. Page blocks across the nine stages

Every stage page is built from the same nine block types. The table says what is invariant, what varies and by what; section 6.2 fills each block for each stage.

### 6.1 Block types

| Block | Invariant part (cross-cutting) | Variable part | Varies by |
|---|---|---|---|
| B1 Stage header | Stage name, one-line goal, journey tracker (TB09) | Goal text and next-step link | Stage |
| B2 Task entry | Placement at top of content; one primary input | The input itself: screening, search, eligibility check, exam finder, application starter, budget, checklist, schedule, rules lookup | Stage; market (default leaf and examples) |
| B3 Results | Card grid or list pattern, sort and filter bar, empty and loading states | Card type: profession, institution, programme, requirement, exam, application, scholarship, visa step, lesson, rule | Stage; object type |
| B4 Detail and compare | Compare tray and detail page pattern, source-and-date line | What is compared and which fields | Stage |
| B5 Actions and gates | Gate rules G-1 to G-5; one primary button per screen; payment never inside the institution flow | Which action and which transaction class | Stage; role (teen sends request A7); tariff |
| B6 Save and next step | Heart and shortlist (in Find and compare), reminders, «next stage» bar | Next-stage text and what carries over | Stage |
| B7 Trust and source | Source, date, status label on every fact | Which authority is the source | Stage; market |
| B8 Help and expert | Entry to expert matching and help, same position | Which expert type | Stage |
| B9 Role variant | Same screen for all roles | Teen sees «Wish» instead of «Pay»; guest sees sign-in at the gate; expert sees own views | Role |

### 6.2 Stage by stage

#### 1. Goal and route

Demand: 15.8 % of in-scope intent (range 1.6 % to 40.9 %). Next stage: 2. Search and choosing an option. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Decide a direction and a route: interests, professions, how the level system works. | Pattern shared; text changes |
| B2 Task entry | Screening or test; profession list; 'what after this level'. Entry intents by weight: W01.02 Study a profession or a list of professions (7.6 %); W01.04 Find out the path and requirements for a profession (1.9 %); W01.03 Find out salary and demand for a profession (1.8 %). | Stage-specific |
| B3 Results | Profession card: content, salary, demand, entry path. | Pattern shared; card type changes |
| B4 Detail and compare | Direction against direction: up to two directions with example professions and a next step. | Pattern shared; fields change |
| B5 Actions and gates | Free questionnaire (A2) leads to paid tests and reports (B). Transactions most tied to this stage's leaves: A3 Saving and subscribing to changes; A4 Interest request; A1 Registration and joining. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Search and choosing an option. | Shared |
| B7 Trust and source | Source and date for salary and demand figures, per market (O*NET, ESCO, national labour data). | Pattern shared; source changes |
| B8 Help and expert | Career-guidance expert; parent-and-teen session. | Shared position; expert type changes |
| Account functions reached | F-29 Search; F-24 Screening result; F-31 Program card; F-32 Favorites and saved shortlists with deadline al…; F-23 Screening "First look at professions"; F-30 Results; F-34 Applications; F-47 Catalog: 5 courses for teens, 2 for parents. 24 non-shell functions reach this stage in total. | See 7 |

#### 2. Search and choosing an option

Demand: 59.0 % of in-scope intent (range 13.5 % to 88.9 %). Next stage: 3. Status and eligibility. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Build and narrow a shortlist of institutions and programmes. | Pattern shared; text changes |
| B2 Task entry | Search box by institution name (largest single intent), then filters: where, level, field, format. Entry intents by weight: W04.03 Find out about a specific institution (23.5 %); W05.01 Find programs by field or subject (9.6 %); W04.07 Find out the ranking, position, quality of an institut… (5.4 %). | Stage-specific |
| B3 Results | Institution card, programme card, school card; list or map. | Pattern shared; card type changes |
| B4 Detail and compare | Side by side for up to 5 options; ranking, statistics and reviews, each with a source. | Pattern shared; fields change |
| B5 Actions and gates | Save and subscribe (A3); catalogue limit and Club (G-3); payments to institutions stay outside the cart (G-5). Transactions most tied to this stage's leaves: A3 Saving and subscribing to changes; B2 One-off expert service; A1 Registration and joining. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Status and eligibility. | Shared |
| B7 Trust and source | Accreditation and licence status; ranking source and year; where reviews come from. | Pattern shared; source changes |
| B8 Help and expert | Expert matching (service SV06). | Shared position; expert type changes |
| Account functions reached | F-31 Program card; F-29 Search; F-32 Favorites and saved shortlists with deadline al…; F-33 Comparison of up to 5 programs; F-30 Results; F-51 Events; F-53 Partner page; F-52 Booking for family members and a pass with QR o…. 32 non-shell functions reach this stage in total. | See 7 |

#### 3. Status and eligibility

Demand: 3.3 % of in-scope intent (range 0.3 % to 13.9 %). Next stage: 4. Assessment and preparation. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Check status and eligibility before investing more effort. | Pattern shared; text changes |
| B2 Task entry | Requirements check against the profile: grades, scores, documents; pass mark; chances. Entry intents by weight: W06.02 Find out the passing score and calculate points (1.4 %); W06.01 Find out requirements for applicants (0.8 %); W04.09 Find out size, composition, graduate statistics, accre… (0.6 %). | Stage-specific |
| B3 Results | Requirement checklist per programme; pass-mark and score calculator. | Pattern shared; card type changes |
| B4 Detail and compare | Own profile against the requirement, with the gaps shown. | Pattern shared; fields change |
| B5 Actions and gates | Hand-off 'Apply' (A6); a teen sends a request to the parent (A7). Transactions most tied to this stage's leaves: A3 Saving and subscribing to changes; B2 One-off expert service. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Assessment and preparation. | Shared |
| B7 Trust and source | Official requirement source, intake year, date last checked. | Pattern shared; source changes |
| B8 Help and expert | Admissions consultant. | Shared position; expert type changes |
| Account functions reached | F-31 Program card; F-33 Comparison of up to 5 programs; F-80 Access check and an "Apply" button on the unive… (proposed); F-40 Booking B "step by step"; F-32 Favorites and saved shortlists with deadline al…; F-34 Applications; F-35 Applying in three ways; F-29 Search. 18 non-shell functions reach this stage in total. | See 7 |

#### 4. Assessment and preparation

Demand: 2.6 % of in-scope intent (range 0.3 % to 6.4 %). Next stage: 5. Application and decision. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Choose and book exams and prepare for them. | Pattern shared; text changes |
| B2 Task entry | Exam finder: structure, dates, registration, score scale; preparation plan. Entry intents by weight: W07.01 Understand how an exam is organized (1.0 %); W07.04 Prepare for an exam or interview (0.7 %); W07.02 Find out dates, registration, results (0.5 %). | Stage-specific |
| B3 Results | Exam card: structure, dates, scale. | Pattern shared; card type changes |
| B4 Detail and compare | Score conversion between scales; plan against exam date. | Pattern shared; fields change |
| B5 Actions and gates | Booking through the exam body or a partner; preparation sessions (B). Transactions most tied to this stage's leaves: A6 Transfer to an operator; D1 Payment to an institution or the state; A3 Saving and subscribing to changes. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Application and decision. | Shared |
| B7 Trust and source | Exam body as source, with date. | Pattern shared; source changes |
| B8 Help and expert | Preparation tutor. | Shared position; expert type changes |
| Account functions reached | F-47 Catalog: 5 courses for teens, 2 for parents; F-31 Program card; F-40 Booking B "step by step"; F-34 Applications; F-32 Favorites and saved shortlists with deadline al…; F-49 Free sessions by plan: 2 per month; F-80 Access check and an "Apply" button on the unive… (proposed); F-81 Application deadlines and start dates on the co… (proposed). 19 non-shell functions reach this stage in total. | See 7 |

#### 5. Application and decision

Demand: 1.7 % of in-scope intent (range 0.2 % to 6.3 %). Next stage: 6. Recognition, price, funding. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Submit applications and follow decisions. | Pattern shared; text changes |
| B2 Task entry | Deadline calendar; application starter; document checklist. Entry intents by weight: W06.05 Prepare application documents (0.9 %); W06.04 Find out the application procedure and deadlines (0.8 %); W06.08 Find out the decision, offer status, enrollment (0.1 %). | Stage-specific |
| B3 Results | Application card with a status chain: draft, submitted, decision. | Pattern shared; card type changes |
| B4 Detail and compare | Offers side by side. | Pattern shared; fields change |
| B5 Actions and gates | Application fee goes to the institution outside the cart (D1, G-5); paid packages in the cart (B). Transactions most tied to this stage's leaves: B2 One-off expert service; A6 Transfer to an operator; B3 Package. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Recognition, price, funding. | Shared |
| B7 Trust and source | Deadline source; date the status was last checked. | Pattern shared; source changes |
| B8 Help and expert | Application expert. | Shared position; expert type changes |
| Account functions reached | F-34 Applications; F-31 Program card; F-40 Booking B "step by step"; F-35 Applying in three ways; F-80 Access check and an "Apply" button on the unive… (proposed); F-32 Favorites and saved shortlists with deadline al…; F-39 Booking A "like a taxi"; F-37 Admission services and packages (proposed). 16 non-shell functions reach this stage in total. | See 7 |

#### 6. Recognition, price, funding

Demand: 5.9 % of in-scope intent (range 1.2 % to 16.0 %). Next stage: 7. Relocation and living conditions. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Confirm recognition of qualifications and fund the route. | Pattern shared; text changes |
| B2 Task entry | Recognition check; tuition and budget; scholarships and loans. Entry intents by weight: W09.01 Find out the cost of study (2.7 %); W09.03 Find scholarships and grants (1.8 %); W09.05 Find free and low-cost education (0.7 %). | Stage-specific |
| B3 Results | Scholarship card; recognition case; budget sheet. | Pattern shared; card type changes |
| B4 Detail and compare | Total cost per option: tuition plus living. | Pattern shared; fields change |
| B5 Actions and gates | Financing applications; translation and certification through a partner (phase 2). Transactions most tied to this stage's leaves: A3 Saving and subscribing to changes; B2 One-off expert service; A6 Transfer to an operator. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Relocation and living conditions. | Shared |
| B7 Trust and source | Recognising authority as source; funding deadlines with date. | Pattern shared; source changes |
| B8 Help and expert | Funding adviser. | Shared position; expert type changes |
| Account functions reached | F-31 Program card; F-33 Comparison of up to 5 programs; F-32 Favorites and saved shortlists with deadline al…; F-34 Applications; F-78 Route budget (proposed); F-30 Results; F-29 Search; F-40 Booking B "step by step". 24 non-shell functions reach this stage in total. | See 7 |

#### 7. Relocation and living conditions

Demand: 2.3 % of in-scope intent (range 0.1 % to 20.5 %). Next stage: 8. Studies and practice. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Prepare the move: visa, right to work, housing, insurance. | Pattern shared; text changes |
| B2 Task entry | Visa step checklist; housing finder; insurance and health. Entry intents by weight: W10.02 Get the right to work and stay after study (1.3 %); W10.01 Get a student visa (0.8 %); W11.01 Find housing (0.2 %). | Stage-specific |
| B3 Results | Visa checklist; housing card. | Pattern shared; card type changes |
| B4 Detail and compare | Housing options side by side. | Pattern shared; fields change |
| B5 Actions and gates | Partner payments outside the cart (C); insurance. Transactions most tied to this stage's leaves: A6 Transfer to an operator; C1 Service of an authorized partner; D1 Payment to an institution or the state. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Studies and practice. | Shared |
| B7 Trust and source | Government source and date for visa and work rules. | Pattern shared; source changes |
| B8 Help and expert | Relocation support. | Shared position; expert type changes |
| Account functions reached | F-40 Booking B "step by step"; F-31 Program card; F-34 Applications; F-37 Admission services and packages (proposed); F-32 Favorites and saved shortlists with deadline al…; F-39 Booking A "like a taxi"; F-24 Screening result; F-38 Catalog. 19 non-shell functions reach this stage in total. | See 7 |

#### 8. Studies and practice

Demand: 9.1 % of in-scope intent (range 1.3 % to 72.4 %). Next stage: 9. Transfer, change, completion. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Study successfully: schedule, grades, materials, practice. | Pattern shared; text changes |
| B2 Task entry | Schedule; grading-scale explainer; subject materials; internship search. Entry intents by weight: W13.01 Study a school subject (3.1 %); W13.03 Find a textbook, notes, summary, sample (2.5 %); W13.04 Find out a subject's rules (1.9 %). | Stage-specific |
| B3 Results | Lesson or course card; study-material card. | Pattern shared; card type changes |
| B4 Detail and compare | Grading systems converted. | Pattern shared; fields change |
| B5 Actions and gates | Paid sessions and packages managed after purchase (V36). Transactions most tied to this stage's leaves: A3 Saving and subscribing to changes; B4 Course or session; B1 Plan subscription. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Transfer, change, completion. | Shared |
| B7 Trust and source | Source of the grading rules. | Pattern shared; source changes |
| B8 Help and expert | Tutor or mentor. | Shared position; expert type changes |
| Account functions reached | F-47 Catalog: 5 courses for teens, 2 for parents; F-49 Free sessions by plan: 2 per month; F-40 Booking B "step by step"; F-50 Schedule, "My courses", session, online class; F-38 Catalog; F-51 Events; F-48 Enroll a child, buy a paid course; F-76 Student's free time (proposed). 21 non-shell functions reach this stage in total. | See 7 |

#### 9. Transfer, change, completion

Demand: 0.2 % of in-scope intent (range 0.0 % to 0.5 %). Next stage: 1. Goal and route. Content in the blocks below is **inference** drawn from the stage's leaves and functions; the leaf and function lists are **fact** from the deep map.

| Block | Content at this stage | Class |
|---|---|---|
| B1 Stage header | Transfer, pause, change course or complete. | Pattern shared; text changes |
| B2 Task entry | Rules lookup: attendance, transfer, leave, withdrawal. Entry intents by weight: W12.03 Find out study rules (0.2 %). | Stage-specific |
| B3 Results | Institution rule card. | Pattern shared; card type changes |
| B4 Detail and compare | Transfer against pause against change. | Pattern shared; fields change |
| B5 Actions and gates | Operations on paid items: reschedule, pause, refund (class E). Transactions most tied to this stage's leaves: B2 One-off expert service; A3 Saving and subscribing to changes; A6 Transfer to an operator. | Gate rules shared; actions change |
| B6 Save and next step | Reminders and handover to Goal and route. | Shared |
| B7 Trust and source | Institution's own regulation as source, with date. | Pattern shared; source changes |
| B8 Help and expert | Student-support adviser. | Shared position; expert type changes |
| Account functions reached | F-40 Booking B "step by step"; F-34 Applications; F-39 Booking A "like a taxi"; F-38 Catalog; F-32 Favorites and saved shortlists with deadline al…; F-29 Search; F-47 Catalog: 5 courses for teens, 2 for parents; F-31 Program card. 10 non-shell functions reach this stage in total. | See 7 |

## 7. Elements by variability class

Account functions (`docs/site-lk/ontology.json`) are placed by how many of the nine stages the leaf → value → function chain reaches. **Fact:** counts. **Inference:** the class thresholds (7–9 stages cross-cutting, 3–6 recurring, 1–2 stage-specific); shell is set by the function's group and service in the canon.

| Class | Functions reached | Meaning for the page |
|---|---|---|
| Shell (same on every stage and role) | 14 | Lives in the top bar, bottom bar, profile or role views. |
| Cross-cutting (7–9 stages; content changes) | 12 | Same component on most stage pages; text, data and source change. |
| Recurring (3–6 stages) | 18 | Appears on some stages; build once, mount where needed. |
| Stage-specific (1–2 stages) | 4 | Built for a single moment of the journey. |

Functions in the catalogue: 90. Reached through leaves: 48. Not reached: 42; **inference:** these belong to the expert account, the guest and teen views, the Club and the root, which are role and shell concerns rather than stage content.

| Function | Name | Service | Status in canon | Class | Stages reached |
|---|---|---|---|---|---|
| F-31 | Program card | SV02 | Working | cross | 1 2 3 4 5 6 7 8 9 |
| F-29 | Search | SV02 | Working | cross | 1 2 3 4 5 6 7 9 |
| F-32 | Favorites and saved shortlists with deadline alerts | SV02 | Working | cross | 1 2 3 4 5 6 7 8 9 |
| F-33 | Comparison of up to 5 programs | SV02 | Working | cross | 1 2 3 4 5 6 7 |
| F-30 | Results: filters by budget and ranking position, sorting, clearing filters | SV02 | Working | recurring | 1 2 3 5 6 7 |
| F-51 | Events: Club meetings, webinars, tours and partners' open days | SV07 | Working | cross | 1 2 4 6 7 8 9 |
| F-16 | Notifications and settings | R0 | Working | shell | 1 2 3 4 5 6 7 8 9 |
| F-22 | "Coming soon": Professions, Internships, Relocation, Journal | R0 | Proposed or not live | shell | 1 2 3 4 5 6 7 8 9 |
| F-53 | Partner page | SV07 | Working | recurring | 1 2 6 7 8 |
| F-47 | Catalog: 5 courses for teens, 2 for parents | SV05 | Working | cross | 1 2 4 6 7 8 9 |
| F-34 | Applications: statuses, application progress, documents (for example, 2 of 4) | SV03 | Working | cross | 1 2 3 4 5 6 7 8 9 |
| F-24 | Screening result | SV01 | Working | recurring | 1 2 6 7 8 |
| F-81 | Application deadlines and start dates on the course and program card | SV03 | Proposed or not live | recurring | 1 2 4 5 6 8 |
| F-40 | Booking B "step by step": for whom, what to discuss, when, who will conduct it | SV06 | Working | cross | 1 2 3 4 5 6 7 8 9 |
| F-52 | Booking for family members and a pass with QR or a link | SV07 | Working | stage | 2 |
| F-43 | My bookings | SV06 | Working | recurring | 1 2 6 |
| F-23 | Screening "First look at professions" | SV01 | Working | recurring | 1 2 8 |
| F-49 | Free sessions by plan: 2 per month | SV05 | Working | recurring | 2 4 8 |
| F-50 | Schedule, "My courses", session, online class | SV05 | Working | recurring | 1 2 4 6 8 |
| F-35 | Applying in three ways: university website, via the portal, with an expert | SV03 | Working | recurring | 2 3 4 5 6 |
| F-76 | Student's free time: marking convenient and inconvenient time in the app | SV05 | Proposed or not live | recurring | 1 2 6 8 |
| F-06 | Search across the Club | R0 | Working | shell | 2 4 8 |
| F-17 | Personal data, country, language, price currency | R0 | Working | shell | 1 2 6 7 |
| F-78 | Route budget | SV10 | Proposed or not live | cross | 1 2 3 4 5 6 7 8 |
| F-38 | Catalog | SV06 | Working | cross | 2 3 4 5 6 7 8 9 |
| F-80 | Access check and an "Apply" button on the university card | SV03 | Proposed or not live | recurring | 2 3 4 5 6 |
| F-39 | Booking A "like a taxi" | SV06 | Working | cross | 1 2 3 5 6 7 8 9 |
| F-05 | Activity: transaction feed filtered by service, with a card for each | R0 | Working | shell | 2 6 7 |
| F-19 | Payment and receipts: cards, payment history, receipt | R0 | Working | shell | 2 4 6 7 8 |
| F-74 | Session operations: reschedule and cancel with the balance and refund terms | SV05 | Proposed or not live | stage | 2 |
| F-37 | Admission services and packages | SV08 | Proposed or not live | recurring | 1 2 3 5 6 7 |
| F-08 | Family | R0 | Working | shell | 1 2 3 4 5 6 7 |
| F-25 | Big Five and RIASEC tests | TEEN | Working | shell | 1 2 |
| F-01 | Home | R0 | Working | shell | 1 2 |
| F-69 | Matching | SV06 | Proposed or not live | recurring | 2 3 5 7 8 9 |
| F-21 | Documents and reports | SV09 | Working | shell | 1 5 6 7 8 9 |
| F-48 | Enroll a child, buy a paid course | SV05 | Working | recurring | 2 4 8 |
| F-27 | Review of results with an expert, based on the report | SV06 | Working | cross | 1 2 3 4 6 7 8 |
| F-36 | Application form via the portal in 4 steps | SV03 | Proposed or not live | recurring | 1 2 3 5 6 7 |
| F-67 | Club entry | GST | Working | shell | 5 6 |
| F-26 | Career guidance packages 1, 2, 3 | SV01 | Working | recurring | 1 2 6 7 8 |
| F-20 | Help: 7 questions with search, mentor, support, call | R0 | Working | shell | 6 7 |
| F-64 | Guest home: what the Club offers and how to join | GST | Working | shell | 5 6 |
| F-09 | Child account: teen app inside the subscription | TEEN | Working | shell | 3 4 5 6 |
| F-28 | Reports for each child: screening, Big Five, RIASEC | SV01 | Working | recurring | 1 3 4 |
| F-45 | Past sessions with the expert's conclusion | SV06 | Working | recurring | 1 3 4 |
| F-79 | Built-in browser: the university website opens inside the app | SV02 | Proposed or not live | stage | 2 |
| F-70 | Allocator | SV06 | Proposed or not live | stage | 2 8 |

## 8. Cross-stage rules the blocks must obey

- One primary action per screen; a payment to an institution or partner never shares the cart with MainExperts items (G-5).

- Registration is forced only before payment (G-1); the cart survives sign-in.

- A teen cannot pay or apply; the same button becomes a request to the parent (G-2, A7).

- Twenty programmes are free; the rest need the Club (G-3). Subscription is its own screen, not a cart line (G-4).

- Every fact on a page carries source, date and a link (project data rule). Sources are market-bound: O*NET and ESCO for professions, hh.ru for the Russian labour market; MENA sources are fragmented and paywalled (**gap**).

## 9. Risks, weak points, what to verify

1. **Search intent is not site behaviour.** All weights are what people type into search engines, not what visitors of this platform do. Cost of error: a menu built for searchers, not users. Verify with the first analytics from the funnel.

2. **Stage 2 dominates the data.** Equal-market averaging helps but does not remove it; the top bar will look search-led. This is intended; the in-process stages are sized by design, not by demand (section 2.1).

3. **Noisy markets.** AE, CA, CH, CN, ES, HK, SG have under 50 000 observations; their stage mix and section eligibility are indicative only.

4. **Leaf → value → function links are the author's markup**, not independently verified. The element footprints in section 7 stand on them. Verify with a blind expert sample (as proposed for the deep map).

5. **Block contents in 6.2 are design inference.** Leaves and functions are facts; the card types, trust sources and gates are proposals that need product and legal review.

6. **Thresholds are mine** (5 % and 6 markets; stage-spread classes). A different cut changes the section list; the ranking table lets the founder move it.

7. **Study materials (W13)** skew Italy and stage 8; whether they belong in the product scope is a founder decision (recommendation: keep them outside the first-level menu until scope is decided).

8. **Exams (SV04) and several services have no computed weight**; a measurement gap, not evidence of low demand.

9. **Footer legal and prices by market are not drafted** (gap); the structure is ready, the content needs the lawyer and a price table.

## 10. Sources and files

- Data: `data/ontology-v4/leaf_by_country_share.csv`, `country_weights.json`, `leaf_value_links.json`, `leaf_value_cabinet_tx.csv`, `ontology_v4_schema.json`; canon `docs/site-lk/ontology.json`, `docs/34-karta-sajt-lk.md`; journey `docs/cjm-ontology/journey.yaml`, `docs/26`, `docs/32`; deep map `docs/38` §13.4 and `docs/39`.

- Output data: `data/site-nav/stage_demand.csv`, `service_ranking.csv`, `market_variants.csv`, `function_classes.csv`. Code: `research/ontology-v4/nav_common.py`, `nav_calc.py`, `nav_spec.py`.
