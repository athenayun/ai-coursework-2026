import asyncio
import io
import ipaddress
import socket
from urllib.parse import urlsplit
from aiohttp.abc import AbstractResolver
import aiohttp
from bs4 import BeautifulSoup
from ddgs import DDGS
from pypdf import PdfReader


def split_message(text, limit=1900):
    # Count UTF-16 units conservatively, including emoji.
    chunk, units = [], 0
    for char in text:
        size = 2 if ord(char) > 0xffff else 1
        if units + size > limit:
            yield ''.join(chunk)
            chunk, units = [], 0
        chunk.append(char)
        units += size
    if chunk:
        yield ''.join(chunk)


def pdf_text(data, limit):
    reader = PdfReader(io.BytesIO(data))
    return '\n'.join(page.extract_text() or '' for page in reader.pages[:300])[:limit].strip()


def search(query, count):
    with DDGS(timeout=15) as engine:
        return list(engine.text(query, max_results=count))


class PublicResolver(AbstractResolver):
    async def resolve(self, host, port=0, family=socket.AF_UNSPEC):
        records = await asyncio.get_running_loop().getaddrinfo(host, port, type=socket.SOCK_STREAM, family=family)
        if any(not ipaddress.ip_address(r[4][0]).is_global for r in records):
            raise ValueError('Non-public address')
        return [dict(hostname=host, host=r[4][0], port=port, family=r[0], proto=r[2], flags=socket.AI_NUMERICHOST) for r in records]

    async def close(self):
        pass


async def webpage(url, limit):
    parsed = urlsplit(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Public HTTP(S) URL required')
    try:
        address = ipaddress.ip_address(parsed.hostname)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError('Non-public address')
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(resolver=PublicResolver()), timeout=aiohttp.ClientTimeout(total=20)) as session:
        async with session.get(url, allow_redirects=False) as response:
            if response.status != 200:
                raise ValueError('Page unavailable; redirects are not supported')
            raw = bytearray()
            async for chunk in response.content.iter_chunked(65536):
                raw.extend(chunk)
                if len(raw) > 2_000_000:
                    raise ValueError('Page too large')
    soup = BeautifulSoup(bytes(raw), 'html.parser')
    for tag in soup(['script', 'style', 'noscript', 'svg']):
        tag.decompose()
    return soup.get_text(' ', strip=True)[:limit]
