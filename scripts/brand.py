"""Brand profile for the scripts: brand/brand.json next to SKILL.md, or the folder in $VIDEO_BRAND_DIR.
Made by onboarding (ONBOARDING.md); start from brand.example/."""
import json, os, sys
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.environ.get('VIDEO_BRAND_DIR') or os.path.join(SKILL, 'brand')
def cfg():
    p = os.path.join(DIR, 'brand.json')
    if not os.path.exists(p): sys.exit(f'No brand profile at {p}. Run onboarding first (ONBOARDING.md), or set VIDEO_BRAND_DIR.')
    return json.load(open(p, encoding='utf8'))
def path(rel):
    """A file named in brand.json, relative to the brand folder (absolute paths pass through)."""
    return rel if os.path.isabs(rel) else os.path.join(DIR, rel)
