#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Qiita RSSフィードから記事を取得するスクリプト
"""

import json
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
import ssl

QIITA_TAGS = [
    'python',
    'powerautomate',
    'powerapps',
    'excel',
    'dx',
    'IndividualDevelopment',
]

ARTICLES_PER_TAG = 3


def fetch_rss(tag):
    url = f'https://qiita.com/tags/{tag}/feed'
    articles = []
    
    try:
        context = ssl.create_default_context()
        with urlopen(url, timeout=10, context=context) as response:
            content = response.read()
            root = ET.fromstring(content)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            for entry in root.findall('atom:entry', ns)[:ARTICLES_PER_TAG]:
                title = entry.find('atom:title', ns)
                link = entry.find('atom:link', ns)
                author = entry.find('atom:author/atom:name', ns)
                
                if title is not None and link is not None:
                    articles.append({
                        'title': title.text,
                        'url': link.get('href'),
                        'author': author.text if author is not None else '',
                        'tag': tag
                    })
    except (URLError, ET.ParseError):
        pass
    
    return articles


def categorize_tag(tag):
    categories = {
        'python': 'Python',
        'powerautomate': 'Power Automate',
        'powerapps': 'Power Apps',
        'excel': 'Excel',
        'dx': 'DX・業務改善',
        'IndividualDevelopment': '個人開発',
    }
    return categories.get(tag, 'その他')


def main():
    all_articles = []
    for tag in QIITA_TAGS:
        articles = fetch_rss(tag)
        all_articles.extend(articles)
    
    categorized = {}
    seen_urls = set()
    
    for article in all_articles:
        if article['url'] in seen_urls:
            continue
        seen_urls.add(article['url'])
        
        category = categorize_tag(article['tag'])
        if category not in categorized:
            categorized[category] = []
        
        categorized[category].append({
            'title': article['title'],
            'url': article['url'],
            'author': article['author']
        })
    
    if not categorized:
        return
    
    # スクリプトと同じディレクトリに保存
    base_dir = Path(__file__).parent
    today = datetime.now().strftime('%Y-%m-%d')
    
    output = {
        'date': today,
        'updated': datetime.now().isoformat(),
        'categories': categorized
    }
    
    output_file = base_dir / 'today.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
