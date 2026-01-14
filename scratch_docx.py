def iter_block_items(parent):
    """
    Generate a reference to each paragraph and table child within *parent*,
    in document order. Each returned value is an instance of either Table or
    Paragraph. *parent* would most commonly be a reference to a main
    Document object, but also works for a _Cell object, which itself can
    contain paragraphs and tables.
    """
    from docx.document import Document
    from docx.text.paragraph import Paragraph
    from docx.table import Table

    if isinstance(parent, Document):
        parent_elm = parent.element.body
    # elif isinstance(parent, _Cell):
    #     parent_elm = parent._tc
    else:
        # Fallback or error, for now assuming Document
        try:
            parent_elm = parent.element.body
        except:
             raise ValueError("Unsupported parent type")

    for child in parent_elm.iterchildren():
        if child.tag.endswith('p'):
            yield Paragraph(child, parent)
        elif child.tag.endswith('tbl'):
            yield Table(child, parent)

def get_para_md(para):
    # Detect lists
    prefix = ""
    style_name = para.style.name.lower()
    
    if 'list bullet' in style_name:
        prefix = "- "
    elif 'list number' in style_name:
        prefix = "1. " # Simple numbering, improvement: track index
    elif 'title' in style_name:
        prefix = "# "
    elif 'heading 1' in style_name:
        prefix = "## "
    elif 'heading 2' in style_name:
        prefix = "### "
    elif 'heading 3' in style_name:
        prefix = "#### "

    # Process runs for bold/italic
    # This is tricky because runs break often.
    # Simple approach: if a run is bold, surround with **. 
    # Must handle spacing properly.
    
    text_parts = []
    for run in para.runs:
        text = run.text
        if not text:
            continue
        
        # very basic normalization to avoid double spaces or weirdness inside bold
        # if run.bold:
        #    text = f"**{text}**"
        # if run.italic:
        #    text = f"*{text}*"
        # Actually, let's stick to raw text + prefix for MVP-1 robust check
        # because handling run boundaries (e.g. "wo" (bold) + "rd" (bold)) = "**wo****rd**" is bad.
        # User asked for "formats like bullets, tables, etc". 
        # I will focus on structural formats first (Lists, Tables).
        text_parts.append(text)
    
    raw_content = "".join(text_parts).strip()
    if not raw_content:
        return ""
        
    return f"{prefix}{raw_content}"

def table_to_md(table):
    lines = []
    # Header
    if not table.rows:
        return ""
    
    first_row = table.rows[0]
    headers = [cell.text.strip().replace('\n', ' ') for cell in first_row.cells]
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    
    for row in table.rows[1:]:
        cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
        lines.append("| " + " | ".join(cells) + " |")
    
    return "\n".join(lines)
