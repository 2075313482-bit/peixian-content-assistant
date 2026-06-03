import streamlit as st
import pandas as pd
from openai import OpenAI
import json
import re
import os

st.set_page_config(page_title="佩弦香堂 · 合香内容助手", page_icon="🏮", layout="wide")

# ── Detect cloud deployment ──
IS_CLOUD = os.environ.get("STREAMLIT_RUN_ON_SAVE") is not None or os.environ.get("STREAMLIT_SERVER_RUN_ON_SAVE") is not None

# Custom CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
* { font-family: 'Noto Sans SC', sans-serif; }
.stApp {
    background: #FAF6ED;
    background-image: 
        radial-gradient(ellipse at 10% 20%, rgba(197, 165, 90, 0.06) 0%, transparent 50%),
        radial-gradient(ellipse at 90% 80%, rgba(139, 37, 0, 0.04) 0%, transparent 50%);
}
.header-container {
    background: linear-gradient(135deg, #2C1810 0%, #4A2818 100%);
    padding: 1.8rem 2.5rem 1.2rem;
    border-bottom: 3px solid #C5A55A;
    margin: -3.5rem -3.5rem 1.5rem;
    position: relative;
    text-align: center;
}
.header-container::after {
    content: '';
    position: absolute;
    bottom: -8px;
    left: 50%;
    transform: translateX(-50%);
    width: 60%;
    height: 2px;
    background: linear-gradient(90deg, transparent, #C5A55A, transparent);
}
.header-title {
    color: #C5A55A;
    font-family: 'Noto Serif SC', serif;
    font-size: 1.8rem;
    font-weight: 700;
    letter-spacing: 4px;
    margin-bottom: 0.3rem;
}
.header-sub {
    color: #D4C5A9;
    font-size: 0.85rem;
    letter-spacing: 6px;
    opacity: 0.8;
}
section[data-testid="stSidebar"] {
    background: #F5F0E8;
    border-right: 1px solid #E8DDD0;
}
.sidebar-section {
    background: #FAF6ED;
    border: 1px solid #E8DDD0;
    border-radius: 6px;
    padding: 1rem;
    margin-bottom: 1rem;
}
.sidebar-section h3 {
    color: #4A2818;
    font-family: 'Noto Serif SC', serif;
    font-size: 0.95rem;
    border-bottom: 1px solid #E8DDD0;
    padding-bottom: 0.5rem;
    margin-bottom: 0.8rem;
    letter-spacing: 1px;
}
.stButton button {
    background: linear-gradient(135deg, #8B2500 0%, #C23B22 100%) !important;
    color: #FFEEDD !important;
    border: none !important;
    border-radius: 4px !important;
    font-weight: 500 !important;
    letter-spacing: 1px !important;
    padding: 0.4rem 1.8rem !important;
    transition: all 0.2s !important;
}
.stButton button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(139, 37, 0, 0.3) !important;
}
.stButton > button[kind="secondary"] {
    background: transparent !important;
    color: #4A2818 !important;
    border: 1px solid #D4C5A9 !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #FAF3E6 !important;
}
.chat-msg-user {
    background: #FFF8F0;
    border: 1px solid #E8DDD0;
    border-radius: 4px 4px 4px 16px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    color: #2C2C2C;
}
.chat-msg-assistant {
    background: #FAF3E6;
    border: 1px solid #D4C5A9;
    border-left: 3px solid #C5A55A;
    border-radius: 4px 16px 4px 4px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    color: #2C2C2C;
}
.generation-card {
    background: #FFFCF8;
    border: 1px solid #E8DDD0;
    border-radius: 6px;
    padding: 1.2rem;
    margin: 0.8rem 0;
}
.generation-card h4 {
    color: #4A2818;
    font-family: 'Noto Serif SC', serif;
    border-bottom: 1px solid #E8DDD0;
    padding-bottom: 0.4rem;
    margin-bottom: 0.8rem;
}
.custom-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #D4C5A9, transparent);
    margin: 1.5rem 0;
}
.status-badge {
    display: inline-block;
    padding: 0.15rem 0.6rem;
    border-radius: 10px;
    font-size: 0.7rem;
    font-weight: 500;
}
.status-ready { background: #E8F5E9; color: #2E7D32; }
.status-waiting { background: #FFF3E0; color: #E65100; }
.stTextInput input, .stTextArea textarea {
    border: 1px solid #D4C5A9 !important;
    border-radius: 4px !important;
    background: #FFFCF8 !important;
    color: #2C2C2C !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #C5A55A !important;
    box-shadow: 0 0 0 1px #C5A55A !important;
}
.stFileUploader > section {
    border: 1px dashed #D4C5A9 !important;
    border-radius: 4px !important;
    background: #FFFCF8 !important;
}
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #F5F0E8; }
::-webkit-scrollbar-thumb { background: #D4C5A9; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="header-container">
    <div class="header-title">佩弦香堂 · 合香内容助手</div>
    <div class="header-sub">上传数据 · 分析爆款 · 生成内容</div>
</div>
""", unsafe_allow_html=True)

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False
if "df" not in st.session_state:
    st.session_state.df = None
if "file_name" not in st.session_state:
    st.session_state.file_name = ""
if "data_summary" not in st.session_state:
    st.session_state.data_summary = ""
if "api_key_configured" not in st.session_state:
    st.session_state.api_key_configured = False
if "last_generation" not in st.session_state:
    st.session_state.last_generation = None
if "client" not in st.session_state:
    st.session_state.client = None

# Sidebar
with st.sidebar:
    st.markdown("<div style='padding:0.5rem 0 1rem; text-align:center;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style="display:inline-block; padding:0.4rem 1.2rem; border:2px solid #C5A55A; border-radius:4px;
                color:#4A2818; font-family:'Noto Serif SC',serif; font-size:0.85rem; letter-spacing:2px;">
        佩 弦
    </div>
    """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # API Key - try cloud secret first, then let user enter
    cloud_api_key = ""
    try:
        cloud_api_key = st.secrets.get("OPENAI_API_KEY", "")
    except:
        pass

    with st.container():
        st.markdown('<div class="sidebar-section"><h3>🔑 API 配置</h3>', unsafe_allow_html=True)
        if cloud_api_key:
            st.session_state.api_key_configured = True
            st.session_state.client = OpenAI(api_key=cloud_api_key)
            st.markdown('<span class="status-badge status-ready">✓ 已通过云端配置</span>', unsafe_allow_html=True)
        else:
            api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...", label_visibility="collapsed")
            if api_key:
                st.session_state.client = OpenAI(api_key=api_key)
                st.session_state.api_key_configured = True
                st.markdown('<span class="status-badge status-ready">✓ 已配置</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-badge status-waiting">未配置</span>', unsafe_allow_html=True)
                st.caption("API Key 仅保存在当前会话")
        st.markdown('</div>', unsafe_allow_html=True)

    # File Upload
    with st.container():
        st.markdown('<div class="sidebar-section"><h3>📂 上传数据</h3>', unsafe_allow_html=True)
        uploaded = st.file_uploader("上传同行爆款数据 (.xlsx)", type=["xlsx"], label_visibility="collapsed")
        if uploaded:
            try:
                df = pd.read_excel(uploaded)
                st.session_state.df = df
                st.session_state.file_name = uploaded.name
                st.session_state.data_loaded = True

                summary_parts = [f"文件名：{uploaded.name}"]
                summary_parts.append(f"数据量：{len(df)} 行 × {len(df.columns)} 列")
                summary_parts.append(f"字段：{' · '.join(df.columns.tolist())}")

                col_map = {}
                for c in df.columns:
                    cl = str(c).lower()
                    if any(k in cl for k in ["标题", "title"]): col_map["标题"] = c
                    elif any(k in cl for k in ["内容", "文案"]): col_map["内容"] = c
                    elif any(k in cl for k in ["账号", "昵称", "博主"]): col_map["账号"] = c
                    elif any(k in cl for k in ["点赞", "like", "赞"]): col_map["点赞"] = c
                    elif any(k in cl for k in ["收藏", "save", "藏"]): col_map["收藏"] = c
                    elif any(k in cl for k in ["互动", "engage"]): col_map["互动"] = c
                    elif any(k in cl for k in ["话题", "标签", "tag"]): col_map["话题"] = c

                summary_parts.append(f"识别字段：{' · '.join(f'【{k}】{v}' for k, v in col_map.items())}")

                if "点赞" in col_map:
                    top_col = col_map["点赞"]
                    df_sorted = df.sort_values(by=top_col, ascending=False)
                    summary_parts.append(f"\n点赞 Top 10：")
                    for i, row in df_sorted.head(10).iterrows():
                        title_val = str(row.get(col_map.get("标题", ""), ""))[:30] if col_map.get("标题") else f"第{i+1}条"
                        likes_val = row.get(top_col, "?")
                        summary_parts.append(f"  · {title_val} — 点赞 {likes_val}")

                st.session_state.data_summary = "\n".join(summary_parts)
                st.markdown(f'<span class="status-badge status-ready">✓ 已加载 {len(df)} 条</span>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"读取失败：{e}")
                st.session_state.data_loaded = False
        else:
            st.markdown('<span class="status-badge status-waiting">未上传</span>', unsafe_allow_html=True)
            st.caption("支持新红/千瓜等平台导出的 xlsx 格式")
        st.markdown('</div>', unsafe_allow_html=True)

    # Data preview
    if st.session_state.data_loaded and st.session_state.df is not None:
        with st.container():
            st.markdown('<div class="sidebar-section"><h3>📊 数据预览</h3>', unsafe_allow_html=True)
            preview_rows = min(5, len(st.session_state.df))
            st.dataframe(st.session_state.df.head(preview_rows), use_container_width=True, height=200)
            st.caption(f"显示前 {preview_rows} 条 · 共 {len(st.session_state.df)} 条")
            st.markdown('</div>', unsafe_allow_html=True)

    # Tips
    with st.container():
        st.markdown('<div class="sidebar-section"><h3>💡 你可以这样问</h3>', unsafe_allow_html=True)
        st.caption("• '根据数据写3条B端选题'")
        st.caption("• '帮我分析爆款标题的规律'")
        st.caption("• '写一条端午节促销文案'")
        st.caption("• '给我一个合香珠开箱脚本'")
        st.markdown('</div>', unsafe_allow_html=True)

# Main area
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style="text-align:center; padding:0.5rem 0 1rem;">
        <span style="color:#8B7355; font-size:0.85rem; letter-spacing:4px;">
            — 传 数 据 · 说 需 求 · 生 内 容 —
        </span>
    </div>
    """, unsafe_allow_html=True)

# Ready check
ready = st.session_state.api_key_configured and st.session_state.data_loaded
if not ready:
    missing = []
    if not st.session_state.api_key_configured:
        missing.append("API Key")
    if not st.session_state.data_loaded:
        missing.append("数据文件")
    st.info(f"👈 请先在左侧配置{'、'.join(missing)}")

# Chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="chat-msg-user"><strong style="color:#8B2500;">🧑 你</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-msg-assistant"><strong style="color:#C5A55A;">🏮 佩弦助手</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)

# Generation display
if st.session_state.last_generation:
    gen = st.session_state.last_generation
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    content = gen["content"]
    sections = re.split(r'(?:^|\n)(?=【|## |# |\*\*)', content.strip())
    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        st.markdown(f'<div class="generation-card">', unsafe_allow_html=True)
        lines = sec.split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if re.match(r'^#+ ', line):
                title_text = re.sub(r'^#+\s*', '', line)
                st.markdown(f'<h4>{title_text}</h4>', unsafe_allow_html=True)
            elif line.startswith("- ") or line.startswith("* "):
                st.markdown(f'<div style="color:#4A2818; padding-left:0.5rem; margin:0.2rem 0;">{line}</div>', unsafe_allow_html=True)
            elif line.startswith("【") and "】" in line:
                st.markdown(f'<h4>{line}</h4>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="color:#333; line-height:1.7;">{line}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# Chat input
st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
with st.container():
    input_col1, input_col2 = st.columns([6, 1])
    with input_col1:
        user_input = st.text_input("", placeholder="描述你想要的内容方向，比如：帮我写3条端午节促销文案...", label_visibility="collapsed", key="chat_input")
    with input_col2:
        send_btn = st.button("生成", use_container_width=True)

def call_openai(prompt_text):
    system_prompt = """你是佩弦香堂的内容创作助手。你的任务是基于用户上传的同行爆款数据，帮用户生成小红书内容。

【品牌定位】
佩弦香堂是国内首屈一指的手工合香工作室，拥有各种前沿合香技术：描金、镶嵌、微观佛像、香泥画等。

【你的能力】
- 分析爆款数据的规律（标题写法、钩子、结构、话题标签）
- 根据用户需求生成小红书标题 + 正文文案 + 脚本（可选）
- 内容要求：自然口语化，避免AI感，像真实手艺人分享

【输出规范】
- 如果用户要求多条内容，每条用【选题一】【选题二】等方式分隔
- 每条内容包含：标题建议 + 正文文案 + 配图/视频建议
- 语言自然，有真实细节"""
    
    response = st.session_state.client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"【数据摘要】\n{st.session_state.data_summary}\n\n【需求】\n{prompt_text}"}
        ],
        temperature=0.8,
        max_tokens=3500
    )
    return response.choices[0].message.content

if send_btn and user_input:
    if not st.session_state.api_key_configured:
        st.error("请先在左侧配置 API Key")
    elif not st.session_state.data_loaded:
        st.error("请先上传数据文件")
    else:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.spinner("正在分析数据并生成内容..."):
            try:
                result = call_openai(user_input)
                st.session_state.last_generation = {"content": result}
                st.session_state.messages.append({"role": "assistant", "content": result})
                st.rerun()
            except Exception as e:
                st.error(f"生成失败：{e}")

# Quick actions
if not st.session_state.messages and st.session_state.data_loaded and st.session_state.api_key_configured:
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; color:#8B7355; font-size:0.9rem; padding:0.5rem 0;">
        快速开始 · 选择一个方向试试
    </div>
    """, unsafe_allow_html=True)
    
    qa = st.columns(3)
    quick_prompts = [
        ("爆款规律分析", "分析这批数据中点赞最高的10条笔记，总结它们的标题写法、开头钩子、内容结构和话题标签规律"),
        ("B端选题生成", "根据数据中的爆款规律，帮我写3条面向小店主的B端内容选题，考虑端午节临近的节令热点，突出佩弦香堂的描金、镶嵌等独有工艺"),
        ("C端带货文案", "根据数据规律，帮我写一条端午节送礼场景的合香珠带货文案，自然口语化，种草感强")
    ]
    
    for col, (label, prompt) in zip(qa, quick_prompts):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.spinner("正在分析数据并生成内容..."):
                    try:
                        result = call_openai(prompt)
                        st.session_state.last_generation = {"content": result}
                        st.session_state.messages.append({"role": "assistant", "content": result})
                        st.rerun()
                    except Exception as e:
                        st.error(f"生成失败：{e}")
