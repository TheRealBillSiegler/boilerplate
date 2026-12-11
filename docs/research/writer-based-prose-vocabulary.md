# Naming the docs smell where the author's decision framework leaks onto the page

2026-12-07. Scope: which established term from writing research, technical-writing style guides and editing practice names the smell in which a guide or reference page shows the reader how the author sorted the options, and which term a docs style rule should use, from primary sources only (the paper, the style guide's own page, or the repository file at the pinned commit listed under Sources). The worked case is `docs/customization.md` as of this date.

## Recommendation

1. Name the smell **writer-based prose**, Linda Flower's term ([Flower 1979][flower-eric]), and name the remedy with Diátaxis's **explanation** mode ([Diátaxis: explanation][dx-explanation]). Flower defines writer-based prose as writing that "tends to reflect its process" where reader-based prose "reflects the purpose of the writer's thought", and her reader-based structure is "issue-centered" rather than "a replay of the writer's discovery process" ([reprint p. 73][flower-reprint]). That pair is the closest primary-source match to "the page shows how the author thought about it" that I found, it is 47 years old and taught as standard composition vocabulary, and it comes with its own opposite to write toward. Diátaxis supplies the destination: explanation is where "design decisions, historical reasons, technical constraints" go, and a how-to guide's typical "temptations are to explain or to provide reference for completeness" ([how-to guides][dx-howto]).
2. Rule wording: *Write reader-based prose: a guide or reference page answers the reader's question with the options and what each does, and the author's decision framework (the principle behind an ordering, a sorting axis the author coined, the reason a choice was made) goes on an explanation page that the guide links to.*
3. Do not use "production residue" as the rule's name. Its definition matches two of the four examples almost word for word, but it is coined in one repository's style file ([riekelt style.md L67][riekelt-residue]) and a web search for the exact phrase returned no other use in writing guidance. It works as an example list under the rule, not as the rule's term.
4. Do not use "curse of knowledge" or "metadiscourse" as the name (section 2 gives the reasons). Neither Google's nor Microsoft's style guide names this smell; both cover it only through general brevity and reader-focus advice ([Google tone][google-tone], [Microsoft top 10 tips][ms-top10]).

Mapping the four examples from `docs/customization.md`:

| Example | Term that covers it | Basis |
|---|---|---|
| "ordered by power. Reach for the least powerful mechanism that works" | Writer-based prose (structure reflects the writer's process, not the reader's purpose); Diátaxis explanation content inside a guide | Flower p. 73; [Diátaxis how-to][dx-howto]. The phrase is the W3C TAG's "Rule of Least Power", which "suggests choosing the least powerful language suitable for a given purpose" ([TAG finding, 2006][tag-least-power]); the finding is about languages, so the page reapplies a web-architecture principle to customization mechanisms (my reading) |
| The "Grain" column (a value, structure, behavior) and its echo in "Layers (structure)" and "Your own script (behavior)" | Partly Flower's "code words": language "saturated with sense" that evokes for the writer "a complex but unexpressed context" (p. 86) | My reading: "Grain" is a private term in Flower's sense. The other half of the defect, an author-invented sorting axis that duplicates column 1 and then leaks into headings, has no established name in any source I read |
| "Boilerplate deliberately does not manage these scripts" | Production residue (its example list includes "this guide deliberately avoids X"); Diátaxis explanation ("design decisions") | [riekelt L67][riekelt-residue]; [Diátaxis explanation][dx-explanation]. My reading: also writer-based, since the sentence answers an objection the author raised, not one the reader brought |
| "Every template — current and future —" | No verified term names unsolicited reassurance | My reading: writer-based in Flower's egocentric sense, the author answering a worry about future templates that the reader at this step does not have. Microsoft's "Prune every excess word" covers deleting it without naming it |

## 1. Candidate terms

| Term | Originating source | Definition (quoted or closely paraphrased) | Fit | Why |
|---|---|---|---|---|
| Writer-based prose (vs reader-based prose) | Flower, *College English* 41(1), 1979, pp. 19-37 ([ERIC EJ209266][flower-eric]); read in the reprint in Newkirk (ed.), *To Compose*, 1985 ([ERIC ED267415][flower-reprint]) | "In function, Writer-Based prose is a verbal expression written by a writer to himself and for himself... In its structure, Writer-Based prose reflects the associative, narrative path of the writer's own confrontation with her subject. In its language, it reveals her use of privately loaded terms" (p. 73) | Good | Covers the class: process and private framing on the page in place of the reader's purpose. Her worked features are narrative of discovery, an "I did/I thought/I felt" focus, a survey structure copying the data, and code words (pp. 80-86). Her central case is chronological narrative, which this page does not have; principle recitation and invented axes fit her definition by extension (my reading) |
| Reader-based prose | Flower 1979 | Reader-based prose "creates a shared language and shared context" and "offers the reader an issue-centered rhetorical structure rather than a replay of the writer's discovery process" (p. 73) | Good, as the rule's target | Gives the rule a positive instruction |
| Code words | Flower 1979 | The writer "may depend on code words to carry his or her meaning", language "saturated with sense" (p. 86); students circled expressions that "represented a large body of facts, experiences, or ideas for them" (p. 90) | Partial | Covers "Grain" as a private label; does not cover a coined axis that duplicates another column |
| Explanation (as content out of place in a how-to or reference page) | Diátaxis ([explanation][dx-explanation], [how-to guides][dx-howto], [reference][dx-reference]) | Explanation is "a discursive treatment of a subject, that permits reflection" and covers "why things are so - design decisions, historical reasons, technical constraints"; how-to guides carry "no digression, explanation, teaching"; reference must "describe and only describe", and "explain, instruct, discuss, opine... run counter to the needs of technical reference" | Good for examples 1 and 3, as a destination | Names what the leaked content is and where it belongs; Diátaxis has no noun for the leak itself, only the mode boundary. The repo's docs tenet 5 already encodes this boundary |
| Production residue | `riekelt/technical-writer`, `style.md` ([L67][riekelt-residue]) | Examples: "as requested", "per the instructions", "unlike the previous version", "this guide deliberately avoids X", "this section was added because"; repair: "A constraint shapes the design and stays invisible; exclusions are stated only when the audience needs them" | Good for example 3, poor as a name | Precise, but coined in one repository's banned-constructions table aimed at generated text, next to "Assistant residue" (L66); no other use found |
| Throat clearing | Same file ([L53][riekelt-throat]); also general editing usage | "There are several ways to", "In order to", "This document will explore"; repair: "Start with the thing the sentence is about" | Partial for example 4 | Covers empty openers; "current and future" is a claim, not an empty opener (my reading) |
| Curse of knowledge | Camerer, Loewenstein & Weber, *Journal of Political Economy* 97(5), 1989, pp. 1232-1254 ([RePEc record][camerer]) | "Better-informed agents are unable to ignore private information even when it is in their interest to do so" | Poor as a name | It names a cause in an economics setting, and its writing consequence is omission: the writer cannot imagine not knowing, so context goes missing. This smell is the opposite symptom, over-inclusion of the writer's framework (my reading) |
| Metadiscourse | Hyland & Tse, *Applied Linguistics* 25(2), 2004 ([abstract][hyland]) | "self-reflective linguistic material referring to the evolving text and to the writer and imagined reader of that text" | Poor | Metadiscourse is text about the text and stance markers; three of the four examples are propositional claims about the product's design. "deliberately" is a stance marker in a loose sense (my reading), but the smell is the content, not the marker |
| Rule of least power | W3C TAG finding, Berners-Lee and Mendelsohn, 23 February 2006 ([TAG][tag-least-power]) | "suggests choosing the least powerful language suitable for a given purpose"; adapted from Berners-Lee's 1998 *Axioms of Web Architecture* | Not a smell term | Confirms the origin of the phrase example 1 recites |
| Reader focus and brevity (no named term) | Google developer documentation style guide ([tone][google-tone]); Microsoft Writing Style Guide ([top 10 tips][ms-top10]) | Google: the document's purpose is "to provide information to someone who's looking for it and may be in a hurry". Microsoft: "Get to the point fast... Make customer choices and next steps obvious"; "Give customers just enough information to make decisions confidently. Prune every excess word" | Partial | Supports the rule's direction; neither guide names the smell |

## 2. Why writer-based prose over the alternatives

- Flower's term names the symptom on the page, not the writer's mental state. Curse of knowledge names a cognitive cause, and in Camerer et al. the cause produces failure to model a less-informed party; the writing advice built on it is about missing context, which is not this page's problem (my reading).
- Flower describes the smell's mechanism in terms that match the page: writer-based prose is "an unretouched and underprocessed version" of the writer's thought (p. 72), and its "typical structure and style are simply paths left by the movement of the writer's mind" (p. 82). The "ordered by power" framing and the "Grain" axis are the paths the author used to sort the three mechanisms (my reading).
- Flower treats writer-based prose as a normal drafting stage, not an error: it is "natural and adequate for a writer writing to himself or herself" (p. 72) and revision is "the act of transforming a narrative network of information into a more fully hierarchical set of propositions" (p. 84). A rule built on her term reads as "transform before publishing", which fits the reviewing use a style rule gets.
- The term is distinct from the repo's existing tenet 11 ban on "meta-commentary about the docs themselves": that ban targets sentences about the writing; this smell is sentences about the author's design reasoning (my reading).

## 3. Access and verification

- Flower: the *College English* original (JSTOR) is paywalled. I read the full text of the authorized reprint in *To Compose* through ERIC's PDF text layer; page numbers above are the reprint's printed pages, not the journal's 19-37. OCR noise in the layer was corrected only where the wording was unambiguous.
- Camerer et al.: the publisher page returned 403; the quote is from the abstract on the RePEc record, and the bibliographic data from Crossref.
- Hyland & Tse: the quote is from the publisher's abstract; the full paper was not read, so Hyland's sub-categories (hedges, boosters, attitude markers) are not cited here.
- Pinker, *The Sense of Style* (2014), and his essay "Why Academics Stink at Writing" (*The Chronicle of Higher Education*, 26 September 2014): not reached. The Chronicle returned 403 and the book is not freely available. Secondary summaries list "professional narcissism" and "metadiscourse" among his symptoms; I did not cite either because I could not read his definitions.
- Williams, *Style: Lessons in Clarity and Grace*: not reached; its definition of metadiscourse is not cited.

## Unverified or open

- Pinker's "professional narcissism" (writing about one's own field and methods in place of the subject) may fit this smell better than metadiscourse; it needs the primary text before a rule cites it.
- Thomas and Turner's *Clear and Simple as the Truth* (classic style, which Pinker adopts) and Bereiter and Scardamalia's knowledge-telling vs knowledge-transforming (*The Psychology of Written Composition*, 1987) are plausible further candidates; neither was read.
- No source read names an author-invented sorting axis that duplicates an existing column; the "Grain" example stays unnamed beyond Flower's code words.

## Sources

Every source was read on 2026-12-07; the repository file is pinned to a commit.

[flower-eric]: https://eric.ed.gov/?id=EJ209266
[flower-reprint]: https://files.eric.ed.gov/fulltext/ED267415.pdf
[riekelt-residue]: https://github.com/riekelt/technical-writer/blob/13c0c3718056e58ed1d4c109270d54850c4cc498/plugins/technical-writer/skills/technical-writing/references/style.md#L66-L67
[riekelt-throat]: https://github.com/riekelt/technical-writer/blob/13c0c3718056e58ed1d4c109270d54850c4cc498/plugins/technical-writer/skills/technical-writing/references/style.md#L53
[camerer]: https://ideas.repec.org/a/ucp/jpolec/v97y1989i5p1232-54.html
[hyland]: https://doi.org/10.1093/applin/25.2.156
[tag-least-power]: https://www.w3.org/2001/tag/doc/leastPower.html
[dx-explanation]: https://diataxis.fr/explanation/
[dx-howto]: https://diataxis.fr/how-to-guides/
[dx-reference]: https://diataxis.fr/reference/
[google-tone]: https://developers.google.com/style/tone
[ms-top10]: https://learn.microsoft.com/en-us/style-guide/top-10-tips-style-voice
