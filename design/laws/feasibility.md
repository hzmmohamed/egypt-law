# Ordinary laws and the Official Gazette: feasibility

Research date: 2026-12-11. Desk research only: pages and small samples (about 2.3 MB fetched in total), no pipeline built.
Companion file: [`pilot-candidates.json`](pilot-candidates.json).

## Recommendation

1. **Pilot: Law 107/2013 on protest.** It has an original, one Constitutional Court ruling (3 Dec 2016, art. 10) and one amending law (14/2017). All three are on Manshurat as clean scans of the Gazette pages, about 8 pages in all, and the Gazette issue numbers are on the page headers. Wikisource has a second, independent text to cross-check the OCR against. This is the smallest real "law as git history", and it exercises every part of the model: enactment, amendment, and a court ruling that changes the text in force.
2. **Second: Law 174/2005 on presidential elections.** It has the original, three 2012 amending acts (each 2-7 pages, Gazette headers verified) and its replacement by Decree-law 22/2014. That is a closed history: the law begins, changes and ends.
3. **Source of record: Manshurat (AUC) PDFs, which are scans of the Gazette pages, OCR'd with the existing Tesseract-Arabic pipeline.** Wikisource serves as a cross-check, never as the text of record. Manshurat's "relations" page is the starting list of amendments, but it is incomplete, so each history needs a manual check (see below).
4. **Copyright is not the blocker.** Law 82/2002 art. 141 excludes official documents from protection, which covers the laws themselves and, in our reading, the Gazette scans too. The real constraints are Manshurat's terms ("copyright is held by the author(s)") over its own *compilation* and HTML consolidations, and its crawl-delay of 10 seconds. Write to Manshurat (lsr@aucegypt.edu) before any bulk use. A per-law pilot is fine without asking.
5. **Blocked or not worth it now:** IDSC (paid subscription; all rights reserved), Amiria and laalaws (paid), Library of Congress (Cloudflare challenge to scripts; only 1991-2016 anyway), CRL (bot wall), parliament.gov.eg (unreachable), eregistry (expired TLS certificate). No official free online Gazette exists, even though a 2014 court ruling ordered one.

## Source table

