def extract_text(response):
    content = response.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for p in content:
            if isinstance(p, str):
                parts.append(p)
            elif isinstance(p, dict) and p.get("type") == "text":
                parts.append(p.get("text", ""))
        return "".join(parts)
    return str(content)


def source_label(index, doc):
    return (
        f"S{index}: {doc.metadata.get('source', 'Unknown')} - "
        f"{doc.metadata.get('chapter', '')} - "
        f"Heading {doc.metadata.get('heading_code', '')}"
    )


def create_evidence_block(documents):
    blocks = []
    for i, doc in enumerate(documents, 1):
        blocks.append(f"[{source_label(i, doc)}]\n{doc.page_content}")
    return "\n\n".join(blocks)


def create_source_list(documents):
    return [source_label(i, doc) for i, doc in enumerate(documents, 1)]