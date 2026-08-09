#!/usr/bin/env python3
"""MengTo/Skills 설치 목록 조회 — /디자인 슬래시 명령이 호출한다.
인자 없으면 카테고리별 전체 목록, 인자 있으면 이름/설명에서 검색.
검색어는 한국어 개념어도 받는다 — KOREAN_ALIASES 로 영어 키워드로 확장해서 매칭한다
(webgl/gsap 같은 전문용어를 몰라도 "3d", "애니메이션" 같은 말로 찾을 수 있게).
미리보기 이미지(demo/preview.jpg)가 있는 스킬은 경로를 함께 출력한다.
"""
import json
import os
import re
import sys

SKILLS_DIR = os.path.expanduser('~/.claude/skills')
MANIFEST = os.path.join(SKILLS_DIR, '.mengto-manifest.json')

CAT_ORDER = ['web-design', 'ui', 'game-development', 'media', 'codex']
CAT_NAMES = {
    'web-design': '웹 디자인',
    'ui': 'UI 컴포넌트',
    'game-development': '게임 개발',
    'media': '미디어 · 이미지',
    'codex': 'Codex 워크플로',
}

# 한국어 개념어 → 실제 스킬 이름/설명에 쓰이는 영어 키워드.
# 긴 키(복합어)를 먼저 검사하도록 길이순으로 정렬해서 쓴다 — "다크모드"가
# "다크"보다 먼저 매칭되어야 더 정확한 별칭을 우선 적용한다.
KOREAN_ALIASES = {
    # 3D / WebGL / 렌더링
    '3d': ['three', 'webgl', '3d', 'globe'], '입체': ['three', 'webgl', '3d'],
    '쓰리제이에스': ['three'], '웹지엘': ['webgl'],
    '지구본': ['globe'], '지구': ['globe'],
    '쉐이더': ['shader'], '셰이더': ['shader'],
    # 애니메이션 / 모션
    '애니메이션': ['animation', 'motion', 'gsap'], '움직임': ['animation', 'motion'],
    '모션': ['motion', 'animation'], '지에스에이피': ['gsap'],
    '스크롤': ['scroll'], '패럴랙스': ['parallax'],
    '스티키': ['sticky'], '고정': ['sticky', 'pin'],
    '호버': ['hover'], '마우스오버': ['hover'],
    '전환': ['transition', 'reveal'], '리빌': ['reveal'],
    '등장': ['reveal', 'stagger'], '순차': ['stagger'],
    '타임라인': ['timeline'], '흐르는': ['marquee'], '마퀴': ['marquee'],
    # 배경 / 분위기
    '배경': ['background', 'atmosphere'], '분위기': ['atmosphere', 'ambient'],
    '그라디언트': ['gradient'], '그러데이션': ['gradient'],
    '메시그라디언트': ['mesh-gradient'],
    '입자': ['particle'], '파티클': ['particle'],
    '안개': ['fog'], '눈': ['snow'], '낙엽': ['leaves'], '나뭇잎': ['leaves'],
    '방울': ['blob'], '액체': ['liquid', 'blob', 'gooey'], '유동': ['liquid', 'gooey'],
    '도트': ['dither', 'pixel'], '픽셀': ['pixel', 'dither'],
    # 색·톤
    '다크모드': ['dark'], '어두운': ['dark'], '검정': ['dark', 'black'],
    '라이트모드': ['light', 'clean'], '밝은': ['light', 'clean', 'bright'],
    '흰색': ['white', 'clean', 'paper'], '화이트': ['white', 'clean'],
    '베이지': ['beige'], '종이': ['paper'], '미니멀': ['minimal', 'clean'],
    '네온': ['neon', 'glow', 'laser'], '빛': ['glow', 'laser', 'light'],
    '발광': ['glow'], '글로우': ['glow'], '레이저': ['laser'],
    '유리': ['glass'], '글래스': ['glass'], '반투명': ['glass', 'blur'],
    '블러': ['blur'], '흐림': ['blur'],
    '금속': ['metal'], '메탈': ['metal'],
    # 레이아웃 / 구조
    '그리드': ['grid'], '격자': ['grid'],
    '카드': ['card'], '테두리': ['border', 'corner'], '모서리': ['corner'],
    '프레임': ['frame', 'framed'], '중첩': ['nested'],
    '분할': ['split'], '레이아웃': ['layout'], '와이어프레임': ['wireframe'],
    '에디토리얼': ['editorial'], '잡지': ['editorial', 'magazine'],
    '브루탈리즘': ['brutalist'], '스큐어모픽': ['skeuomorphic'],
    '스큐모픽': ['skeuomorphic'], '글래스모피즘': ['glass'],
    '에이전시': ['agency'], '스튜디오': ['agency', 'studio'],
    '포트폴리오': ['portfolio'],
    # 컴포넌트
    '버튼': ['button'], '아이콘': ['icon', 'logo'], '로고': ['logo'],
    '가격표': ['pricing'], '요금제': ['pricing'], '랜딩페이지': ['landing'],
    '랜딩': ['landing'], '커서': ['cursor', 'pointer'], '마우스': ['cursor', 'pointer'],
    '숫자': ['number'], '시계': ['clock'], '스켈레톤': ['skeleton'],
    '로딩': ['loading', 'skeleton'], '그림자': ['shadow'],
    # 사진/미디어
    '이미지': ['image', 'photo'], '사진': ['image', 'photo', 'unsplash'],
    '스톡이미지': ['unsplash', 'aura'], '영상': ['video', 'recording'],
    '비디오': ['video', 'recording'], '녹화': ['recording'],
    '음성': ['tts', 'voice', 'speech'], '목소리': ['tts', 'voice'],
    '나레이션': ['tts', 'narration'], '사운드': ['audio', 'sound'],
    '소리': ['audio', 'sound'],
    # 성능/접근성
    '성능': ['performance', 'optimize'], '최적화': ['optimize', 'performance'],
    '접근성': ['accessibility'], '반응형': ['mobile', 'responsive'],
    '모바일': ['mobile'],
    # 게임
    '게임': ['game'], '전투': ['combat'], '몬스터': ['monster', 'enemy'],
    '적': ['enemy'], '보스': ['boss'], '인벤토리': ['inventory'],
    '아이템': ['inventory', 'item'], '레벨': ['level'], '카메라': ['camera'],
    '캐릭터': ['character', 'rigged'], '맵에디터': ['map-editor'],
    '아이소메트릭': ['isometric'], '전리품': ['loot'],
    # 텍스트/문서
    '타이포그래피': ['typography'], '폰트': ['font', 'typography', 'serif'],
    '글씨체': ['font', 'serif'], '세리프': ['serif'],
    # 기타 도구
    '디자인시스템': ['design system'], '아이콘팩': ['icon'],
    '물리엔진': ['matter', 'physics'], '충돌': ['matter', 'physics', 'collision'],
    '체크리스트': ['checklist'], '스크린샷': ['screenshot', 'capture'],
    '캡처': ['capture'],
    # 색상 팔레트 (실사용 여부는 word-boundary 검사로 확인된 것만 등록.
    # 0건인 것도 있는데 그 경우 "인식은 했지만 매칭 없음"으로 정직하게 보여준다)
    '파스텔': ['pastel'], '민트': ['mint'], '코랄': ['coral'],
    '라벤더': ['lavender'], '무지개': ['rainbow'],
    '흑백': ['monochrome', 'mono', 'grayscale'], '모노크롬': ['monochrome', 'mono'],
    '그레이스케일': ['grayscale', 'monochrome'],
    # 기기 / 앱 — 진짜 전용 콘텐츠가 있는 것만 등록한다 (아래 확인).
    '앱': ['app'], '태블릿': ['tablet'], '데스크탑': ['desktop'], '데스크톱': ['desktop'],
    # 무드 / 장르 — word-boundary 로 실사용 확인된 것만 (뒤 숫자는 확인된 건수)
    '럭셔리': ['luxury', 'premium'],                    # luxury 5, premium 35
    '레트로': ['retro', 'vintage'],                      # retro 3, vintage 4
    '빈티지': ['vintage', 'retro'],
    '미래적': ['futuristic', 'sci-fi'], '퓨처리스틱': ['futuristic'],  # futuristic 3, sci-fi 8
    '사이버펑크': ['cyberpunk', 'neon'],                  # cyberpunk 3, neon 16
    '우주': ['space', 'orbit'],                          # space 24, orbit 5
    '대시보드': ['dashboard'], '데이터': ['data', 'dashboard'],  # dashboard 13, data 48
    '스타트업': ['startup', 'saas'],                      # startup 5, saas 18
    '기업용': ['enterprise', 'corporate'], '엔터프라이즈': ['enterprise'],  # enterprise 8
    '시네마틱': ['cinematic'], '영화같은': ['cinematic'],  # cinematic 22
    '소셜': ['social'],                                   # social 6
    '해커스타일': ['terminal', 'matrix', 'dark'],
}