| Source | Coverage | Format | Amendment history / consolidation | Access | Terms / licence | Quality (sample) |
|---|---|---|---|---|---|---|
| **Manshurat** (manshurat.org; AUC Law & Society Research Unit) | Thousands of laws, decrees and rulings, 1920s-2025; strongest on public law | PDF = scans of the Gazette pages (no text layer); some HTML consolidations (e.g. Penal Code) | Yes: a per-law "relations" page ("تم تعديله بواسطة") plus metadata (issue date, publication date, date in force, status). Incomplete (misses the repeal of 73/1956 by 45/2014) | Free, no login. No API or bulk. robots.txt allows /node/ and /file/ but asks for Crawl-delay 10 | No licence. About page: "Copyright is held by the author(s) unless otherwise stated. Requests for permission ... to the author(s)" | 107/2013: 7-page scan of al-Jarida al-Rasmiya no. 47 (mukarrar), 24 Nov 2013. Clean typeset and OCR-friendly |
| **Arabic Wikisource** | About 20 Egyptian laws (category قوانين مصر, 75 pages including the State Council law split article by article) | Wikitext; API works | No: a single version per page, often the original or an unstated consolidation | Free; MediaWiki API, raw wikitext | Official texts are public domain; page layout CC BY-SA | 107/2013 copy has preamble errors (349 for 394/1954; 13 for 113/2008), so it is press-sourced. "قانون العقوبات المصري" is an essay, not the code |
| **IDSC Egyptian Legislation Portal** (elpai.idsc.gov.eg) | Claims 290,000+ laws and 100,000+ rulings since 1828 | Web app | Probably (commercial-grade), not seen | Subscription required (half-yearly or yearly, individual or institution). Login. robots.txt returns a maintenance page | "جميع الحقوق محفوظة © مركز المعلومات" | Not sampled: gated |
| **Al-Amiria / laalaws** (alamiria.laalaws.com → alamiria-ai.laalaws.com) | Gazette publisher's commercial database | Web app | Unknown | Paid | Commercial | Not sampled |
| **Library of Congress**, Foreign Legal Gazettes | Egypt: **1,289 issues, 1991-2016** (LoC blog, May 2022); title al-Jarīdah al-rasmīyah (LCCN 79646107) | Page scans (PDF/images), with keyword metadata | No, raw gazettes | loc.gov JSON API exists, but every loc.gov and www.loc.gov URL returned a Cloudflare "Just a moment" challenge (HTTP 403) to curl. lccn.loc.gov MARC works | LoC says most digitised gazettes are not restricted by copyright; the item rights statement was **not verified** (blocked) | Not sampled: blocked |
| **Internet Archive**, `AAlexandrina-4254xx` items | 30 issues of al-Jarida al-Rasmiya, 2013-2014 (Bibliotheca Alexandrina catalogue numbers, uploaded 2025 by a third-party account, not by BA) | 300 ppi scans + IA's Tesseract OCR (txt, hOCR) | No | Free; IA advancedsearch and metadata APIs | No licence stated; provenance is a third-party upload | Issue no. 51, 19 Dec 2013: OCR is noisy (digits garbled, masthead unreadable) |
| **CRL** (Center for Research Libraries) | al-Waqa'i' al-Misriyya digitised: Jul 1829-; 1865-69; 1875-77; Jan-Jun 1882; 1883; 1895 (via Duke "Digital Cairo" requests). Microfiche 1883-1920; LoC film 1887-1993 (partial) | Microfilm scans | No | catalog.crl.edu and digitalcollections.crl.edu returned HTTP 202 with an empty body (bot wall) | CRL digitises "when copyright allows" | Not sampled: blocked. Historical only |
| **HathiTrust** | No holdings found for OCLC 6023952, 12568479, 7631754 or 754543033 | n/a | n/a | Volumes API works; catalogue search 403 | n/a | n/a |
| **Hugging Face** `dataflare/egypt-legal-corpus` | 2,434 docs, 25M tokens | Parquet: text, categories, law_name | Mixed: some files are consolidations "حسب احداث التعديلات"; no dates or citations | Free download; datasets-server API | MIT, but provenance not stated: the licence is not the uploader's to give for third-party compilations | Row 1 is a personal-status compilation of unknown edition. Not usable as a source of record |
| **Hugging Face** `Sukuna404/egyptian_laws_dataset` | 479 laws in force (repealed ones filtered out) | Parquet: law_name, text, tokens | Current text only | Free | MIT; provenance not stated | Includes 2025 laws (e.g. Criminal Procedure 174/2025). No citations |
| **WIPO Lex** | Egypt IP and some related laws: 1 main IP law, 17 regulations, 8 IP-related laws (Penal Code to 2018, Civil Code to 55/1970) | PDF, Arabic and English | Consolidations "amended up to ..." | Free | WIPO terms of use | Law 82/2002 consolidated to Law 178/2020 |
| **ILO NATLEX** | Labour and social laws | Metadata; links to Manshurat PDFs | No | Free | n/a | 14/2025 points to Manshurat as its e-source |
| **eregistry.errada.gov.eg** (ERRADA) | Said to hold 3,000+ business-related acts | n/a | n/a | TLS certificate **expired** (curl error 60); not bypassed | n/a | Not sampled |
| **parliament.gov.eg** | Bills and debates | n/a | n/a | HTTPS: incomplete certificate chain; HTTP: timeout | n/a | Not sampled |
| **elections.eg** (National Election Authority) | Election laws, English PDFs | PDF | Some consolidated | Free | Not checked | Seen in search only |
| **Law-firm and blog compilations** (mohamah.net, alberonsy.com, lawyeregypt.net, eg.andersen.com) | Many laws, often current consolidations | HTML or PDF | Ad hoc notes such as "معدل بالقانون ..." | Free | Their own sites' terms; editorial work | Useful for finding Gazette issue numbers (e.g. 45/2014 = no. 23 tabi', 5 Jun 2014), not as a text of record |
| **"Arab Legal Portal"** | Not found as an Egypt source. Birzeit's Al-Muqtafi is Palestinian only | | | | | |
| **GAFI and ministry sites** | gafi.gov.eg redirects and was not explored; the Egyptian Drug Authority publishes its own laws and decrees | | | | | Sector-specific, current text only |

