#!/usr/bin/env python3
"""Report AI assistant traffic from raw Apache access logs.

Bluehost keeps these at cPanel -> Metrics -> Raw Access Logs. Download the
.gz, point this at it. Handles .gz and plain text, one or many files.

    python3 ai-traffic.py awrgroupinc.com-ssl_log.gz
    python3 ai-traffic.py logs/*.gz --days 30

Reports two different things, which are easy to confuse:

  REFERRALS  a real person arrived from an AI assistant. This is the number
             that matters -- it means an assistant recommended the site and
             someone clicked.
  CRAWLERS   an AI company's bot fetched pages to train on or to index for
             retrieval. No human involved, but it is the prerequisite: if the
             crawlers never visit, the assistants can never cite you.
"""
import sys, re, gzip, argparse, collections
from datetime import datetime, timedelta

# A visit is attributed to an assistant by either the utm_source it appends
# to outbound links, or the Referer header it sends.
REFERRERS = {
    'chatgpt.com': 'ChatGPT',       'openai.com': 'ChatGPT',
    'perplexity.ai': 'Perplexity',  'claude.ai': 'Claude',
    'copilot.microsoft.com': 'Copilot', 'bing.com/chat': 'Copilot',
    'gemini.google.com': 'Gemini',  'you.com': 'You.com',
    'phind.com': 'Phind',           'poe.com': 'Poe',
}
UTM = {
    'chatgpt.com': 'ChatGPT', 'openai': 'ChatGPT', 'perplexity': 'Perplexity',
    'claude': 'Claude', 'copilot': 'Copilot', 'gemini': 'Gemini',
}
CRAWLERS = {
    'GPTBot': 'OpenAI (training)',
    'OAI-SearchBot': 'OpenAI (search index)',
    'ChatGPT-User': 'ChatGPT (live fetch for a user)',
    'ClaudeBot': 'Anthropic (training)',
    'Claude-Web': 'Anthropic (live fetch)',
    'anthropic-ai': 'Anthropic',
    'PerplexityBot': 'Perplexity (index)',
    'Perplexity-User': 'Perplexity (live fetch)',
    'Google-Extended': 'Google (Gemini training)',
    'Applebot-Extended': 'Apple Intelligence',
    'Bytespider': 'ByteDance',
    'CCBot': 'Common Crawl (feeds many models)',
    'meta-externalagent': 'Meta AI',
    'Amazonbot': 'Amazon',
    'cohere-ai': 'Cohere',
}

LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S*) [^"]*" (?P<status>\d{3}) (?P<size>\S+) '
    r'"(?P<ref>[^"]*)" "(?P<ua>[^"]*)"')


def openf(p):
    return gzip.open(p, 'rt', errors='replace') if p.endswith('.gz') \
        else open(p, 'r', errors='replace')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('logs', nargs='+')
    ap.add_argument('--days', type=int, default=0, help='only the last N days')
    a = ap.parse_args()

    cutoff = datetime.now() - timedelta(days=a.days) if a.days else None

    referrals = collections.Counter()
    ref_paths = collections.defaultdict(collections.Counter)
    ref_days  = collections.Counter()
    crawlers  = collections.Counter()
    crawl_days = collections.defaultdict(set)
    lines = matched = 0

    for path in a.logs:
        try:
            fh = openf(path)
        except OSError as e:
            print('skip %s (%s)' % (path, e), file=sys.stderr); continue
        with fh:
            for line in fh:
                lines += 1
                m = LINE.search(line)
                if not m:
                    continue
                matched += 1
                try:
                    when = datetime.strptime(m.group('ts').split()[0], '%d/%b/%Y:%H:%M:%S')
                except ValueError:
                    when = None
                if cutoff and when and when < cutoff:
                    continue
                day = when.strftime('%Y-%m-%d') if when else '?'
                ua, ref, p = m.group('ua'), m.group('ref'), m.group('path')

                bot = next((label for sig, label in CRAWLERS.items() if sig.lower() in ua.lower()), None)
                if bot:
                    crawlers[bot] += 1
                    crawl_days[bot].add(day)
                    continue

                who = next((n for d, n in REFERRERS.items() if d in ref.lower()), None)
                if not who:
                    q = p.lower()
                    who = next((n for v, n in UTM.items() if 'utm_source=' + v in q), None)
                if who:
                    referrals[who] += 1
                    ref_paths[who][p.split('?')[0]] += 1
                    ref_days[day] += 1

    print('parsed %s lines (%s matched the log format)\n' % (f'{lines:,}', f'{matched:,}'))

    print('=' * 58)
    print('REFERRALS  — people who arrived from an AI assistant')
    print('=' * 58)
    if referrals:
        for who, n in referrals.most_common():
            print('  %-14s %5d visit%s' % (who, n, '' if n == 1 else 's'))
            for pth, c in ref_paths[who].most_common(5):
                print('                   %4d  %s' % (c, pth))
        if ref_days:
            print('\n  busiest days:')
            for d, c in sorted(ref_days.items())[-10:]:
                print('    %s  %s' % (d, '#' * min(c, 50) or '.'), c)
    else:
        print('  none yet.')
        print('  Expected early on: assistants have to crawl and index a site')
        print('  before they can recommend it. Check the crawler list below —')
        print('  that is the leading indicator.')

    print('\n' + '=' * 58)
    print('CRAWLERS  — AI bots fetching the site')
    print('=' * 58)
    if crawlers:
        for bot, n in crawlers.most_common():
            d = len(crawl_days[bot])
            print('  %-34s %6d hit%s over %d day%s'
                  % (bot, n, '' if n == 1 else 's', d, '' if d == 1 else 's'))
    else:
        print('  none seen in this log window.')
        print('  If this stays empty for weeks, the site is not being picked up.')

    missing = [l for l in sorted(set(CRAWLERS.values())) if l not in crawlers]
    if missing:
        print('\n  not seen yet: ' + ', '.join(missing[:6]) + ('…' if len(missing) > 6 else ''))


if __name__ == '__main__':
    main()