# 연상 검색 — 브랜드/제품 이름 그대로를 다루는 스킬은 없어도, 그 브랜드가
# 연상시키는 디자인 언어로 대신 찾는다. "없습니다"로 끝내지 않는 게 핵심.
# 각 항목은 (사용자에게 보여줄 근거 설명, 실제로 desc-tier 에서 걸리는 걸
# 확인한 영어 키워드) — 근거 없이 아무 팔레트나 붙이지 않는다.
#   아이폰/아이패드/맥 → Apple 은 최근(iOS 18~) "Liquid Glass"로 부르는
#     반투명 유리질감 UI 언어를 전면에 세웠고, 그 전에도 화이트·미니멀·
#     둥근 모서리·프리미엄 톤이 브랜드 정체성이었다. glass/premium/frosted
#     는 desc-tier 에서 각각 4/19/4건 실제로 걸리는 걸 확인했다.
#   안드로이드/구글 → Material Design 은 카드형 레이어 + elevation(그림자)
#     + 그리드 구조가 핵심 문법이다.
ASSOCIATIONS = {
    '아이폰': ('Apple 특유의 유리질감(iOS Liquid Glass) · 미니멀 · 프리미엄 톤과 연결됩니다',
               ['glass', 'minimal', 'clean', 'premium', 'frosted']),
    '아이패드': ('Apple 제품군과 같은 유리질감 · 미니멀 톤과 연결됩니다',
                ['glass', 'minimal', 'clean', 'frosted']),
    '맥북': ('Apple 제품군과 같은 미니멀 · 프리미엄 톤과 연결됩니다',
             ['minimal', 'clean', 'premium']),
    '아이맥': ('Apple 제품군과 같은 미니멀 · 프리미엄 톤과 연결됩니다',
              ['minimal', 'clean', 'premium']),
    '애플': ('Apple 브랜드의 유리질감 · 미니멀 · 프리미엄 톤과 연결됩니다',
             ['glass', 'minimal', 'clean', 'premium']),
    '안드로이드': ('Google Material Design 특유의 카드 · 그림자(elevation) · 그리드 구조와 연결됩니다',
                 ['card', 'shadow', 'grid']),
    '구글': ('Google Material Design 톤 — 카드 · 그림자 · 그리드 구조와 연결됩니다',
             ['card', 'shadow', 'grid']),
    '삼성': ('Android/Material 계열과 같은 카드 · 그림자 · 그리드 구조와 연결됩니다',
             ['card', 'shadow', 'grid']),
    # 아래부터는 브랜드명 자체는 말뭉치에 0건 — 그 브랜드의 알려진 디자인
    # 정체성으로만 연결한다(각 키워드는 desc-tier 실사용 건수 확인함).
    '넷플릭스': ('어두운 배경의 시네마틱 톤과 연결됩니다',
               ['cinematic', 'dark']),                       # cinematic 22
    '스포티파이': ('그라디언트를 쓴 대담한 다크 톤과 연결됩니다',
                 ['gradient', 'dark', 'bold']),               # gradient 34
    '테슬라': ('미래적·미니멀한 다크 테크 톤과 연결됩니다',
              ['futuristic', 'minimal', 'dark']),
    '우버': ('데이터 중심의 다크·볼드 톤과 연결됩니다',
            ['dark', 'data', 'bold']),                        # data 48
    '에어비앤비': ('따뜻하고 친근한 에디토리얼 톤과 연결됩니다',
                 ['warm', 'friendly', 'editorial']),          # warm 13, editorial 32
    '링크드인': ('기업용 · 엔터프라이즈 톤과 연결됩니다',
               ['enterprise', 'corporate']),
    '인스타그램': ('그라디언트를 쓴 경쾌한 톤과 연결됩니다',
                 ['gradient', 'playful']),                    # playful 12
    '해커': ('터미널 · 매트릭스 스타일의 모노크롬 다크 톤과 연결됩니다',
            ['terminal', 'matrix', 'monochrome', 'dark']),
}