## 1. Gazette archives

**Library of Congress.** The catalogue record (fetched as MARCXML from `https://lccn.loc.gov/79646107/marcxml`, which works) gives the title as *al-Jarīdah al-rasmīyah* / الجريدة الرسمية, published by the Presidency, weekly, from "al-Sanah 14., al-ʻadad 36 (9 Sibtambir 1971)-". The record has three 856 links:
- `https://hdl.loc.gov/loc.law/llflg.79646107`: the online Foreign Legal Gazettes collection;
- `https://hdl.loc.gov/loc.law/stacksnewspaper.79646107`: "Available onsite via Stacks. October 1, 2019 - June 30, 2024", i.e. reading room only;
- `https://hdl.loc.gov/loc.law/llscd.201000193261267`: "No. 26-52, 1971 July - Dec.".

The LoC Law Library blog (May 2022) says "the collection from Egypt contains 1,289 gazettes from 1991-2016", with keywords per item. Items are page scans. A further blog post (Feb 2023) says the Library sent 1.76M gazette pages for digitisation and that "the vast majority of digitized gazettes are not restricted by copyright". Item IDs follow the pattern `eg19910808_00` (`eg` + YYYYMMDD + `_NN`).

**Enumeration (untested: blocked).** The documented loc.gov API is `https://www.loc.gov/collections/foreign-legal-gazettes/?fo=json&fa=location:egypt&c=100&sp=<page>` (or `https://www.loc.gov/search/?q=...&fa=partof:foreign+legal+gazettes&fo=json`), then `https://www.loc.gov/item/<id>/?fo=json` per item, which lists `resources[].files` (images or PDF on tile.loc.gov). From this machine, every www.loc.gov and loc.gov URL, including `?fo=json`, returned a Cloudflare JS challenge (HTTP 403). robots.txt only disallows /search and a few paths and asks for Crawl-Delay 5. **Rights statement, exact item count and the 1991-2016 range are from the blog, not verified per item.** Getting at it needs a browser session or a request to LoC, which is outside this research's rules.

