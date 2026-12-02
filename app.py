
import streamlit as st
from openai import OpenAI
from datetime import date
import json
import base64
import re


# ==========================================
# 1. 페이지 설정
# ==========================================

st.set_page_config(
    page_title="BIRTHDAY RECORDS",
    page_icon="🎧",
    layout="wide"
)


# ==========================================
# 2. 디자인
# ==========================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .main {
        background-color: #fafafa;
    }

    .main-title {
        font-size: 48px;
        font-weight: 800;
        letter-spacing: -2px;
        text-align: center;
        margin-top: 35px;
        margin-bottom: 0;
    }

    .sub-title {
        text-align: center;
        color: #888888;
        font-size: 13px;
        letter-spacing: 3px;
        margin-bottom: 45px;
    }

    .album-title {
        font-size: 34px;
        font-weight: 800;
        letter-spacing: -1px;
        margin-bottom: 5px;
    }

    .album-subtitle {
        color: #888888;
        font-size: 14px;
        margin-bottom: 20px;
    }

    .section-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        color: #999999;
        margin-top: 25px;
        margin-bottom: 8px;
    }

    .track {
        padding: 15px 0;
        border-bottom: 1px solid #e8e8e8;
    }

    .track-number {
        color: #999999;
        font-size: 12px;
        letter-spacing: 1px;
    }

    .track-name {
        font-size: 17px;
        font-weight: 700;
    }

    .track-description {
        color: #777777;
        font-size: 13px;
        line-height: 1.6;
        margin-top: 5px;
    }

    .tagline {
        font-size: 18px;
        font-style: italic;
        color: #666666;
        margin-top: 15px;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 700;
        min-height: 45px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. API 설정
# ==========================================

TEXT_MODEL = "gpt-6-luna"
IMAGE_MODEL = "gpt-image-2.6-flare"


def get_api_key():

    # 1순위: Streamlit Secrets
    try:
        secret_key = st.secrets.get("OPENAI_API_KEY", "")
        if secret_key:
            return secret_key
    except Exception:
        pass

    # 2순위: 사이드바 직접 입력
    return st.session_state.get("manual_api_key", "")


# ==========================================
# 4. 앨범 생성 프롬프트
# ==========================================

SYSTEM_PROMPT = """
You are a professional music producer, album creative director,
and contemporary music curator.

Your task is to create a sophisticated fictional music album
inspired by the user's date of birth.

IMPORTANT:
- Treat the date as a creative source, not as astrology or fortune telling.
- Do not make personality or destiny predictions.
- Create an album that feels like a real contemporary artist's
  studio album.
- Avoid childish, generic, horoscope-like, or overly sentimental concepts.
- Prioritize originality, musical coherence, and refined aesthetics.

Use the date creatively:

1. Month:
   Use the season, natural atmosphere, temperature, and imagery.

2. Day:
   Interpret numerical patterns as rhythm, repetition,
   structure, or musical motifs.

3. Year:
   Use the era as inspiration for sonic textures and production.

4. Full date:
   Connect all elements into one coherent album identity.

MUSICAL DIRECTION:
Consider genres such as:
Synth-pop, UK Garage, 2-Step, Alternative R&B,
Future Bass, Dream Pop, Electronic Pop, Indie Pop,
Hyperpop and contemporary R&B.

Create exactly FIVE tracks.

Track structure:
1. Opening: Introduces the album's sonic identity.
2. Expansion: Develops the atmosphere.
3. Centerpiece: The strongest title track.
4. Transition: A sonic or emotional change.
5. Ending: Concludes the album and recalls its opening motif.

Return ONLY valid JSON.
Do not use Markdown code fences.

Use this exact structure:

{
    "album_title": "Album title",
    "subtitle": "Album subtitle",
    "main_genre": "Main genre",
    "subgenres": ["Genre 2", "Genre 3"],
    "seasonal_motif": "Seasonal motif",
    "numerical_motif": "Numerical motif",
    "album_concept": "Album concept",
    "tagline": "Short album tagline",
    "visual_concept": "Detailed visual concept for the album cover",
    "tracks": [
        {
            "number": 1,
            "title": "Track title",
            "role": "Opening",
            "genre": "Track genre",
            "sound_description": "Sound and production description",
            "narrative": "Track narrative"
        }
    ]
}

The tracks array must contain exactly five tracks.
Write all descriptions in Korean, but album and track titles
may be in English.
"""


# ==========================================
# 5. JSON 데이터 정리
# ==========================================

def extract_json(text):

    text = text.strip()

    # 혹시 GPT가 코드 블록을 반환한 경우 제거
    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


# ==========================================
# 6. GPT로 앨범 생성
# ==========================================

def create_album(client, birthdate):

    user_prompt = f"""
    Create a fictional music album inspired by this birthdate.

    Birthdate: {birthdate.strftime("%Y-%m-%d")}
    Year: {birthdate.year}
    Month: {birthdate.month}
    Day: {birthdate.day}

    Create an original, sophisticated five-track album.
    """

    response = client.responses.create(
        model=TEXT_MODEL,
        instructions=SYSTEM_PROMPT,
        input=user_prompt
    )

    album = extract_json(response.output_text)

    if len(album.get("tracks", [])) != 5:
        raise ValueError("앨범 트랙이 정확히 5개 생성되지 않았어. 다시 시도해 줘.")

    return album


# ==========================================
# 7. GPT Image로 앨범 커버 생성
# ==========================================

def create_album_cover(client, album):

    prompt = f"""
    Create a professional square music album cover.

    Album title: {album.get("album_title", "")}
    Subtitle: {album.get("subtitle", "")}
    Main genre: {album.get("main_genre", "")}

    Album concept:
    {album.get("album_concept", "")}

    Visual direction:
    {album.get("visual_concept", "")}

    Art direction:

    - Contemporary music album artwork.
    - Sophisticated editorial art direction.
    - Strong visual identity and memorable composition.
    - Refined color palette.
    - Visually rich but not cluttered.
    - Professional commercial album artwork.
    - Square 1:1 composition.

    Avoid:
    - Generic AI-looking artwork.
    - Childish illustrations.
    - Horoscope and zodiac symbols.
    - Unnecessary decorative elements.
    - Mockup frames, CD cases, or physical objects.
    - Random text, letters, logos, and watermarks.

    Do not include any text in the image.
    The album title will be displayed separately in the website.
    """

    result = client.images.generate(
        model=IMAGE_MODEL,
        prompt=prompt,
        size="1024x1024",
        n=1
    )

    image_bytes = base64.b64decode(
        result.data[0].b64_json
    )

    return image_bytes


# ==========================================
# 8. 세션 상태
# ==========================================

if "album" not in st.session_state:
    st.session_state.album = None

if "cover" not in st.session_state:
    st.session_state.cover = None

if "manual_api_key" not in st.session_state:
    st.session_state.manual_api_key = ""


# ==========================================
# 9. 사이드바
# ==========================================

with st.sidebar:

    st.markdown("## BIRTHDAY RECORDS")

    st.caption("AI-POWERED ALBUM GENERATOR")

    st.divider()

    st.markdown("### OpenAI API")

    st.text_input(
        "OpenAI API Key",
        type="password",
        key="manual_api_key",
        placeholder="sk-...",
        help="Streamlit Secrets에 키를 등록했다면 입력하지 않아도 돼."
    )

    st.caption(
        "API 키는 코드에 직접 작성하지 마세요."
    )

    st.divider()

    st.caption("TEXT MODEL")
    st.write(TEXT_MODEL)

    st.caption("IMAGE MODEL")
    st.write(IMAGE_MODEL)


# ==========================================
# 10. 메인 화면
# ==========================================

st.markdown(
    '<div class="main-title">BIRTHDAY RECORDS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'YOUR BIRTHDAY, YOUR OWN MUSIC ALBUM.'
    '</div>',
    unsafe_allow_html=True
)


st.markdown(
    "### Turn your date into music."
)

st.write(
    "생년월일을 입력하면 그 날짜에서 영감을 얻은 "
    "나만의 가상 정규 앨범을 만들어 줘."
)

st.write("")


# ==========================================
# 11. 생년월일 입력
# ==========================================

birthdate = st.date_input(
    "YOUR BIRTHDAY",
    value=date(2004, 1, 1),
    min_value=date(2004, 1, 1),
    max_value=date.today(),
    format="YYYY.MM.DD"
)

st.caption(
    "2004년 1월 1일부터 오늘까지 입력할 수 있어."
)


# ==========================================
# 12. 앨범 생성 버튼
# ==========================================

if st.button(
    "CREATE MY ALBUM",
    use_container_width=True,
    type="primary"
):

    api_key = get_api_key()

    if not api_key:

        st.error(
            "OpenAI API 키를 입력하거나 "
            "Streamlit Secrets에 등록해 줘."
        )

    else:

        try:

            client = OpenAI(api_key=api_key)

            with st.spinner(
                "Creating your personal music album..."
            ):

                album = create_album(
                    client,
                    birthdate
                )

                st.session_state.album = album
                st.session_state.cover = None
                st.session_state.album_birthdate = birthdate

            st.success("앨범이 완성됐어!")

        except Exception as e:

            st.error(
                f"앨범 생성 중 오류가 발생했어: {str(e)}"
            )


# ==========================================
# 13. 앨범 결과 출력
# ==========================================

if st.session_state.album is not None:

    album = st.session_state.album

    st.divider()

    st.markdown(
        '<div class="section-label">YOUR ALBUM</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1, 1.2], gap="large")

    with col1:

        if st.session_state.cover is not None:

            st.image(
                st.session_state.cover,
                use_container_width=True
            )

        else:

            st.markdown(
                """
                <div style="
                    width:100%;
                    aspect-ratio:1/1;
                    background:#eaeaea;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    color:#999;
                    text-align:center;
                    border-radius:4px;
                    flex-direction:column;
                ">
                    <div style="font-size:38px;">♫</div>
                    <div style="font-size:12px;letter-spacing:3px;">
                        ALBUM COVER
                    </div>
                    <div style="font-size:11px;margin-top:8px;">
                        Generate your artwork below
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    with col2:

        st.markdown(
            f'<div class="album-title">'
            f'{album.get("album_title", "Untitled")}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f'<div class="album-subtitle">'
            f'{album.get("subtitle", "")}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f"**{album.get('main_genre', '')}**"
        )

        subgenres = album.get("subgenres", [])

        if subgenres:
            st.caption(" / ".join(subgenres))

        st.markdown(
            '<div class="section-label">ALBUM CONCEPT</div>',
            unsafe_allow_html=True
        )

        st.write(
            album.get("album_concept", "")
        )

        st.markdown(
            f'<div class="tagline">'
            f'"{album.get("tagline", "")}"'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-label">INSPIRATION</div>',
            unsafe_allow_html=True
        )

        st.write(
            f"**Seasonal motif**  \n"
            f"{album.get('seasonal_motif', '')}"
        )

        st.write(
            f"**Numerical motif**  \n"
            f"{album.get('numerical_motif', '')}"
        )


    # ======================================
    # 14. 앨범 커버 생성
    # ======================================

    st.divider()

    st.markdown("### ALBUM ARTWORK")

    if st.session_state.cover is None:

        st.write(
            "앨범 콘셉트를 바탕으로 실제 커버 이미지를 생성해 봐."
        )

        if st.button(
            "GENERATE ALBUM COVER",
            use_container_width=True,
            type="primary"
        ):

            api_key = get_api_key()

            if not api_key:

                st.error("OpenAI API 키를 확인해 줘.")

            else:

                try:

                    client = OpenAI(api_key=api_key)

                    with st.spinner(
                        "Designing your album artwork..."
                    ):

                        cover = create_album_cover(
                            client,
                            album
                        )

                        st.session_state.cover = cover

                    st.success("앨범 커버가 완성됐어!")

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"이미지 생성 중 오류가 발생했어: {str(e)}"
                    )

    else:

        st.success("앨범 커버 생성 완료")

        st.download_button(
            label="DOWNLOAD ALBUM COVER",
            data=st.session_state.cover,
            file_name="birthday_records_cover.png",
            mime="image/png",
            use_container_width=True
        )


    # ======================================
    # 15. 트랙리스트
    # ======================================

    st.divider()

    st.markdown(
        '<div class="section-label">TRACKLIST</div>',
        unsafe_allow_html=True
    )

    st.markdown("## The Album")

    for track in album.get("tracks", []):

        try:
            track_number = int(track.get("number", 0))
        except (ValueError, TypeError):
            track_number = 0

        number_text = str(track_number).zfill(2)

        st.markdown(
            f"""
            <div class="track">
                <div class="track-number">
                    TRACK {number_text} · {track.get("role", "")}
                </div>
                <div class="track-name">
                    {track.get("title", "Untitled")}
                </div>
                <div class="track-description">
                    <b>{track.get("genre", "")}</b><br>
                    {track.get("sound_description", "")}<br>
                    {track.get("narrative", "")}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # ======================================
    # 16. 초기화
    # ======================================

    st.write("")

    if st.button(
        "CREATE ANOTHER ALBUM",
        use_container_width=True
    ):

        st.session_state.album = None
        st.session_state.cover = None

        st.rerun()
