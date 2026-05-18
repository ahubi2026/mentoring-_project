import csv
import io
import os
from datetime import datetime
from statistics import mean

import altair as alt
import pandas as pd
import streamlit as st


APP_TITLE = "나를 이끄는 위인멘토"
APP_SUBTITLE = "성인 여성을 위한 ASLQ 기반 AI 셀프리더십 성장 플랫폼"
AUTHOR_NAME = "eyjun"

QUESTIONS = [
    ("A1", "behavior", "나는 내가 성장하고 싶은 영역을 스스로 정하고, 구체적인 목표로 표현할 수 있다."),
    ("A2", "behavior", "나는 중요한 일을 미루지 않기 위해 일정, 우선순위, 진행상황을 주기적으로 점검한다."),
    ("A3", "behavior", "계획대로 되지 않았을 때, 원인을 확인하고 다음 행동을 수정하려고 한다."),
    ("B1", "natural_reward", "나는 해야 할 일 속에서도 나에게 의미 있거나 흥미로운 부분을 찾으려고 한다."),
    ("B2", "natural_reward", "반복적이거나 지루한 일도 나만의 방식으로 더 몰입할 수 있게 바꾸어 보려 한다."),
    ("B3", "natural_reward", "어떤 일을 끝냈을 때 결과뿐 아니라 그 과정에서 얻은 배움과 성장을 돌아본다."),
    ("C1", "constructive_thought", "어려운 상황에서도 '나는 해결 방법을 찾을 수 있다'는 자기대화를 하려고 한다."),
    ("C2", "constructive_thought", "실패나 스트레스를 겪을 때, 그 경험에서 배울 점이나 다른 해석 가능성을 찾아본다."),
    ("C3", "constructive_thought", "중요한 일을 앞두고, 내가 차분히 준비하고 성공적으로 해내는 모습을 구체적으로 떠올려 본다."),
]

FACTORS = {
    "behavior": {
        "name": "행동중심전략",
        "short": "행동",
        "summary": "목표 설정, 자기관찰, 실행 조절",
        "description": "목표를 행동 단위로 쪼개고, 진행 상황을 점검하며, 다음 행동을 수정하는 힘입니다.",
    },
    "natural_reward": {
        "name": "자연적 보상전략",
        "short": "의미",
        "summary": "과업 자체의 의미, 흥미, 내적 동기",
        "description": "해야 할 일 안에서 의미와 흥미를 찾고, 과정에서 배움과 성장을 발견하는 힘입니다.",
    },
    "constructive_thought": {
        "name": "건설적 사고패턴전략",
        "short": "사고",
        "summary": "긍정적 자기대화, 신념 점검, 성공 이미지화",
        "description": "실패와 스트레스를 다르게 해석하고, 해결 가능성을 떠올리며 자신을 차분히 이끄는 힘입니다.",
    },
}

MENTORS = {
    "behavior": [
        ("마리 퀴리", "장기 목표, 반복 실험, 연구 몰입", "목표를 작게 쪼개고 검증 가능한 실행으로 옮기도록 돕습니다."),
        ("이순신", "기록, 상황판단, 위기 속 실행", "압박 속에서도 오늘 할 일을 정리하고 침착하게 실행하도록 돕습니다."),
        ("벤자민 프랭클린", "습관관리, 자기점검, 루틴 설계", "루틴과 점검표로 미루던 일을 시작하게 돕습니다."),
        ("김만덕", "현실 문제 해결, 책임 있는 실천", "주변 조건을 살피며 실질적인 첫 행동을 찾도록 돕습니다."),
    ],
    "natural_reward": [
        ("프리다 칼로", "고통과 경험의 의미화", "겪어온 경험을 나만의 언어와 의미로 다시 바라보게 돕습니다."),
        ("윤동주", "내면의 언어, 가치 중심 성찰", "해야 하는 일 안에서 나의 가치와 조용한 동기를 찾도록 돕습니다."),
        ("리처드 파인만", "호기심, 놀이, 배움의 즐거움", "지루한 과제에 실험과 놀이의 감각을 더하도록 돕습니다."),
        ("레이첼 카슨", "일의 의미, 자연과 책임감", "작은 일이 더 큰 책임과 연결되는 지점을 보게 돕습니다."),
    ],
    "constructive_thought": [
        ("헬렌 켈러", "한계 재해석, 가능성 사고", "막힌 상황에서도 가능한 선택지를 다시 발견하도록 돕습니다."),
        ("넬슨 만델라", "장기적 관점, 감정의 전환", "감정에 휩쓸리지 않고 긴 호흡으로 판단하도록 돕습니다."),
        ("루스 베이더 긴즈버그", "논리적 자기확신, 차분한 저항", "근거 있는 자기확신과 차분한 표현을 연습하게 돕습니다."),
        ("플로렌스 나이팅게일", "사명감, 데이터 기반 문제해결", "상황을 숫자와 사실로 정리해 해결 실마리를 찾도록 돕습니다."),
    ],
}

