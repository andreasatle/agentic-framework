# Search Engine Optimization in 2026 for a Small Personal or Technical Website: A Developer's Tutorial

## What SEO is, and how to tell good evidence from noise

Search Engine Optimization (SEO) means making your pages easier for a fully automated system to find, understand and present, and it is not a way of buying rank[1].
Google says it doesn't accept payment to crawl a site more frequently or to rank it higher, and it doesn't guarantee that it will crawl, index, or serve your page, even if the page follows Google Search Essentials[1].

This tutorial uses three evidence tiers, and every section labels which tier a claim comes from.
Tier 1 is Google's own Search Central and Search Console documentation, which is authoritative about Google only[1].
Tier 2 is industry or vendor material, such as the dev.to article, which is secondary and labelled as such[2].
Tier 3 is hypothesis or advice with no source support, which this tutorial marks explicitly or avoids.

A small personal or technical site realistically needs crawlable pages, a correct robots.txt, canonical and redirect hygiene, Search Console checks, and descriptive titles and links.
Structured data is an optional extra that the dev.to article presents as a rich results lever rather than a requirement for AI citations[2].
Core Web Vitals are user experience metrics that Google's documentation describes as part of page experience, so they are worth understanding but are not a magic ranking switch[3].
AI crawler controls matter only if you want AI services to use your content, and the OpenAI crawler descriptions come from a vendor glossary rather than OpenAI's own documentation[4].

## How Google finds, stores and ranks a page: crawling, indexing, serving

Google Search works in three stages, and not every page passes through all of them[1].
The stages are crawling (downloading content), indexing (analysing it and storing information) and serving search results (returning relevant information for a query)[1].
Google does not guarantee any stage, even if a page follows Google Search Essentials[1].

Crawling starts with URL discovery, because there is no central registry of web pages[1].
Googlebot is the fetching program; Google discovers pages through links from known pages, and most pages in results are not manually submitted[1].
Crawlers download text, images and video, but robots.txt rules and login requirements can prevent access[1].
During crawling, Google renders the page using a recent Chrome version, running JavaScript so it can see content loaded by scripts[1].

Indexing analyses text, images and video and stores information in the Google index, a large database[1].
Serving is where ranking happens: Google's ranking systems select and order results relevant to the query, with results and positions also varying by search history, location and other variables[1, 5].
These primary Google sources describe stages, relevance and eligibility, but do not disclose an exact ranking formula or weights[1, 5].

A reusable mental model is three questions: can it be fetched, can it be understood, and is it worth showing for this query?

Consider a new post at /blog/fetch-api-errors, linked from the blog index page.
In crawling, Googlebot may discover the post through that link, fetch it and render its JavaScript[1].
In indexing, Google processes the post and may store it in the index[1].
Use Search Console's URL Inspection tool to check this URL's index status[5].
In serving, think of a search about fetch errors versus an unrelated topic: Google selects results relevant to each query, so indexing the post guarantees neither appearance nor position[1, 5].

## Technical basics: robots.txt, sitemaps, canonical URLs and redirects

Google's documentation describes robots.txt as a plain text file at the site root, so for www.example.com it lives at www.example.com/robots.txt[6].
It follows the Robots Exclusion Standard and holds rules that block or allow a crawler, for all crawlers or a named one, access to a path on the host where it is hosted[6].
Everything is implicitly allowed unless you specify otherwise, and lines that match no supported rule are ignored[6].

```text
User-agent: *
Disallow: /drafts/

Sitemap: https://www.example.com/sitemap.xml
```

This file applies to every crawler, blocks paths under /drafts/, and names the sitemap with a full URL[6].
If you use a host such as Wix or Blogger, you might not be able to edit robots.txt and may instead get a search settings page[6].
Robots.txt controls crawling, but it does not guarantee that a URL stays out of the index, because Google can index a blocked URL it learns about from links[5].
To keep a page out of the index, remove the robots.txt block and use a noindex directive[5].

A sitemap is a list of URLs you submit so Google can discover pages, and the in-depth guide names it as one discovery route[1].
The sources show two ways to point Google at one: a sitemap line in robots.txt, and submission through the Sitemaps report, which feeds the sitemap filter of the Page indexing report[6, 5].
The sources do not cover sitemap file formats or how Google weighs entries.