# 그래도 정말 대응되는 게 없을 때(연상어에도 안 걸릴 때) 보여줄 안내.
NO_ASSOCIATION_HINT = '이 스킬 팩(웹사이트·3D·게임 위주)엔 직접적으로도, 연상되는 디자인으로도 걸리는 게 없습니다.'


def load_manifest():
    if not os.path.exists(MANIFEST):
        print('설치 정보를 찾을 수 없습니다:', MANIFEST, file=sys.stderr)
        sys.exit(1)
    with open(MANIFEST, encoding='utf-8') as f:
        return json.load(f)


def read_skill_md(name):
    """(frontmatter description 한 줄, 전체 본문) 을 함께 돌려준다.
    화면 표시는 한 줄 설명으로 짧게, 검색 매칭은 전체 본문으로 넓게 — 두 목적이
    같은 텍스트를 쓰면 안 된다. 한 줄 설명에는 없고 Workflow/Scope 본문에만
    등장하는 단어(예: pastel, mint)가 실제로 많다."""
    path = os.path.join(SKILLS_DIR, name, 'SKILL.md')
    if not os.path.exists(path):
        return '', ''
    text = open(path, encoding='utf-8').read()
    m = re.search(r'^description:\s*"?(.*?)"?\s*$', text, re.M)
    return (m.group(1) if m else ''), text


