def fetch(pages, calls, token):
    calls.append(token)
    return pages[token].pop(0)