A canonical URL is the one URL Google treats as representative of a set of duplicate pages, and the Page indexing report marks the other copies as duplicate or alternate[5].
The report has two duplicate statuses: Duplicate without user-selected canonical, where Google chooses the canonical itself, and Duplicate, Google chose different canonical than user, where Google's choice differs from yours[5].
The report says not indexing duplicates is working as intended, and URL Inspection shows which URL Google considers canonical[5].
The sources do not explain how to declare a canonical in markup.
For redirects, the Page with redirect status means a redirecting URL is not indexed while its target may or may not be, and the report lists redirect errors for long chains, loops and bad URLs[5].
For a moved page, the report recommends a 3xx redirect, and the sources name a 301 for moved pages but cover no other codes[5].

- Put robots.txt at the site root and confirm it loads in a private browsing window[6].
- Do not rely on robots.txt to keep pages out of the index; use noindex on pages you want excluded[5].
- List your important URLs in a sitemap and reference it from robots.txt[6].
- Make every important page reachable through normal links from the homepage[5].
- When a page moves, return a 301 redirect rather than leaving a 404, and avoid redirect chains and loops[5].
- Check Google's chosen canonical for key pages with URL Inspection[5].

## Checking that your pages are indexed: Search Console and the site: search

Google’s documentation (primary evidence) says the Page indexing report shows which pages Google can find and index, and why others are not indexed[5].
Under 500 pages, you probably do not need it: first try `site:example.com`, topic terms (`site:example.com iguanas`), and an exact URL (`site:https://example.com/post`)[5].
“Crawled - currently not indexed” is common, not necessarily a bug: Google does not index everything[5].

The report groups URLs as Indexed or Not indexed; its “Why pages aren’t indexed” table lists reasons and a Source column identifying Google or Website[5].
Generally, only Website issues are yours to fix[5].

| Reason | Action |
|---|---|
| Blocked by robots.txt | Remove unintended blocks; blocking does not guarantee exclusion from indexing[5]. |
| Marked noindex | Remove the tag/header if indexing is wanted[5]. |
| Redirect error | Check chains and loops[5]. |
| Not found (404) | Fix linked/sitemap URLs; redirect moved pages[5]. |
| Soft 404: “not found” message without HTTP 404 | Return 404 for missing pages; otherwise add information[5]. |
| Server error (5xx) | Check hosting and firewall blocks[5]. |
| Duplicate; different canonical | Inspect Google’s canonical: the URL treated as the representative copy[5]. |

- If missing, check links or sitemap inclusion; separately, use URL Inspection’s Request indexing action to ask Google to try indexing the page[5].
- If not indexed, inspect an example with URL Inspection; leave intentional exclusions alone[5].
- After fixing every instance, open that issue’s details and click Validate fix to ask Google to check the fixes[5].
- Use Share on the issue details page to share that issue and its validation history only[5].

## Titles, headings, meta descriptions and snippets: what Google actually uses

A snippet is the description or summary part of a search result, the short text that previews the page under its title[7].
Google says it primarily uses the content on the page to generate snippets automatically, tailored to each query, so the same page can show different snippets for different searches[7].
Google uses the meta description element only when it might give users a more accurate description than content taken from the page, and it cannot manually change snippets for individual sites[7].

To prevent a snippet, add the nosnippet meta tag to the page[7].
To set a maximum snippet length, add the max-snippet meta tag with a number[7].
To hide part of a page from snippets, put the data-nosnippet attribute on the HTML element that wraps that part[7].
The source names these controls but does not describe their trade-offs[7].
The tutorial's own reasoning, not stated in the source, is that a blocked or capped snippet gives users less to judge before they click, and a short cap may cut off the text that best matches a query; treat this as an inference to test, not as Google's guidance.

A good meta description is a short, relevant summary of what the page is about, written to persuade a user that the page is what they want[7].
Give each page its own description, and use a site-level description on the home page and aggregation pages[7].
Include facts such as author or date where they apply, and avoid long strings of keywords[7].
The sources give no guidance on writing titles or headings, so this section cannot say what Google uses for them.

| Example | Description |
|---|---|
| Weak: keyword list | Blog, tech, posts, javascript, web, tips[7] |
| Helpful (illustration only; author and date invented by the tutorial) | Notes on fixing slow Largest Contentful Paint in a static site, with image sizing examples, by Ana Lee, March 2026 |

Google says a keyword list does not give users a clear idea of the page[7].
The helpful example, which the tutorial invented, summarises the page and adds author and date, which Google suggests for blog postings[7].
The meta description is not presented as a ranking lever in this documentation; it is described only as a possible source of snippet text[7].

