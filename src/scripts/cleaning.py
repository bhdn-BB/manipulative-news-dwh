import re


def replace_sensitive_info(text: str) -> str:
    email = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    url = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    phone = r'(\+\d{1,3}[-.\\s]?)?\(?\d{3}\)?[-.\\s]?\d{3}[-.\\s]?\d{4}'
    text = re.sub(email, '<email>', text)
    text = re.sub(url, '<url>', text)
    text = re.sub(phone, '<phone>', text)
    return text


def basic_cleaning(text: str) -> str:
    text = text.replace('`', "'")
    text = text.replace('ʼ', "'")
    text = text.replace('…', '...')
    symbols = {
        '\u201c': '"', '\u201d': '"',
        '\u2018': '"', '\u2019': '"',
        '\u00ab': '"', '\u00bb': '"',
        '\u2013': '-', '\u2014': '-', '\u2015': '-',
    }
    for symbol, value in symbols.items():
        text = text.replace(symbol, value)
    return text


def remove_html_tags(text: str) -> str:
    text = re.sub(r'<[^>]+>', '', text)
    entities = {
        '&amp;': '&', '&lt;': '<', '&gt;': '>',
        '&quot;': '"', '&#39;': "'", '&nbsp;': ' ',
        '&mdash;': '-', '&ndash;': '-', '&hellip;': '...',
        '&laquo;': '"', '&raquo;': '"',
    }
    for entity, char in entities.items():
        text = text.replace(entity, char)
    text = re.sub(r'&#x([0-9a-fA-F]+);', lambda m: chr(int(m.group(1), 16)), text)
    text = re.sub(r'&#([0-9]+);', lambda m: chr(int(m.group(1))), text)
    return text


def remove_markdown(text: str) -> str:
    text = re.sub(r'^\s*#{1,6}\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\*{1,3}(.+?)\*{1,3}', r'\1', text)
    text = re.sub(r'_{1,3}(.+?)_{1,3}', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'!\[([^\]]*)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'^\s*>\s?', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*[-*_]{3,}\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'~~(.+?)~~', r'\1', text)
    return text


def normalize_whitespace(text: str) -> str:
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def full_clean(text: str, remove_html: bool = True, remove_md: bool = False, replace_sensitive: bool = False) -> str:
    if not isinstance(text, str):
        return ''
    if remove_html:
        text = remove_html_tags(text)
    if remove_md:
        text = remove_markdown(text)
    text = basic_cleaning(text)
    if replace_sensitive:
        text = replace_sensitive_info(text)
    text = normalize_whitespace(text)
    return text