def preview_path(name):
    p = os.path.join(SKILLS_DIR, name, 'demo', 'preview.jpg')
    return p if os.path.exists(p) else None


def expand_query(query):
    """한국어 쿼리에서 사전에 등록된 개념어를 찾아 (개념어, 영어 키워드들) 목록을 만든다.
    긴 키를 먼저 검사해 "다크모드"가 "다크"에 앞서 매칭되게 한다."""
    q = query.lower()
    hits = []
    for key in sorted(KOREAN_ALIASES, key=len, reverse=True):
        if key in q:
            hits.append((key, KOREAN_ALIASES[key]))
    return hits


def expand_associations(query):
    """직접 대응하는 스킬이 없는 브랜드/제품명을, 그게 연상시키는 디자인
    개념으로 확장한다. (개념어, 근거설명, 영어키워드) 목록을 돌려준다."""
    q = query.lower()
    hits = []
    for key in sorted(ASSOCIATIONS, key=len, reverse=True):
        if key in q:
            why, aliases = ASSOCIATIONS[key]
            hits.append((key, why, aliases))
    return hits


def contains_term(haystack, term):
    """단어 경계로 매칭한다 — 'app' 이 'approach' 안에서 우연히 걸리는 것을 막는다."""
    return re.search(r'\b' + re.escape(term.lower()) + r'\b', haystack) is not None


CACHE_DIR = os.path.join(SKILLS_DIR, '.preview-cache')


def _render_grid(items, out_path, thumb_w, thumb_h, cols, font_size=14):
    """(라벨, 이미지경로) 목록을 격자 한 장으로 렌더링해 out_path 에 저장한다.
    build_contact_sheet 와 build_gallery 가 공유하는 그리기 로직."""
    from PIL import Image, ImageDraw, ImageFont

    label_h, pad = 26, 4
    rows = -(-len(items) // cols)  # ceil
    cell_w, cell_h = thumb_w + pad * 2, thumb_h + label_h + pad * 2
    sheet = Image.new('RGB', (cols * cell_w, rows * cell_h), '#ffffff')
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', font_size)
    except Exception:
        font = ImageFont.load_default()

    for i, (label, img_path) in enumerate(items):
        col, row = i % cols, i // cols
        x0, y0 = col * cell_w + pad, row * cell_h + pad
        try:
            im = Image.open(img_path).convert('RGB')
        except Exception:
            continue
        # cover-fit: 비율 유지하며 채우고 중앙을 잘라낸다
        src_ratio = im.width / im.height
        dst_ratio = thumb_w / thumb_h
        if src_ratio > dst_ratio:
            new_h = thumb_h
            new_w = int(new_h * src_ratio)
        else:
            new_w = thumb_w
            new_h = int(new_w / src_ratio)
        im = im.resize((new_w, new_h))
        left = (new_w - thumb_w) // 2
        top = (new_h - thumb_h) // 2
        im = im.crop((left, top, left + thumb_w, top + thumb_h))
        sheet.paste(im, (x0, y0))
        draw.rectangle([x0, y0 + thumb_h, x0 + thumb_w, y0 + thumb_h + label_h], fill='#111111')
        text = label if len(label) <= 34 else label[:32] + '…'
        draw.text((x0 + 6, y0 + thumb_h + 5), text, fill='#ffffff', font=font)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path, quality=88)
    return out_path


