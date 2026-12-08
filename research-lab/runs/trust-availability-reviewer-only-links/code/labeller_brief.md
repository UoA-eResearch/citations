# G7 labeller brief: reviewer-only links census

You are one of two blind labellers. Your packet is a Markdown file of items. Each item shows what a headless web
browser saw on 2026-12-08 when it followed a data link printed in a published research article: the URL visited
(keys and tokens replaced by `<key>`), the HTTP status, the final URL, the page title, the first 2,500 characters of
visible text and any visible download links. Some items record only an error.

For each item choose the ONE option that best describes what a reader following that link would get today. The
options are listed under each item with letters (a) to (f); their order changes from item to item, so read them each
time. The meanings are:

- **A public record with at least one downloadable data file** that anyone can get.
- **Files can be seen or downloaded through this link, but the record is private or not publicly listed** (for
  example a page that says it is a private or review link, a view-only link, or "this project is private", while
  still listing files).
- **Not found:** the page or record does not exist, was deleted or withdrawn, or the identifier does not resolve
  (404 page, "not found", "DOI not found", a tombstone).
- **The record exists but offers no downloadable file** (metadata only, files embargoed or restricted, or an empty
  project).
- **Only a login page or an access-denied message** is shown.
- **Cannot tell from this evidence** (for example the page did not load, or the text is a cookie banner only).

Rules:
- Judge only from the evidence shown. Do not open any URL, search the web, or read any other file in the repository.
  Read only the packet file you were given and write only your answer file.
- A page that is only a JavaScript shell or a bot challenge with no content is "cannot tell".
- Repeated items (ids ending in `r`) are deliberate; label them independently.
- Answer as plain text, one line per item, `item_id<TAB>letter`, for every item in the packet, nothing else (no
  header, no commentary). Write it to the answer file named in your instructions.
- Use only your private scratch directory for any temporary file; never write to /tmp or elsewhere.
