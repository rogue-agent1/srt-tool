#!/usr/bin/env python3
"""srt_tool - Parse, shift, merge, and convert SRT subtitle files."""
import sys, re

def parse_time(s):
    h, m, sec = s.replace(',','.').split(':')
    return float(h)*3600 + float(m)*60 + float(sec)

def fmt_time(t):
    h = int(t // 3600); t %= 3600
    m = int(t // 60); t %= 60
    s = int(t); ms = int((t - s) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def parse_srt(text):
    blocks = re.split(r'\n\n+', text.strip())
    subs = []
    for block in blocks:
        lines = block.strip().splitlines()
        if len(lines) < 3: continue
        times = lines[1].split(' --> ')
        subs.append({'start': parse_time(times[0].strip()), 'end': parse_time(times[1].strip()), 'text': '\n'.join(lines[2:])})
    return subs

def to_srt(subs):
    out = []
    for i, s in enumerate(subs, 1):
        out.append(f"{i}\n{fmt_time(s['start'])} --> {fmt_time(s['end'])}\n{s['text']}\n")
    return '\n'.join(out)

def shift(subs, seconds):
    for s in subs:
        s['start'] = max(0, s['start'] + seconds)
        s['end'] = max(0, s['end'] + seconds)
    return subs

def to_txt(subs):
    return '\n'.join(s['text'] for s in subs)

def stats(subs):
    print(f"Subtitles: {len(subs)}")
    if subs:
        print(f"Duration: {fmt_time(subs[0]['start'])} - {fmt_time(subs[-1]['end'])}")
        words = sum(len(s['text'].split()) for s in subs)
        print(f"Words: {words}")
        chars = sum(len(s['text']) for s in subs)
        print(f"Characters: {chars}")

def main():
    args = sys.argv[1:]
    if not args or '-h' in args:
        print("Usage:\n  srt_tool.py shift FILE SECONDS\n  srt_tool.py to-txt FILE\n  srt_tool.py stats FILE"); return
    cmd, path = args[0], args[1]
    subs = parse_srt(open(path).read())
    if cmd == 'shift':
        secs = float(args[2])
        print(to_srt(shift(subs, secs)))
    elif cmd == 'to-txt': print(to_txt(subs))
    elif cmd == 'stats': stats(subs)

if __name__ == '__main__': main()
