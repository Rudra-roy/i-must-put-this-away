"""List the recorded clips the game can use. Run after split_vo.py: python3 tools/vo_index.py"""
import json, glob, os, csv
have = sorted(os.path.basename(f)[:-4] for f in glob.glob('site/assets/audio/vo/*.mp3')); os.makedirs('site/assets/audio/vo', exist_ok=True)
json.dump(have, open('site/assets/audio/vo/index.json', 'w')); need = [r['id'] for r in csv.DictReader(open('planning/narrator_vo_lines.csv', encoding='utf-8'))] + [f'john_{i:02d}' for i in range(1, 15)]
print(len(have), 'clips indexed; still to record:', len(set(need) - set(have)), '; not in the script:', sorted(set(have) - set(need)) or 'none')