## Structured data: what it is, which types matter, how to validate it

Structured data is machine-readable markup that states what a page is, using the schema.org vocabulary, the shared set of type and property names that search engines understand[8, 2].
It is usually written as JSON-LD (JavaScript Object Notation for Linked Data), a block of JSON in a script element that holds the declared type and property values for the page[2].
A rich result is an enhanced presentation of a result in Google Search, such as one showing a date or breadcrumb, which the markup can make eligible[2].
It works because it removes guesswork: Google can read a declared property, such as an article's author, instead of inferring it from surrounding text[2].
It does not make a page rank higher, and it does not guarantee that a rich result appears[2].

Tier two, a secondary report: the dev.to article says Google's structured data gallery lists 25 supported rich result features, and that FAQPage and HowTo are not among them[2].
This is the article's reading of Google's gallery, not a check of that page, and it warns that the actual appearance in search results might be different[2].
Article and breadcrumb markup plausibly fit a personal or technical site, since the article uses them for editorial and deep pages[2].
The sources do not show that a documentation site or portfolio will gain rich results from them.

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Structured data in 2026",
  "datePublished": "2026-07-22",
  "author": { "@type": "Person", "name": "Author Name", "url": "https://example.com/about/" }
}
```

The author url links the byline to a page describing the person[2].
Tier two, a secondary report of Google's structured data guidelines: the dev.to article says the markup must match what a human sees on the page, and that Google's guidelines treat mismatched markup as a violation[2].

Tier one, Google's documentation: Google recommends starting with the Rich Results Test, the official Google tool that shows which rich results can be generated for a page and previews how they can look in Google Search[8].
The Schema Markup Validator checks all schema.org markup without Google-specific warnings, so it is a generic check rather than a Google check[8].
Google removed Google-specific validation from the old Structured Data Testing Tool and moved the tool to the Schema Markup Validator[8].
The sources say little about Search Console structured data reports, so check their details in Google's Search Console help.

Tier two, a secondary quotation: the dev.to article quotes Google's generative AI optimization guide, updated 10 July 2026, as saying that structured data isn't required for generative AI search[2].
The same guidance still recommends structured data for rich results eligibility[2].
Shipping schema to earn AI citations is an industry habit, and the sources offer no evidence that such markup earns citations[2].

## Page speed and Core Web Vitals

Core Web Vitals are a set of metrics that measure real-world user experience for loading performance, interactivity and visual stability of a page[3].
Real-world means they reflect how actual visitors experience your pages, not a lab test on your own machine[3].

- Largest Contentful Paint (LCP) measures loading; good is LCP within the first 2.5 seconds of the page starting to load[3].
- Interaction to Next Paint (INP) measures responsiveness; good is an INP of less than 200 milliseconds[3].
- Cumulative Layout Shift (CLS) measures visual stability; good is a CLS of less than 0.1[3].

Poor values on a small site usually have predictable causes; this is illustrative reasoning from how browsers work, not a sourced claim.
A large hero image can delay LCP, a late-loading font or script can delay rendering and interaction, and images without declared dimensions can shift the layout when they arrive, raising CLS.

Google highly recommends good Core Web Vitals for success with Search and a great user experience generally[3].
Google says this, along with other page experience aspects, aligns with what its core ranking systems seek to reward[3].
The source does not call them a dominant ranking factor, so treat them as one part of page experience, not a switch that moves rankings alone[3].

To see your own data, check the Core Web Vitals report in Search Console, which shows how your pages perform[3].
The exact menu path to that report and its status labels are not covered by the sources, so check Search Console's help.
Google also points to web.dev tools that measure LCP, INP and CLS[3].

## Links and content quality: crawlable links, anchor text, helpful content, E-E-A-T and spam

Google uses links in two ways: to find new pages to crawl, and as a signal of how relevant a page is[9].
Google can generally only crawl a link that is an anchor element (<a>) with an href attribute, and most links in other formats are not parsed[9].
Elements that act as links only through script events are not reliably parsed, and the URL in the href must resolve to a real web address[9].

```html
<!-- Recommended: Google can parse and follow this -->
<a href="/blog/robots-txt-basics">How robots.txt controls crawling</a>