def build_contact_sheet(query, scored, limit=9):
    """검색 결과 상위 스킬들의 preview.jpg 를 한 장의 격자 이미지로 합친다.
    하나씩 여러 번 열어보는 대신, 한 번에 훑어보는 미리보기를 만드는 게 목적이다.
    Pillow 가 없거나 미리보기 있는 결과가 하나도 없으면 None."""
    try:
        import PIL  # noqa: F401
    except ImportError:
        return None

    items = [(name, prev) for _score, name, _cat, _desc, prev in scored if prev][:limit]
    if not items:
        return None

    slug = re.sub(r'[^a-z0-9가-힣]+', '-', query.lower()).strip('-') or 'query'
    out_path = os.path.join(CACHE_DIR, f'{slug}.jpg')
    return _render_grid(items, out_path, thumb_w=320, thumb_h=180, cols=min(3, len(items)))


def build_gallery(entries):
    """전체 설치 스킬을 카테고리별로, 한 이미지에 24개씩(6열×4행) 나눠
    격자로 렌더링한다. 검색 없이 "다 보고 싶다"는 요청에 대응하는 기능 —
    124개를 한 장에 다 넣으면 라벨이 안 보여서 카테고리 단위로 페이지를 나눈다.
    Pillow 없으면 빈 리스트."""
    try:
        import PIL  # noqa: F401
    except ImportError:
        return []

    by_cat = {}
    for name, cat, _desc, _body, prev in entries:
        if prev:
            by_cat.setdefault(cat, []).append((name, prev))

    PAGE_SIZE = 24  # 6 x 4
    out_paths = []
    for cat in CAT_ORDER:
        items = sorted(by_cat.get(cat, []))
        if not items:
            continue
        pages = [items[i:i + PAGE_SIZE] for i in range(0, len(items), PAGE_SIZE)]
        for pi, page in enumerate(pages, start=1):
            cols = min(6, len(page))
            suffix = f'-{pi}' if len(pages) > 1 else ''
            out_path = os.path.join(CACHE_DIR, f'gallery-{cat}{suffix}.jpg')
            _render_grid(page, out_path, thumb_w=200, thumb_h=113, cols=cols, font_size=12)
            out_paths.append((cat, pi, len(pages), out_path))
    return out_paths


