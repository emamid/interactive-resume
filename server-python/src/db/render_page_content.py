# Equivalent to server/src/db/renderPageContent.ts.
# markdown-it there is markdown-it-py here. MarkdownIt("commonmark") matches `new MarkdownIt()`.

from markdown_it import MarkdownIt

markdown = MarkdownIt("commonmark")


def render_page_content(record: dict) -> dict:
    # def starts the function. record: dict and -> dict are type notes: object in, object out.
    # if the object has its own pageContent key, replace it with rendered markdownContent.
    # `source == null` in JavaScript is true for both null and undefined, so None stays None.
    if "pageContent" in record:
        source = record.get("markdownContent")
        # `x if cond else y` is the JavaScript ternary cond ? x : y.
        record["pageContent"] = None if source is None else markdown.render(source)
    # record.Projects?.forEach(renderPageContent). `or []` skips a missing Projects list.
    # for walks that list. The indented call under it is the loop body.
    for project in record.get("Projects") or []:
        render_page_content(project)
    return record