ISSUES = ["커리어", "관계", "학습", "자기돌봄", "전환기"]
TONES = ["전략 코칭형", "따뜻한 격려형", "단호한 조언형", "성찰 질문형"]
MENUS = ["진단", "결과 리포트", "멘토링 룸", "성찰 일지", "성장 대시보드"]


def init_state():
    defaults = {
        "entered": False,
        "menu": "진단",
        "diagnosis_started": False,
        "answers": {question_id: 3 for question_id, _, _ in QUESTIONS},
        "issue": ISSUES[0],
        "tone": TONES[0],
        "pre_score": None,
        "post_score": None,
        "messages": [],
        "journals": [],
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def score_answers(answers):
    scores = {}
    for factor_key in FACTORS:
        values = [answers[qid] for qid, item_factor, _ in QUESTIONS if item_factor == factor_key]
        scores[factor_key] = round(mean(values), 2)
    scores["overall"] = round(mean([scores["behavior"], scores["natural_reward"], scores["constructive_thought"]]), 2)
    scores["lowest_factor"] = min(FACTORS.keys(), key=lambda key: scores[key])
    return scores


def interpret_score(score):
    if score >= 4.1:
        return "강점 영역"
    if score >= 3.1:
        return "보통 이상"
    if score >= 2.1:
        return "성장 필요 영역"
    return "우선 개입 필요 영역"


def match_mentor(scores):
    pool = MENTORS[scores["lowest_factor"]]
    issue_index = ISSUES.index(st.session_state.issue)
    tone_index = TONES.index(st.session_state.tone)
    name, focus, style = pool[(issue_index + tone_index) % len(pool)]
    return {"name": name, "focus": focus, "style": style}


def mission_for(factor):
    return {
        "behavior": "오늘 자기 전까지 내일 반드시 실행할 행동 1가지를 10자 이내로 적어보세요.",
        "natural_reward": "오늘 해야 할 일 하나에 '내가 얻는 배움' 한 줄을 붙여보세요.",
        "constructive_thought": "걱정 하나를 적고, 그 안에서 내가 통제할 수 있는 선택지 1개를 찾아보세요.",
    }[factor]


def apply_theme():
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="H",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        :root {
            --ink: #262335;
            --muted: #726f84;
            --line: rgba(113, 104, 141, .18);
            --panel: rgba(255, 255, 255, .88);
            --wash: #f8f5ff;
            --pink: #ff8fc7;
            --purple: #8d6bff;
            --cyan: #43d8ff;
            --deep: #211c3a;
            --violet: #5d48cf;
        }

        .stApp {
            background:
                radial-gradient(circle at 8% 12%, rgba(255, 143, 199, .24), transparent 28%),
                radial-gradient(circle at 88% 8%, rgba(67, 216, 255, .22), transparent 30%),
                linear-gradient(135deg, #fff8fd 0%, #f6f2ff 48%, #eefbff 100%);
            color: var(--ink);
        }

        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stSidebar"] {
            background:
                radial-gradient(circle at 20% 12%, rgba(255, 143, 199, .35), transparent 32%),
                radial-gradient(circle at 88% 35%, rgba(67, 216, 255, .22), transparent 34%),
                linear-gradient(180deg, #2b2452 0%, #191632 100%);
            border-right: 1px solid rgba(255,255,255,.16);
        }

        [data-testid="stSidebar"] * {
            color: #eff6f2;
        }

        [data-testid="stSidebar"] .stButton button {
            border-radius: 14px;
            border: 1px solid rgba(255,255,255,.22);
            background: rgba(255,255,255,.10);
            color: #ffffff;
            box-shadow: 0 10px 28px rgba(141, 107, 255, .14);
        }

        [data-testid="stSidebar"] .stButton button:hover {
            border-color: rgba(67,216,255,.62);
            background: linear-gradient(135deg, rgba(255,143,199,.28), rgba(141,107,255,.28), rgba(67,216,255,.22));
        }

        [data-testid="stSidebar"] .stRadio label {
            color: #f8f6ff !important;
            border-radius: 14px;
            padding: .52rem .7rem;
        }

        [data-testid="stSidebar"] .stRadio label:hover {
            background: rgba(255,255,255,.10);
        }

        h1, h2, h3 {
            letter-spacing: 0;
            color: var(--ink);
        }

        .landing-wrap {
            min-height: 78vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .landing-card {
            width: min(760px, 94vw);
            border: 1px solid var(--line);
            border-radius: 22px;
            background:
                linear-gradient(white, white) padding-box,
                linear-gradient(135deg, rgba(255,143,199,.75), rgba(141,107,255,.72), rgba(67,216,255,.72)) border-box;
            padding: 56px 54px;
            box-shadow: 0 28px 70px rgba(141, 107, 255, .18);
            text-align: center;
        }

        .landing-kicker, .kicker {
            color: #8d55df;
            font-weight: 850;
            font-size: .82rem;
            text-transform: uppercase;
        }

        .landing-title {
            font-size: clamp(2.4rem, 6vw, 4.4rem);
            line-height: 1.08;
            font-weight: 850;
            margin: 18px 0 18px;
        }

        .author-line {
            color: var(--muted);
            font-size: 1.05rem;
            margin-bottom: 34px;
        }

        .hero-panel {
            border: 1px solid var(--line);
            border-radius: 18px;
            background:
                linear-gradient(135deg, rgba(255,255,255,.95), rgba(250,247,255,.92)),
                radial-gradient(circle at 95% 8%, rgba(67,216,255,.25), transparent 28%);
            padding: 32px;
            box-shadow: 0 18px 42px rgba(93, 72, 207, .10);
            margin-bottom: 24px;
        }

        .page-title {
            font-size: clamp(2rem, 4vw, 3.2rem);
            line-height: 1.12;
            margin: 6px 0 10px;
        }

        .lead {
            color: var(--muted);
            font-size: 1.05rem;
            line-height: 1.75;
            max-width: 820px;
        }

        .soft-card {
            border: 1px solid var(--line);
            border-radius: 18px;
            background: rgba(255,255,255,.88);
            padding: 20px;
            box-shadow: 0 18px 34px rgba(93, 72, 207, .09);
            height: 100%;
        }

        .soft-card strong {
            color: #5d48cf;
        }

        .mentor-card {
            border-radius: 18px;
            padding: 28px;
            background:
                radial-gradient(circle at 12% 0%, rgba(255,143,199,.32), transparent 36%),
                radial-gradient(circle at 90% 20%, rgba(67,216,255,.27), transparent 34%),
                linear-gradient(135deg, #2d235b, #171531);
            color: #f6fbf8;
            box-shadow: 0 24px 54px rgba(45, 35, 91, .26);
        }

        .mentor-card h3, .mentor-card p, .mentor-card strong {
            color: #f6fbf8;
        }

        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 16px;
        }

        .pill {
            display: inline-flex;
            border-radius: 999px;
            padding: 7px 11px;
            background: rgba(141,107,255,.13);
            color: #5d48cf;
            font-size: .84rem;
            font-weight: 800;
        }

        .mentor-card .pill {
            background: rgba(255,255,255,.12);
            color: #dff4ee;
        }

        div[data-testid="stMetric"] {
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 18px 18px 14px;
            background: rgba(255,255,255,.9);
            box-shadow: 0 16px 34px rgba(93, 72, 207, .09);
        }

        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] [data-testid="stMetricLabel"],
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: var(--ink) !important;
        }

        .stButton button, .stDownloadButton button, .stFormSubmitButton button {
            border-radius: 999px;
            border: 0;
            background: linear-gradient(135deg, #ff8fc7 0%, #8d6bff 54%, #43d8ff 100%);
            color: #ffffff;
            font-weight: 800;
            min-height: 44px;
            box-shadow: 0 14px 30px rgba(141, 107, 255, .28), 0 0 18px rgba(67, 216, 255, .18);
        }

        .stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover {
            background: linear-gradient(135deg, #ff7fc1 0%, #7f5eff 54%, #25cfff 100%);
            color: #ffffff;
            box-shadow: 0 16px 36px rgba(141, 107, 255, .34), 0 0 24px rgba(67, 216, 255, .24);
        }

        .stRadio [role="radiogroup"] {
            gap: .35rem;
        }

        .stRadio label {
            border-radius: 10px;
            padding: .45rem .7rem;
        }

        .sidebar-stat {
            border: 1px solid rgba(255,255,255,.42);
            border-radius: 18px;
            padding: 20px;
            background: rgba(255,255,255,.94);
            box-shadow: 0 18px 42px rgba(6, 4, 22, .22), inset 0 1px 0 rgba(255,255,255,.75);
            margin: 18px 0 16px;
        }

        .sidebar-stat .stat-label {
            color: #6f6880 !important;
            font-size: .9rem;
            font-weight: 800;
            margin-bottom: 8px;
        }

        .sidebar-stat .stat-value {
            color: #2a2538 !important;
            font-size: 2.15rem;
            line-height: 1;
            font-weight: 850;
            margin-bottom: 16px;
        }

        .sidebar-stat .stat-line {
            color: #2a2538 !important;
            font-weight: 800;
            margin-top: 10px;
            line-height: 1.45;
        }

        .metric-card {
            border: 1px solid rgba(113,104,141,.18);
            border-radius: 18px;
            background: rgba(255,255,255,.9);
            padding: 20px;
            min-height: 134px;
            box-shadow: 0 18px 36px rgba(93,72,207,.09);
        }

        .metric-card .metric-label {
            color: #6f6880;
            font-size: .9rem;
            font-weight: 820;
            line-height: 1.35;
            min-height: 2.5em;
        }

        .metric-card .metric-value {
            color: #2a2538;
            font-size: 2.3rem;
            line-height: 1.05;
            font-weight: 850;
            margin: 8px 0 10px;
        }

        .metric-card .metric-chip {
            display: inline-flex;
            border-radius: 999px;
            padding: 6px 10px;
            background: linear-gradient(135deg, rgba(255,143,199,.20), rgba(67,216,255,.18));
            color: #5d48cf;
            font-size: .84rem;
            font-weight: 850;
        }

        .chart-shell {
            border: 1px solid rgba(113,104,141,.18);
            border-radius: 22px;
            background: rgba(255,255,255,.9);
            padding: 20px;
            box-shadow: 0 18px 38px rgba(93,72,207,.09);
            margin: 18px 0 24px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hide_sidebar_for_landing():
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {display: none;}
        .block-container {max-width: 100%; padding-top: 0;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_landing():
    hide_sidebar_for_landing()
    st.markdown(
        f"""
        <div class="landing-wrap">
            <div class="landing-card">
                <div class="landing-kicker">HerSelf Mentor</div>
                <div class="landing-title">{APP_TITLE}</div>
                <div class="author-line">저작자: {AUTHOR_NAME}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns([1.25, 1, 1.25])
    with col2:
        if st.button("들어가기", use_container_width=True):
            st.session_state.entered = True
            st.rerun()


def render_sidebar(scores, mentor):
    st.sidebar.markdown("## HerSelf Mentor")
    st.sidebar.caption("AI 셀프리더십 성장 플랫폼")
    st.sidebar.divider()

    for menu in MENUS:
        marker = "●" if st.session_state.menu == menu else "○"
        if st.sidebar.button(f"{marker} {menu}", key=f"menu_{menu}", use_container_width=True):
            st.session_state.menu = menu
            st.rerun()

    st.sidebar.divider()
    st.sidebar.markdown(
        f"""
        <div class="sidebar-stat">
            <div class="stat-label">현재 전체 평균</div>
            <div class="stat-value">{scores['overall']:.1f}</div>
            <div class="stat-line">추천 멘토: {mentor['name']}</div>
            <div class="stat-line">보완 요인: {FACTORS[scores['lowest_factor']]['name']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.divider()
    st.sidebar.caption("ASLQ 기반 예비진단, 멘토 매칭, 성찰 기록, 익명 CSV 내보내기 흐름으로 구성됩니다.")

    if st.sidebar.button("처음 화면으로", use_container_width=True):
        st.session_state.entered = False
        st.rerun()

    if st.sidebar.button("대화·성찰 초기화", use_container_width=True):
        st.session_state.messages = []
        st.session_state.journals = []
        st.session_state.pre_score = None
        st.session_state.post_score = None
        st.rerun()


def render_page_header(kicker, title, lead):
    st.markdown(
        f"""
        <section class="hero-panel">
            <div class="kicker">{kicker}</div>
            <h1 class="page-title">{title}</h1>
            <p class="lead">{lead}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_diagnosis_intro():
    render_page_header(
        "Self-Leadership Diagnosis",
        "셀프리더십 진단 안내",
        "이 진단은 성인 여성의 일, 학습, 관계, 돌봄, 삶의 전환기 맥락에서 자신의 셀프리더십 상태를 가볍게 점검하도록 설계된 예비진단입니다.",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="soft-card">
            <strong>진단 구성</strong><br><br>
            총 9문항이며 행동중심전략, 자연적 보상전략, 건설적 사고패턴전략의 3개 요인으로 나뉩니다.
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="soft-card">
            <strong>응답 방법</strong><br><br>
            각 문항은 1점부터 5점까지 선택합니다. 지금의 나에게 가장 가까운 상태를 고르면 됩니다.
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="soft-card">
            <strong>결과 활용</strong><br><br>
            가장 낮은 요인을 기준으로 멘토를 추천하고, 실천과제와 성찰 기록으로 이어집니다.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.info("1점은 '전혀 그렇지 않다', 3점은 '보통이다', 5점은 '매우 그렇다'에 해당합니다.")
    if st.button("진단 시작하기", use_container_width=True):
        st.session_state.diagnosis_started = True
        st.rerun()


def render_diagnosis_form():
    render_page_header(
        "Diagnosis Questions",
        "9문항 셀프리더십 진단",
        "문항별 점수를 선택한 뒤 현재 고민 분야와 원하는 멘토링 톤을 고르세요.",
    )

    with st.form("diagnosis_form"):
        for qid, factor, text in QUESTIONS:
            st.session_state.answers[qid] = st.slider(
                f"{qid} · {FACTORS[factor]['name']} - {text}",
                min_value=1,
                max_value=5,
                value=int(st.session_state.answers[qid]),
                help="1점: 전혀 그렇지 않다 / 5점: 매우 그렇다",
            )

        col1, col2 = st.columns(2)
        with col1:
            st.session_state.issue = st.selectbox("현재 고민 분야", ISSUES, index=ISSUES.index(st.session_state.issue))
        with col2:
            st.session_state.tone = st.selectbox("원하는 멘토링 톤", TONES, index=TONES.index(st.session_state.tone))

        submitted = st.form_submit_button("결과 계산하기", use_container_width=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("안내 페이지로 돌아가기", use_container_width=True):
            st.session_state.diagnosis_started = False
            st.rerun()

    if submitted:
        scores = score_answers(st.session_state.answers)
        if st.session_state.pre_score is None:
            st.session_state.pre_score = scores["overall"]
        st.session_state.menu = "결과 리포트"
        st.success("진단 결과가 계산되었습니다. 결과 리포트로 이동합니다.")
        st.rerun()


def render_diagnosis():
    if st.session_state.diagnosis_started:
        render_diagnosis_form()
    else:
        render_diagnosis_intro()


def render_result(scores):
    render_page_header(
        "Result Report",
        "요인별 점수와 해석",
        "진단 결과를 바탕으로 강점과 보완 영역을 확인합니다.",
    )

    c1, c2, c3, c4 = st.columns(4)
    metric_items = [
        ("전체 평균", scores["overall"], "현재 진단 평균"),
        ("행동중심전략", scores["behavior"], interpret_score(scores["behavior"])),
        ("자연적 보상전략", scores["natural_reward"], interpret_score(scores["natural_reward"])),
        ("건설적 사고패턴전략", scores["constructive_thought"], interpret_score(scores["constructive_thought"])),
    ]
    for column, (label, value, chip) in zip([c1, c2, c3, c4], metric_items):
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value:.1f}</div>
                    <span class="metric-chip">{chip}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    chart_df = pd.DataFrame(
        {
            "요인": ["행동중심전략", "자연적 보상전략", "건설적 사고패턴전략"],
            "점수": [scores["behavior"], scores["natural_reward"], scores["constructive_thought"]],
            "색상": ["Pink", "Purple", "Cyan"],
        }
    )
    chart = (
        alt.Chart(chart_df)
        .mark_bar(size=42, cornerRadiusTopLeft=12, cornerRadiusTopRight=12)
        .encode(
            x=alt.X("요인:N", sort=None, axis=alt.Axis(labelAngle=0, labelLimit=160, title=None)),
            y=alt.Y("점수:Q", scale=alt.Scale(domain=[0, 5]), axis=alt.Axis(title="점수", grid=True, tickCount=6)),
            color=alt.Color(
                "색상:N",
                scale=alt.Scale(domain=["Pink", "Purple", "Cyan"], range=["#ff8fc7", "#8d6bff", "#43d8ff"]),
                legend=None,
            ),
            tooltip=[alt.Tooltip("요인:N"), alt.Tooltip("점수:Q", format=".1f")],
        )
        .properties(height=300)
        .configure_view(strokeWidth=0)
        .configure_axis(labelColor="#6f6880", titleColor="#6f6880", gridColor="rgba(113,104,141,.16)")
    )
    st.altair_chart(chart, use_container_width=True)

    for factor_key, factor in FACTORS.items():
        st.markdown(
            f"""
            <div class="soft-card">
                <strong>{factor['name']}</strong> · {scores[factor_key]:.1f}점 · {interpret_score(scores[factor_key])}<br>
                <span>{factor['description']}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")

    if st.button("현재 결과를 사후진단으로 저장", use_container_width=True):
        st.session_state.post_score = scores["overall"]
        st.success("사후진단 점수가 저장되었습니다.")


def build_system_prompt(mentor, scores):
    lowest = FACTORS[scores["lowest_factor"]]["name"]
    return f"""
당신은 {mentor['name']}의 삶, 가치, 사고방식에서 영감을 받은 AI 셀프리더십 멘토입니다.
당신은 실제 {mentor['name']} 본인이 아니며, 역사적 사실을 단정적으로 왜곡하지 않습니다.
사용자의 진단 결과는 {lowest}이 상대적으로 낮습니다.

응답 원칙:
1. 사용자의 감정을 짧게 인정합니다.
2. 조언은 3단계 이하로 구체화합니다.
3. 마지막에는 오늘 실행할 수 있는 작은 과제를 제시합니다.
4. 의학, 법률, 정신건강 위기 상황은 전문가 도움을 권합니다.
5. 실제 인물의 발언처럼 보이는 허위 인용문을 만들지 않습니다.
""".strip()


def fallback_ai_reply(user_text, mentor, scores):
    factor = scores["lowest_factor"]
    guide = {
        "behavior": "그 일을 생각으로만 붙잡기보다 바로 보이는 첫 행동으로 바꾸는 것이 좋겠습니다. 1단계는 15분 안에 가능한 조각으로 줄이기, 2단계는 오늘 실행할 시간을 정하기, 3단계는 끝난 뒤 표시하기입니다.",
        "natural_reward": "그 일 안에서 의미를 하나 찾아보면 좋겠습니다. 결과만 보지 말고, 과정에서 얻을 배움과 나만의 흥미로운 방식을 함께 적어보세요.",
        "constructive_thought": "지금 필요한 것은 억지 긍정보다 해석의 폭을 넓히는 일입니다. 걱정 문장을 하나 적고, 사실과 추측을 분리한 뒤 내가 선택할 수 있는 행동을 하나 고르세요.",
    }[factor]
    return (
        f"{mentor['name']}의 가치에서 영감을 받은 {st.session_state.tone} 답변입니다.\n\n"
        f"'{user_text}'라는 고민은 {FACTORS[factor]['name']}과 연결해 다뤄볼 수 있습니다.\n\n"
        f"{guide}\n\n"
        f"오늘의 실천과제: {mission_for(factor)}"
    )


def get_ai_reply(user_text, mentor, scores):
    api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", None)
    if not api_key:
        return fallback_ai_reply(user_text, mentor, scores)

    try:
        from openai import OpenAI

        model = os.getenv("OPENAI_MODEL") or st.secrets.get("OPENAI_MODEL", "gpt-4.1-mini")
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=model,
            instructions=build_system_prompt(mentor, scores),
            input=(
                f"사용자 고민: {user_text}\n"
                f"현재 고민 분야: {st.session_state.issue}\n"
                f"선호 대화톤: {st.session_state.tone}\n"
                f"오늘의 실천과제 후보: {mission_for(scores['lowest_factor'])}"
            ),
            max_output_tokens=450,
        )
        return response.output_text
    except Exception as exc:
        st.warning(f"AI 답변 생성에 실패해 기본 코칭 답변으로 전환했습니다. 사유: {exc}")
        return fallback_ai_reply(user_text, mentor, scores)


def render_mentor(scores, mentor):
    render_page_header(
        "AI Mentoring Room",
        "진단 기반 위인멘토 매칭",
        "추천 멘토와 대화하며 오늘 실행할 수 있는 작은 행동을 정합니다.",
    )

    lowest = FACTORS[scores["lowest_factor"]]
    st.markdown(
        f"""
        <section class="mentor-card">
            <div class="kicker">Inspired Mentor</div>
            <h3>{mentor['name']}</h3>
            <p><strong>핵심 코칭:</strong> {mentor['focus']}</p>
            <p><strong>매칭 이유:</strong> {lowest['name']} 점수가 상대적으로 낮습니다. {mentor['style']}</p>
            <p><strong>오늘의 실천과제:</strong> {mission_for(scores['lowest_factor'])}</p>
            <div class="pill-row">
                <span class="pill">{lowest['name']}</span>
                <span class="pill">{st.session_state.issue}</span>
                <span class="pill">{st.session_state.tone}</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.info("이 멘토는 실제 인물 본인이 아니라, 해당 인물의 삶과 가치에서 영감을 받은 AI 코칭 캐릭터입니다.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_text = st.chat_input("지금 가장 다루고 싶은 고민을 적어보세요")
    if user_text:
        st.session_state.messages.append({"role": "user", "content": user_text})
        st.session_state.messages.append({"role": "assistant", "content": get_ai_reply(user_text, mentor, scores)})
        st.rerun()


def render_journal():
    render_page_header(
        "Reflection Journal",
        "오늘의 실천과 성찰",
        "멘토링에서 정한 작은 행동을 수행한 뒤, 배운 점과 다음 행동을 기록합니다.",
    )

    with st.form("journal_form", clear_on_submit=True):
        action = st.text_input("오늘 실행한 작은 행동", placeholder="예: 발표 첫 장 정리하기")
        reflection = st.text_area("성찰 기록", placeholder="오늘의 선택, 배운 점, 다음 행동을 적어보세요.", height=170)
        saved = st.form_submit_button("성찰 저장", use_container_width=True)

    if saved:
        if not action.strip() or not reflection.strip():
            st.warning("작은 행동과 성찰 기록을 모두 입력해 주세요.")
        else:
            st.session_state.journals.append(
                {
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "action": action.strip(),
                    "reflection": reflection.strip(),
                }
            )
            st.success("성찰 일지가 저장되었습니다.")

    if not st.session_state.journals:
        st.caption("아직 저장된 성찰 기록이 없습니다.")
    else:
        for journal in reversed(st.session_state.journals):
            st.markdown(f"### {journal['action']}")
            st.caption(journal["created_at"])
            st.write(journal["reflection"])
            st.divider()


def make_export_csv(scores, mentor):
    rows = [
        {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "issue": st.session_state.issue,
            "tone": st.session_state.tone,
            "behavior": scores["behavior"],
            "natural_reward": scores["natural_reward"],
            "constructive_thought": scores["constructive_thought"],
            "overall": scores["overall"],
            "mentor": mentor["name"],
            "chat_count": len([message for message in st.session_state.messages if message["role"] == "user"]),
            "journal_count": len(st.session_state.journals),
        }
    ]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8-sig")


def render_dashboard(scores, mentor):
    render_page_header(
        "My Growth Dashboard",
        "성장 변화와 연구 로그",
        "진단 점수, 멘토링 대화, 성찰 기록을 한눈에 확인하고 익명 CSV로 내보낼 수 있습니다.",
    )

    chat_count = len([message for message in st.session_state.messages if message["role"] == "user"])
    journal_count = len(st.session_state.journals)
    change_text = "대기"
    if st.session_state.pre_score is not None and st.session_state.post_score is not None:
        change_text = f"{st.session_state.post_score - st.session_state.pre_score:+.2f}"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("전체 평균", f"{scores['overall']:.1f}")
    c2.metric("성찰 기록", journal_count)
    c3.metric("멘토 대화", chat_count)
    c4.metric("사전-사후 변화", change_text)

    log_df = pd.DataFrame(
        [
            {"항목": "사전진단", "내용": f"{st.session_state.pre_score or scores['overall']:.1f}점 저장"},
            {"항목": "멘토 매칭", "내용": f"{mentor['name']} · {FACTORS[scores['lowest_factor']]['name']}"},
            {"항목": "성찰일지", "내용": f"{journal_count}건 저장"},
            {"항목": "연구 내보내기", "내용": "익명 CSV로 점수, 대화수, 성찰수를 저장할 수 있습니다."},
        ]
    )
    st.dataframe(log_df, hide_index=True, use_container_width=True)

    st.download_button(
        "익명 연구용 CSV 다운로드",
        data=make_export_csv(scores, mentor),
        file_name="herself-mentor-anonymous-export.csv",
        mime="text/csv",
        use_container_width=True,
    )


def render_main():
    scores = score_answers(st.session_state.answers)
    mentor = match_mentor(scores)
    render_sidebar(scores, mentor)

    if st.session_state.menu == "진단":
        render_diagnosis()
    elif st.session_state.menu == "결과 리포트":
        render_result(scores)
    elif st.session_state.menu == "멘토링 룸":
        render_mentor(scores, mentor)
    elif st.session_state.menu == "성찰 일지":
        render_journal()
    elif st.session_state.menu == "성장 대시보드":
        render_dashboard(scores, mentor)


def main():
    init_state()
    apply_theme()
    if not st.session_state.entered:
        render_landing()
    else:
        render_main()


if __name__ == "__main__":
    main()