Coverage is 1991-2016 only, with gaps (the catalogue's "latest issue consulted" is 1993). It does not cover the pre-1991 base texts of most laws.

**Other archives.**
- **CRL**: al-Waqa'i' al-Misriyya is digitised for 1829-1895 in patches (records 24211, 24072, 24236, 24331, 24428, 24434, 951664 on digitalcollections.crl.edu). There is microfiche for 1883-1920, LoC microfilm for 1887-1993 (gappy), and a single 1979 issue of al-Jarida al-Rasmiya. The sites block scripted access. These are historical issues, useful for pre-1923 material only.
- **Duke "Digital Cairo" (Caire moderne)**: ran the CRL digitisation requests (posts from Feb, Mar and Jul 2024). The 2020-era post `?p=674` is now gone (HTTP 410 "site no longer available").
- **Internet Archive**: 30 issues of al-Jarida al-Rasmiya 2013-2014 under `AAlexandrina-425492` ... `425521`. Each has a PDF of about 3 MB and IA's own OCR (txt about 70 KB per issue). These were uploaded by a third-party account, apparently from Bibliotheca Alexandrina's digital library, with no licence. There are also scattered al-Waqa'i' items (issue 1 of 1828, issues of Jan 1895).
- **HathiTrust**: nothing under the gazette's OCLC numbers.
- **Bibliotheca Alexandrina** itself: not checked directly. The IA items show that BA has digitised at least 2013-2014.
- **Amiria press** (الهيئة العامة لشئون المطابع الأميرية): sells the Gazette in print and via the paid laalaws portal. alamiria.gov.eg redirects to alamiria.com, which returned 404.

**Official free online access: none found.** On 24 Jun 2014 the Administrative Court (case 63089 / judicial year 66) ordered the Amiria press to put the Gazette and al-Waqa'i' online free of charge, and on 16 Dec 2014 it rejected the press's application to stay that order (case 79882 / jy 68). Both rulings are on Manshurat (nodes 1028 and 13221). We found no evidence that the order was implemented. The only "official" route today is IDSC's paid subscription.

## 2. Legislation sources (details beyond the table)

**Manshurat.** Its metadata schema per document: type, number, year, issuer name and capacity, issue date, publication date, date in force, status (معدل / ملغي / ...), and a relations page (amended by, rulings on it, regulations). The PDFs are image-only Gazette pages (Producer: pdfimage.com) and carry the Gazette masthead line, e.g. "الجريدة الرسمية - العدد 47 (مكرر) في 24 نوفمبر سنة 2013". So **the Gazette citation can be read from the scan itself**, which is the provenance the project wants. Data-quality issues seen:
- relations miss repeals: 73/1956 shows "معدل" with no link to 45/2014, which repealed it;
- duplicates (46/2011 listed twice; 13/2000 twice);
- some titles lack the act number ("سنة 1990");
- the Penal Code issue date is given as 31 Jul 1937, but the decree is dated 21 Jul 1937 (23 Jumada I).

The site is a Drupal app. The node pages, `/node/<n>/relations` and `/file/<id>/download?token=...` work without login, and the tokens are embedded in the node page.

**Wikisource.** It is useful for a second reading of the text and for laws whose scans are poor. It has no provenance or citation fields (the `{{قانون}}` template holds number, year, country, and repealed/repealed-by). Its pages include 1/2000, 8/2002, 82/2002, 107/2013, 119/2008, 148/2019, 162/1958, 174/2005, 281/1994, 354/1954, 49/1977, 103/1961, 121/1983, 13/1968 and 14/2025.

**IDSC.** The about page says the portal belongs to the "Works Fund" (صندوق المصنفات) of IDSC, was set up in 1998, and covers 290,000+ legislative texts and 100,000+ rulings since 1828. Its fees page (`/Bundles`) offers Egyptian legislation, rulings and State Council fatwas, half-yearly or yearly, after login. The `/Legislations` 500 error was not retested; the search UI is at `/GeneralSearch/LegalDatabases?tab=legislation`. IDSC is the only source that plausibly has complete amendment chains with Gazette citations for all laws. It is the natural partner for scale.

**Hugging Face.** Both datasets are MIT-labelled scrapes with no source, edition or date. Treat them as leads (which laws exist, rough current text), never as text of record. The MIT label cannot license material the uploaders didn't author.

## 3. Copyright and reuse

Law 82/2002 (Intellectual Property Rights), Book Three, **art. 141**, as given on Arabic Wikisource (`قانون 82 لسنة 2002 - مصر`, rev. 2018-01-13). WIPO Lex's Arabic consolidation to Law 178/2020 (`https://www.wipo.int/wipolex/en/legislation/details/22066`) is the better text to cite. Its art. 141 was not re-read, so an amendment there is unverified, though none is known.

> **مادة 141**
> لا تشمل الحماية مجرد الأفكار والإجراءات وأساليب العمل وطرق التشغيل والمفاهيم والمبادئ والاكتشافات والبيانات ولو كان معبرًا عنها أو موصوفة أو موضحة أو مدرجة في مصنف.
> كذلك لا تشمل ما يلي:
> أولا- الوثائق الرسمية: أيًا كانت لغتها الأصلية أو اللغة المنقولة إليها مثل نصوص القوانين واللوائح والقرارات والاتفاقات الدولية والأحكام القضائية وأحكام المحكمين والقرارات الصادرة من اللجان الإدارية ذات الاختصاص القضائي.
> ثانيا- أخبار الحوادث والوقائع الجارية التي تكون مجرد أخبار صحفية.
> ومع ذلك تتمتع مجموعات ما تقدم بالحماية إذا تميز جمعها بالابتكار في الترتيب والعرض أو بأي مجهود جدير بالحماية.

(Spelling normalised from the Wikisource copy, which has typos such as "آلافكار".)

This means:
- **Texts of laws, decrees, regulations, treaties and court rulings**, in Arabic or in translation: not protected. We may republish them, including Constitutional Court rulings that change a law. This confirms the README's claim.
- **Gazette scans**: the content is official documents. Law 82/2002 has no typographical-arrangement right that we found (not checked by counsel). Non-legal content in al-Waqa'i' (company notices, names of individuals) is not "official documents" in the same sense and raises privacy questions, so we should republish only the legal texts, not whole issues.
- **Compilations** (last paragraph): "collections of the above are protected if their compilation is distinguished by innovation in arrangement and presentation or any effort worthy of protection". That covers Manshurat's database (selection, metadata, relations), its HTML consolidations, IDSC, laalaws and editorial consolidations generally. Taking individual official texts from them is fine. Copying their structure, metadata or consolidations wholesale is not safe without permission. Our own consolidations, rebuilt from the acts, are ours.
- **Library of Congress**: its own statements say most gazettes are "not restricted by copyright". The per-item rights field is unverified. Scripted access is blocked by Cloudflare regardless of rights.
- **Hugging Face MIT labels**: not reliable, because the provenance is unknown.

## 4. Pilot candidates (summary; full data in the JSON)

| Law | Size | Changes found | Gazette citations | All texts free? | OCR |
|---|---|---|---|---|---|
| **107/2013 protest** | ~25 articles, 7 pp. | SCC ruling 3 Dec 2016 (art. 10); Law 14/2017 | Original: no. 47 mukarrar, 24 Nov 2013; 14/2017: no. 17 mukarrar (a), 30 Apr 2017 (both read off the scans) | Yes (Manshurat) | ~8 clean pages; Wikisource cross-check |
| **174/2005 presidential elections** | ~60 articles | DL 12/2012, Law 15/2012, Law 22/2012; replaced by DL 22/2014 | 12/2012: no. 3 tabi', 19 Jan 2012; 15/2012: no. 13 mukarrar, 26 Mar 2012; 22/2012: no. 20 mukarrar, 20 May 2012 (read off scans); original and 22/2014: dates only | Yes | Yes; Wikisource original as cross-check |
| **25/1929 personal status** (+ 25/1920) | ~25 articles | 103/1958, 44/1979 (struck down 1985), 100/1985, 33/1992, art. 20 amendment, 2/2006, 140/2017 | Not checked (only the 1929 publication date: 25 Mar 1929) | Probably (Manshurat) | Yes, older scans |
| **73/1956 political rights** | ~50 articles | ~22 acts 1972-2014; repealed by 45/2014 (no. 23 tabi', 5 Jun 2014, per a secondary source) | Mostly not checked | Probably | Yes, many |
| **14/2025 Labour Law** | ~300 articles | None yet | Date only (3 May 2025) | Yes (Manshurat scan + Wikisource) | Optional |
| Penal Code 58/1937 | ~400 articles | 60+ acts on Manshurat, list incomplete | n/a | Partly | Heavy. Not a pilot |
| Civil Code 131/1948 | ~1,149 articles | Few (WIPO: to 55/1970) | n/a | Not checked | Heavy. Phase two |

## 5. Path

1. **Pilot 107/2013 now.** Fetch three PDFs from Manshurat at 10-second spacing (about 150 KB) plus the SCC ruling PDF. Save them under `sources/` with sha256, as for the constitutions. OCR them with the existing Kedro `ocr` pipeline and cross-check against Wikisource. The commits: 2013-11-25 (Decree-law 107/2013), 2016-12-? (SCC ruling: art. 10 struck out; the date in force is the day after publication, so it needs the ruling's Gazette issue), and 2017-05-01 (Law 14/2017). This needs a `law/<slug>/art-NNN.md` layout next to `constitution/`. That is a design decision to take before building.
2. **Then 174/2005**, to test a closed history (repeal) and decree-laws issued by SCAF. Before building it, check whether any amendment between 2005 and 2011 exists that Manshurat doesn't list. One way is to read the preambles of the 2012 acts, which cite the law "as amended by ...".
3. **Amendment discovery rule:** Manshurat relations + the preamble of each amending act + the "as amended by" clauses + a news or law-firm cross-check. Record every act in the timeline config with its Gazette issue as read off the scan.
4. **Ask permission (needed for scale, not for the pilot):**
   - **Manshurat / AUC LSRU** (lsr@aucegypt.edu): to reuse their metadata and relations, to fetch in bulk at a rate they set, and perhaps to share their PDF archive directly. Offer attribution and give back corrections (e.g. the missing 45/2014 repeal).
   - **IDSC** (elp@idsc.gov.eg): an open-data or research arrangement for amendment chains with Gazette citations, the only plausibly complete source.
   - **Library of Congress**: ask the Law Library for bulk access to the Egypt gazette set (1991-2016), or use their bulk-data guidance. Scripted API access is currently blocked by Cloudflare from here.
5. **Blocked:** IDSC and laalaws content (paid; don't), LoC API (Cloudflare), CRL (bot wall), eregistry (expired TLS; not bypassed), parliament.gov.eg (unreachable). No official free Gazette exists to build on.

## What could not be verified

- LoC: rights statement per item, exact item count, the 1991-2016 range (blog figure only) and the API field names, because of the Cloudflare block.
- Whether Decree-law 22/2014 expressly repeals 174/2005. It replaces it in practice, but the repeal clause was not read.
- Gazette issue numbers for the SCC 2016 ruling, the 174/2005 original, 22/2014, 14/2025 and all 25/1929 and 73/1956 amendments.
- Whether 174/2005 or 107/2013 had amendments that Manshurat does not list.
- The 1985 Constitutional Court ruling against 44/1979, which is from memory.
- Whether art. 141 was changed by Law 178/2020 (WIPO consolidation not opened), and whether Egyptian law protects a Gazette's typography (no lawyer consulted).
- IDSC's actual coverage and amendment data (gated), and the `/Legislations` 500 error (not retested).
- GAFI and ministry sites: not explored beyond one redirect.

## URLs relied on

Library of Congress
- https://lccn.loc.gov/79646107/marcxml (catalogue record; works)
- https://www.loc.gov/item/79646107/?fo=json (403, Cloudflare)
- https://www.loc.gov/item/eg19910808_00/ (example item, from the brief; not fetched)
- https://hdl.loc.gov/loc.law/llflg.79646107 , https://hdl.loc.gov/loc.law/stacksnewspaper.79646107 , https://hdl.loc.gov/loc.law/llscd.201000193261267 (from MARC 856)
- https://blogs.loc.gov/law/2022/05/new-online-collection-foreign-legal-gazettes/
- https://blogs.loc.gov/law/2023/02/celebrating-over-10000-foreign-legal-gazette-issues-now-online/
- https://blogs.loc.gov/law/2019/08/egyptian-gazette-pic-of-the-week/
- https://www.loc.gov/collections/foreign-legal-gazettes/about-this-collection/ (search result only)
- https://www.loc.gov/robots.txt

Other gazette archives
- https://archive.org/advancedsearch.php (queries on الجريدة الرسمية / الوقائع المصرية)
- https://archive.org/metadata/AAlexandrina-425510 and https://archive.org/details/AAlexandrina-425510
- https://catalog.crl.edu/Record/3c864ed0-8e94-5028-b33a-d318a7dfdc0c/Details (blocked; search snippet)
- https://digitalcollections.crl.edu/record/24211 (blocked; search snippet)
- https://sites.duke.edu/cairemoderne/2024/02/24/ (CRL digitisation posts; search snippets) and https://sites.duke.edu/cairemoderne/?p=674 (410)
- https://catalog.hathitrust.org/api/volumes/brief/oclc/6023952.json (empty)
- https://library.law.yale.edu/countries/egypt (search snippet: gazette "not available online")
- https://manshurat.org/node/1028 , https://manshurat.org/node/13221 (2014 rulings ordering free online Gazette)
- https://www.mohamah.net/law/?p=158682 (news of the 2014 ruling)
- https://www.elwatannews.com/news/details/2432576 (Amiria e-portal trial, older)

Legislation sources
- https://elpai.idsc.gov.eg/ , https://elpai.idsc.gov.eg/Home/About , https://elpai.idsc.gov.eg/Bundles , https://elpai.idsc.gov.eg/GeneralSearch/LegalDatabases?tab=legislation
- https://manshurat.org/robots.txt , https://manshurat.org/en/node/21612 (about and terms), https://manshurat.org/node/21699 (team)
- https://ar.wikisource.org/w/api.php (category تصنيف:قوانين_مصر; search)
- https://huggingface.co/datasets/dataflare/egypt-legal-corpus , https://huggingface.co/datasets/Sukuna404/egyptian_laws_dataset , https://datasets-server.huggingface.co/rows
- https://www.wipo.int/wipolex/en/members/profile/EG , https://www.wipo.int/wipolex/en/legislation/details/22066
- https://natlex.ilo.org/dyn/natlex2/r/natlex/fe/details?p3_isn=118430
- https://eregistry.errada.gov.eg/ (expired certificate) , https://www.parliament.gov.eg/ (certificate chain / timeout)
- https://alamiria.laalaws.com/ (→ alamiria-ai.laalaws.com) , https://www.alamiria.gov.eg/ (→ alamiria.com, 404) , https://www.gafi.gov.eg/ (→ gafi.gov.eg)
- https://www.birzeit.edu/en/news/training-offered-palestinian-legal-and-judicial-system-database-al-muqtafi (Al-Muqtafi is Palestinian only)

Copyright
- https://ar.wikisource.org/wiki/قانون_82_لسنة_2002_-_مصر (art. 141 text)
- https://www.wipo.int/wipolex/en/legislation/details/22066 (consolidated to Law 178/2020)

Pilot laws (Manshurat nodes; PDFs linked from each)
- 107/2013: https://manshurat.org/node/6547 , /node/6547/relations , PDF https://manshurat.org/file/11883/download?token=mWBVJ9SY ; 14/2017: https://manshurat.org/node/20939 (PDF /file/29650/download?token=HpNXms1o); SCC ruling: https://manshurat.org/node/65830 , https://manshurat.org/node/22373 ; https://gate.ahram.org.eg/News/1336291.aspx ; Wikisource https://ar.wikisource.org/wiki/قانون_رقم_107_لسنة_2013_بشأن_التظاهر_(مصر)
- 174/2005: https://manshurat.org/node/36 , /node/36/relations , /node/4255 , /node/3618 , /node/3619 , /node/4222 (22/2014) ; https://www.elections.eg/images/pdfs/laws/preselect-22_2014_en.pdf ; Wikisource https://ar.wikisource.org/wiki/القانون_رقم_174_لسنة_2005_بتنظيم_الانتخابات_الرئاسية
- 73/1956: https://manshurat.org/node/1560 , /node/1560/relations , /node/4220 (45/2014) ; https://alberonsy.com/?p=3317 (45/2014 Gazette citation) ; https://www.elections.eg/images/pdfs/laws/PoliRights2014-45_En.pdf ; https://www.mohamah.net/law/?p=47411
- 25/1929 and 25/1920: https://manshurat.org/node/12369 , /node/12369/relations , https://manshurat.org/node/879 , /node/879/relations
- Penal Code: https://manshurat.org/node/23881 , /node/23881/relations , https://manshurat.org/node/14677 (HTML consolidation to 141/2021) ; https://www.wipo.int/wipolex/en/legislation/details/13573
- Labour 14/2025: https://manshurat.org/node/76603 , /node/76603/relations ; https://ar.wikisource.org/wiki/قانون_العمل_14_لسنة_2025_-_مصر
