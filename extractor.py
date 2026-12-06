import json
import time
from urllib.parse import urljoin, urlsplit
import requests
from bs4 import BeautifulSoup


def parse(html, url):
    soup = BeautifulSoup(html, 'html.parser')
    base = soup.find('base', href=True)
    root = urljoin(url, base['href']) if base else url
    meta = [{'name': t.get('name') or t.get('property') or t.get('http-equiv') or 'charset', 'content': t.get('content', t.get('charset', ''))} for t in soup.find_all('meta')]
    def lookup(name):
        return next((m['content'] for m in meta if m['name'].lower() == name), '')
    canonical = soup.find('link', rel='canonical', href=True)
    structured = []
    for tag in soup.find_all('script', type='application/ld+json'):
        try:
            structured.append(json.loads(tag.get_text()))
        except ValueError:
            structured.append({'parse_error': True, 'raw': tag.get_text()})
    title = soup.title.get_text(strip=True) if soup.title else ''
    description = lookup('description')
    headings = [{'level': t.name, 'text': t.get_text(' ', strip=True)} for t in soup.find_all(['h1','h2','h3','h4','h5','h6'])]
    links = [{'text': t.get_text(' ', strip=True), 'url': urljoin(root,t['href'])} for t in soup.find_all('a', href=True) if urlsplit(urljoin(root,t['href'])).scheme in ('http','https')]
    images = [{'url': urljoin(root,t.get('src','')) if t.get('src') else '', 'alt': t.get('alt','')} for t in soup.find_all('img')]
    checks = [{'check': k, 'result': 'Present' if v else 'Review'} for k,v in [('Title',title),('Description',description),('Canonical',canonical),('H1',any(h['level']=='h1' for h in headings)),('Viewport',lookup('viewport')),('Open Graph title',lookup('og:title'))]]
    return dict(url=url,title=title,description=description,canonical=urljoin(root,canonical['href']) if canonical else '',language=soup.html.get('lang','') if soup.html else '',robots=lookup('robots'),meta=meta,open_graph=[m for m in meta if m['name'].lower().startswith('og:')],twitter=[m for m in meta if m['name'].lower().startswith('twitter:')],structured=structured,headings=headings,links=links,images=images,checks=checks)


def extract(url):
    if '://' not in url: url='https://'+url
    p=urlsplit(url)
    if p.scheme not in ('http','https') or not p.hostname or p.username or p.password:
        raise ValueError('Enter a valid HTTP(S) URL without credentials.')
    start=time.monotonic()
    with requests.Session() as session:
        session.max_redirects=5
        with session.get(url, timeout=(5,15), stream=True, headers={'User-Agent':'MetadataExtractor/1.0'}, allow_redirects=True) as r:
            r.raise_for_status()
            if 'html' not in r.headers.get('Content-Type','').lower(): raise ValueError('Response is not HTML.')
            data=bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data)>5_000_000 or time.monotonic()-start>30: raise ValueError('Response exceeds size or time limit.')
            result=parse(bytes(data),r.url)
            result.update(status=r.status_code,seconds=round(time.monotonic()-start,2),bytes=len(data))
            return result