<!-- Not recommended: no href, so the link depends on a script event -->
<span onclick="location.href='/blog/robots-txt-basics'">robots.txt basics</span>
```

The second form works for a person clicking, but Google cannot reliably extract the URL from it, so the page may never be discovered through that link[9].
If JavaScript inserts anchor text, the URL Inspection Tool can confirm the text is present in the rendered HTML[9].

Anchor text, the visible text of a link, tells people and Google what the target page is about, so it should be descriptive, reasonably concise and relevant to both pages[9].
Generic and empty link text are listed as bad examples, and images used as links take their anchor text from the img alt attribute[9].
Google's spam policies are its rules against manipulative tactics, and keyword stuffing, which means cramming keywords into content or anchor text, is a violation of them[9].

For a small site, every page you care about should be linked from at least one other page, with links placed in context, such as "see the section on robots.txt" rather than "click here"[9].
Google says external links can help establish trustworthiness, for example when you cite sources[9].
Nofollow is a rel attribute value on a link that asks Google not to treat the link as an endorsement, so Google says to reserve it for sources you do not trust rather than applying it to every external link[9].

Trio Media, an agency, describes Google's August 2022 helpful content update as moving ranking focus from search-engine-first content to people-first content; this is an industry paraphrase, not the announcement itself[10].
On that paraphrase, the update aimed to rank content written by people, for people, and to reduce low-quality content that ranked well but did not benefit users[10].
The provided sources do not give Google's full spam policy text, so the spam examples here are limited to keyword stuffing and scaled automated content as described by Trio Media[10].

Trio Media says E-E-A-T stands for experience, expertise, authoritativeness and trust, and that these come from Google's Search Quality Rater Guidelines[10].
The Google pages provided for this section do not define E-E-A-T, and the sources say nothing about how it is scored or used.

Google's in-depth guide says the vast majority of pages in its results are found automatically by crawlers rather than manually submitted, so your pages must be reachable through links and understandable[1].
The checklist below is practical advice drawn from this section, not a Google requirement.

- Write from first-hand experience: state what you built, measured or broke, and what you would check next time.
- Answer the question in the first paragraph, then give the detail[10].
- Check every code sample and command before publishing.
- Show an author name and a date on each post.
- Link each post from at least one other page, using descriptive anchor text and real href links[9].
- Do not pad posts with repeated keywords, and do not publish generated text you have not checked[10].

## AI search: what changes for being found and cited, and which crawlers to allow

AI search is a search experience in which an AI system answers a question and cites or summarises web sources instead of listing ten blue links.
So being retrievable (a crawler can fetch the page) and quotable (the text is readable in the page) matters more here.
Answer Engine Optimization (AEO) and Generative Engine Optimization (GEO) are the names the industry uses for optimizing content for these answer-style experiences.
Google's own position on those labels comes only from a secondary quotation, covered below.
The evidence falls into three tiers, kept apart below: Google's documentation (tier 1), industry sources (tier 2) and unsupported hypotheses (tier 3).

Tier 1, Google's own documentation, reaches this section only through Google's in-depth guide, which says Google downloads pages with automated crawlers and renders them[1].
That guide also says Google does not guarantee that it will crawl, index or serve a page, even one that follows its Search Essentials[1].
The sources contain no direct Google page on generative AI search.

Tier 2 is a dev.to article that quotes Google's generative AI optimization guide, last updated 10 July 2026; this is a secondary quotation, not Google's page[2].
As quoted there, structured data isn't required for generative AI search and no special schema.org markup is needed[2].
The same quotation says Google Search ignores llms.txt files and content chunking is not required[2].
It also says that, from Google Search's perspective, Answer Engine Optimization (AEO) and Generative Engine Optimization (GEO) are still SEO, since optimizing for generative AI search is optimizing for the search experience[2].
A page must still be indexed and eligible to be shown in Google Search with a snippet to be used in these features[2].

OpenAI's crawlers are described in a Sorank glossary entry, a vendor source (tier 2) rather than OpenAI's own page, which points to OpenAI's official bot documentation as the authoritative list[4].
GPTBot gathers content that may train OpenAI's foundation models, and disallowing it indicates content should not be used in training[4].
OAI-SearchBot surfaces websites in ChatGPT search, and a site opted out of it will not be shown in ChatGPT search answers[4].
ChatGPT-User is triggered when a person asks ChatGPT or a custom GPT to act on a specific page, so robots.txt rules may not apply to it[4].
OAI-AdsBot validates pages that advertisers submit as ads on ChatGPT, and its data is said not to train OpenAI's models[4].

The useful split is between crawlers for training (GPTBot), crawlers for search (OAI-SearchBot) and fetches triggered by a user (ChatGPT-User), and each is controlled by its own user-agent group in robots.txt[4].
Sorank says OpenAI systems may take around 24 hours to adjust after a robots.txt change[4].

```text
# Allow ChatGPT search, block OpenAI model training
User-agent: OAI-SearchBot
Allow: /