def main():
    query = sys.argv[1].strip() if len(sys.argv) > 1 else ''
    manifest = load_manifest()

    entries = []
    for name, cat in manifest.items():
        desc, body = read_skill_md(name)
        entries.append((name, cat, desc, body, preview_path(name)))

    GALLERY_TRIGGERS = {'전체보기', '전체', '갤러리', '모두보기', '다보기', 'gallery', 'all'}
    if query.strip() in GALLERY_TRIGGERS:
        pages = build_gallery(entries)
        if not pages:
            print('Pillow 가 없어 갤러리 이미지를 만들 수 없습니다.')
            return
        total = sum(1 for e in entries if e[4])
        print(f'전체 {len(entries)}개 스킬 중 미리보기 있는 {total}개를 카테고리별로 모았습니다.\n')
        for cat, pi, total_pages, path in pages:
            page_tag = f' ({pi}/{total_pages}쪽)' if total_pages > 1 else ''
            print(f'🖼 {CAT_NAMES.get(cat, cat)}{page_tag}: {path}')
        return

    if query:
        concept_hits = expand_query(query)
        assoc_hits = expand_associations(query)
        # 연상 키워드도 같은 검색 파이프라인을 타게 concept_hits 형태로 합친다.
        all_hits = concept_hits + [(k, aliases) for k, _why, aliases in assoc_hits]
        ql = query.lower()

        def run_search(text_field):
            """text_field: 'desc'(한 줄 설명) 또는 'body'(전체 본문) 중 어디서 찾을지."""
            out = []
            for name, cat, desc, body, prev in entries:
                text = desc if text_field == 'desc' else body
                haystack = f'{name.replace("-", " ")} {text}'.lower()
                score = 0
                for _key, aliases in all_hits:
                    if any(contains_term(haystack, a) for a in aliases):
                        score += 1
                if len(ql) > 2 and contains_term(haystack, ql):
                    score += 1
                elif ql in haystack:
                    score += 0.5
                if score:
                    out.append((score, name, cat, desc, prev))
            return out

        # 한 줄 설명(=스킬의 핵심 주제)에서 먼저 찾는다 — 정밀도가 높다.
        # 짧은 단어(다크·커서 등)는 본문 전체에서 찾으면 우발적 언급까지 걸려
        # 노이즈가 된다("light-mode-paper-technical" 이 "다크모드"에 걸리는 식).
        #
        # 다만 "0건일 때만 본문 확장"은 부정확했다 — desc-tier 에서 우연히 1건만
        # 걸리면 그걸로 멈춰버려서, 본문에 28건이나 있는 "우주"(space/orbit) 같은
        # 단어가 1건으로 보고됐다. desc-tier 결과가 적을 때(<MIN_DESC_HITS)는
        # 본문도 같이 보되, desc 매칭을 위로 오게 점수를 더 준다.
        MIN_DESC_HITS = 3
        desc_scored = run_search('desc')
        # desc-tier 매칭은 본문 매칭보다 항상 더 정밀하므로 큰 가중치를 더해
        # 정렬에서 항상 위로 오게 한다(우연히 본문 점수가 더 높아 역전되는 것 방지).
        scored = [(score + 100, name, cat, desc, prev) for score, name, cat, desc, prev in desc_scored]
        used_body = False
        if len(desc_scored) < MIN_DESC_HITS:
            body_scored = run_search('body')
            used_body = True
            seen = {name for _score, name, *_ in scored}
            for score, name, cat, desc, prev in body_scored:
                if name not in seen:
                    scored.append((score, name, cat, desc, prev))
                    seen.add(name)

        if not scored:
            print(f'"{query}" 에 맞는 스킬이 없습니다.')
            if concept_hits or assoc_hits:
                terms = ', '.join(k for k, _ in concept_hits) or ', '.join(k for k, *_ in assoc_hits)
                print(f'다음 개념어로 인식했지만 매칭되는 스킬이 없습니다: {terms}')
            else:
                print(NO_ASSOCIATION_HINT)
            names = sorted(e[0] for e in entries)
            close = [n for n in names if query[:2].lower() in n.lower()][:8]
            if close:
                print('비슷한 이름:', ', '.join(close))
            return

        scored.sort(key=lambda x: (-x[0], x[1]))
        if concept_hits:
            print(f'"{query}" → 인식한 개념어: {", ".join(k for k, _ in concept_hits)}')
        if assoc_hits:
            for key, why, _aliases in assoc_hits:
                print(f'연상 검색: "{key}" 를 직접 다루는 스킬은 없어서 → {why}')
        if used_body:
            print('(설명만으로는 결과가 적어 본문 전체까지 넓혔습니다 — 위쪽은 설명에서, 아래쪽은 본문에서만 걸린 것이라 관련도가 더 느슨할 수 있습니다)')
        print(f'검색 결과 {len(scored)}개\n')
        for score, name, cat, desc, prev in scored:
            print(f'● {name}  [{CAT_NAMES.get(cat, cat)}]')
            if desc:
                print(f'  {desc}')
            print(f'  → cat ~/.claude/skills/{name}/SKILL.md')
            if prev:
                print(f'  🖼 미리보기: {prev}')
            print()

        sheet = build_contact_sheet(query, scored)
        if sheet:
            print(f'🖼🖼 모아보기(상위 {min(9, len(scored))}개 한 장으로): {sheet}')
        return

    by_cat = {}
    for name, cat, desc, body, prev in entries:
        by_cat.setdefault(cat, []).append((name, desc, prev))

    total = len(entries)
    with_preview = sum(1 for e in entries if e[4])
    print(f'설치된 디자인 스킬 {total}개 (미리보기 있음 {with_preview}개)\n')
    for cat in CAT_ORDER:
        items = sorted(by_cat.get(cat, []))
        if not items:
            continue
        print(f'## {CAT_NAMES.get(cat, cat)} ({len(items)})')
        for name, desc, prev in items:
            short = (desc[:64] + '…') if len(desc) > 64 else desc
            mark = ' 🖼' if prev else ''
            print(f'- {name}{mark} — {short}')
        print()
    print('사용법: /디자인 <검색어>  — 한국어 개념어(예: "다크모드", "3d", "커서")로도 검색됩니다')
    print('       /디자인 아이폰    — 브랜드명은 연상되는 디자인 언어로 찾습니다')
    print('       /디자인 전체보기  — 설치된 모든 스킬의 미리보기를 카테고리별 갤러리로 봅니다')


if __name__ == '__main__':
    main()