User-agent: GPTBot
Disallow: /
```

This sketch follows the policy Sorank describes and should be checked against OpenAI's own bot documentation before use[4].
The provided sources contain no documentation for PerplexityBot, Google-Extended or AI Overviews internals.
For these, the only general principle is that crawlers, where they exist, are controlled through robots.txt user-agent rules.
Verify in each vendor's own documentation the exact user-agent token, its purpose, whether it is used for training or retrieval, and whether robots.txt controls it.

- Documented (tier 1): Google's account of crawling, rendering and the lack of any guarantee of indexing or serving[1].
- Reported secondhand from Google (tier 2): structured data, llms.txt, chunking and the SEO framing of generative AI search, including AEO and GEO[2].
- Vendor claims (tier 2): what each OpenAI bot is for and how robots.txt applies to it[4].
- Unknown: how AI Overviews select sources, how PerplexityBot and Google-Extended behave, and whether blocking a training crawler changes citation rates.

## Common SEO myths: what Google says versus what the industry claims

Each myth below gives the claim, what Google's documentation says, the source tier and what to do.
Tier 1 is Google's own Search Central documentation, Tier 2 is a secondary industry or vendor report, and Tier 3 is an unsupported hypothesis, of which this section has none.

- Claim: you can pay Google to crawl you faster or rank you higher. Google's documentation: Google does not accept payment to crawl a site more frequently or rank it higher. Source tier: Tier 1. What to do: ignore offers of paid crawling or ranking[1].
- Claim: following Search Essentials guarantees that Google indexes your page. Google's documentation: Google does not guarantee that it will crawl, index or serve a page, even if the page follows Search Essentials. Source tier: Tier 1. What to do: treat Search Essentials as necessary but not sufficient, and check the Page indexing report for missing pages[1].
- Claim: your meta description determines your snippet. Google's documentation: Google primarily creates snippets from page content and uses the meta description only when it describes the page more accurately. Source tier: Tier 1. What to do: write an accurate description for each important page, but expect most snippets to come from page content[7].
- Claim: structured data is needed to be cited by AI. Google's documentation: a dev.to report quotes Google's generative AI guide as saying structured data isn't required for generative AI search. Source tier: Tier 2 (dev.to report, not checked against the guide itself). What to do: keep structured data for rich results, and do not expect it to earn AI citations[2].
- Claim: llms.txt or special AI markup helps your site in Google. Google's documentation: a dev.to report quotes Google as saying Google Search ignores llms.txt files. Source tier: Tier 2 (dev.to report, not checked against the guide itself). What to do: skip llms.txt for Google, and decide only for other services you target[2].
- Claim: content must be chunked into small pieces for AI. Google's documentation: a dev.to report quotes Google as saying content chunking is not required. Source tier: Tier 2 (dev.to report, not checked against the guide itself). What to do: write at the length the subject needs[2].
- Claim: FAQPage and HowTo schema still produce rich results. Google's documentation: the sources contain no Google statement on FAQPage or HowTo. Source tier: Tier 2 (dev.to report of Google's gallery, which lists 25 supported features and omits both types). What to do: do not expect rich results from these types, and verify against the gallery before removing anything[2].
- Claim: Core Web Vitals are a switch that raises your ranking. Google's documentation: Google highly recommends good Core Web Vitals, and page experience aligns with what its core ranking systems seek to reward, but the sources show no promised ranking boost. Source tier: Tier 1. What to do: fix poor values as part of good user experience, not as a shortcut[3].
- Claim: keyword stuffing and writing for search engines work. Google's documentation: Google's link best practices page names keyword stuffing as a spam policy violation. Source tier: Tier 1 for the spam point; the people-first advice is a Tier 2 Trio Media paraphrase of Google's helpful content update. What to do: write for the reader first, and do not add keywords to links or text to game rankings[9, 10].

## Side by side: comparing the main levers and the main search surfaces

Each row pairs a limitation with the lever's purpose; effort estimates are editorial judgments, not documented measurements.

| Lever | Limitation → purpose | Effort estimate | Google support | Stage |
|---|---|---|---|---|
| robots.txt | Default access → path restrictions | Low | Primary: access rules | Crawling[6] |
| Sitemap | Link-only discovery → URL list | Low–medium | Primary: discovery | Crawling[1] |
| Canonical/redirects | Duplicate URLs → one chosen URL, with redirects for moved pages | Medium | Primary: Page indexing report names duplicate, canonical and redirect statuses; sources go no deeper | Indexing[5] |
| Title/meta description | Scattered content → concise summary | Low | Primary: descriptions; titles uncovered | Presentation[7] |
| Structured data | Ordinary results → rich-result possibilities | Medium | Primary: testing | Presentation[8] |
| Core Web Vitals | Fetched page → usable experience | Medium–high | Primary: recommended; ranking alignment | Serving[3] |
| Internal links | Isolated pages → discovery and context | Low | Primary: discovery; relevance | Crawling; serving[9] |
| Content quality | Generic answers → distinctive experience | High | Secondary Google quotation | Serving[2] |

| Surface | Discovery | Crawler/control | Evidence |
|---|---|---|---|
| Classic Google | Links; sitemaps | Googlebot; robots.txt | Primary Google documentation[1, 6] |
| Google AI features | Search-index retrieval | Not covered by sources | Secondary Google quotation[2] |
| ChatGPT search | Search crawling | OAI-SearchBot; robots.txt | Sorank vendor glossary[4] |
| Perplexity | Not covered by sources | Not covered by sources | Not covered by sources |

## Summary and self-check questions

Six principles carry the tutorial: Google works in three stages, and a page can drop out at any of them[1].
Robots.txt controls crawling, not indexing[6].
Google builds snippets mainly from page content[7].
Core Web Vitals are recommended, not a guaranteed ranking switch[3].
Structured data is a rich results lever, not an AI citation lever[2].
Crawler rules are set per user agent[4].

- Name the three stages of Google Search and where a page can drop out (see the section on how Google finds, stores and ranks a page).
- Explain what robots.txt does and does not control (see the section on technical basics).
- State what Google uses to build a snippet, and when it uses the meta description (see the section on titles, headings and snippets).
- Say which validator to use for Google rich results and which for generic schema.org checks (see the section on structured data).
- Give the good thresholds for Largest Contentful Paint, Interaction to Next Paint and Cumulative Layout Shift (see the section on page speed).
- Explain why a link that works only through a JavaScript click handler is a problem (see the section on links and content quality).
- Write the robots.txt rules that allow search crawlers but block training crawlers (see the section on AI search).

## References

1. Google for Developers (n.d.). [*In-Depth Guide to How Google Search Works | Google Search Central | Documentation*](https://developers.google.com/search/docs/fundamentals/how-search-works). developers.google.com (official).
2. Shukla, M. (2026). [*Structured data in 2026: 25 rich result types, and why schema earns no AI citations*](https://dev.to/mr_manushukla/structured-data-in-2026-25-rich-result-types-and-why-schema-earns-no-ai-citations-1pni). dev.to (blog).
3. Google for Developers (n.d.). [*Understanding Core Web Vitals and Google search results | Google Search Central | Documentation*](https://developers.google.com/search/docs/appearance/core-web-vitals). developers.google.com (official).
4. sorank.com (2026). [*OpenAI Crawlers: GPTBot, OAI-SearchBot and ChatGPT-User Explained in 2027*](https://www.sorank.com/glossary-geo-seo/openai-crawlers). sorank.com (commercial).
5. support.google.com (n.d.). [*Page indexing report*](https://support.google.com/webmasters/answer/7440203?hl=en). support.google.com (official).
6. Google for Developers (n.d.). [*Create and Submit a robots.txt File | Google Crawling Infrastructure | Crawling infrastructure*](https://developers.google.com/search/docs/crawling-indexing/robots/create-robots-txt). developers.google.com (official).
7. Google for Developers (n.d.). [*How to Write Meta Descriptions | Google Search Central | Documentation*](https://developers.google.com/search/docs/appearance/snippet). developers.google.com (official).
8. Google for Developers (n.d.). [*Schema Markup Testing Tool | Google Search Central*](https://developers.google.com/search/docs/appearance/structured-data). developers.google.com (official).
9. Google for Developers (n.d.). [*SEO Link Best Practices for Google | Google Search Central | Documentation*](https://developers.google.com/search/docs/crawling-indexing/links-crawlable?amp%3Bhl=zh-tw). developers.google.com (official).
10. Mossman, C. (2024). [*Writing People First Content*](https://trio-media.co.uk/writing-people-first-content). trio-media.co.uk (commercial).
